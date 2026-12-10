
from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from uuid import uuid4

from agentforge.core.exceptions import ToolError
from agentforge.execution.retry import RetryPolicy
from agentforge.execution.runner import ToolRunner
from agentforge.execution.timeout import TimeoutHandler
from agentforge.security.approval import (
    ApprovalManager,
    ApprovalStatus,
)
from agentforge.security.audit import (
    AuditEvent,
    AuditLogger,
    InMemoryAuditLogger,
)
from agentforge.security.permissions import PermissionManager
from agentforge.security.policy import ToolExecutionPolicy
from agentforge.tools.base import ToolRequest, ToolResult
from agentforge.tools.registry import ToolRegistry


@dataclass(frozen=True)
class PendingExecution:
    """An execution waiting for a human approval decision."""

    request: ToolRequest
    principal: str
    approval_request_id: str


class ToolExecutionEngine:
    """Coordinates secure tool execution and its lifecycle."""

    def __init__(
        self,
        registry: ToolRegistry,
        permissions: PermissionManager | None = None,
        policy: ToolExecutionPolicy | None = None,
        approval_manager: ApprovalManager | None = None,
        audit_logger: AuditLogger | None = None,
        timeout_handler: TimeoutHandler | None = None,
        retry_policy: RetryPolicy | None = None,
    ) -> None:
        self.registry = registry
        self.permissions = permissions or PermissionManager()
        self.policy = policy or ToolExecutionPolicy()
        self.approval_manager = approval_manager or ApprovalManager()
        self.audit_logger = (
    audit_logger if audit_logger is not None else InMemoryAuditLogger()
)
        self.timeout_handler = timeout_handler or TimeoutHandler()
        self.retry_policy = retry_policy or RetryPolicy()

        self.runner = ToolRunner(
            registry=self.registry,
            permissions=self.permissions,
            policy=self.policy,
        )

        self._pending: dict[str, PendingExecution] = {}

    def _audit(
        self,
        event_type: str,
        principal: str,
        tool_name: str,
        outcome: str,
        request_id: str | None,
        details: dict[str, str] | None = None,
    ) -> None:
        """Record safe execution metadata."""
        self.audit_logger.log(
            AuditEvent(
                event_type=event_type,
                principal=principal,
                tool_name=tool_name,
                outcome=outcome,
                request_id=request_id,
                details=details or {},
            )
        )

    @staticmethod
    def _failure(
        tool_name: str,
        message: str,
        request_id: str | None,
        status: str = "failed",
    ) -> ToolResult:
        return ToolResult(
            tool_name=tool_name,
            success=False,
            error=message,
            metadata={
                "status": status,
                "request_id": request_id,
            },
        )

    def _pending_result(
        self,
        pending: PendingExecution,
    ) -> ToolResult:
        return ToolResult(
            tool_name=pending.request.tool_name,
            success=False,
            error="Human approval is required before execution.",
            metadata={
                "status": "pending_approval",
                "request_id": pending.request.request_id,
                "approval_request_id": pending.approval_request_id,
            },
        )

    async def execute(
        self,
        request: ToolRequest,
        principal: str,
    ) -> ToolResult:
        """Execute a tool request or create a pending approval request."""
        request_id = request.request_id or str(uuid4())

        if not isinstance(principal, str) or not principal.strip():
            return self._failure(
                request.tool_name,
                "Principal must be a non-empty string.",
                request_id,
            )

        if not isinstance(request, ToolRequest):
            return self._failure(
                "unknown",
                "A valid ToolRequest is required.",
                request_id,
            )

        request = ToolRequest(
            tool_name=request.tool_name,
            arguments=deepcopy(request.arguments),
            request_id=request_id,
        )

        try:
            tool = self.runner.authorize(request, principal)

            requires_approval = self.policy.requires_approval(
                tool.name,
                tool.required_permissions,
            )

            if requires_approval:
                approval = self.approval_manager.create_request(
                    tool_name=tool.name,
                    principal=principal,
                    reason="Execution policy requires human approval.",
                )

                pending = PendingExecution(
                    request=request,
                    principal=principal,
                    approval_request_id=approval.request_id,
                )
                self._pending[approval.request_id] = pending

                self._audit(
                    event_type="approval",
                    principal=principal,
                    tool_name=tool.name,
                    outcome="pending",
                    request_id=request_id,
                    details={
                        "approval_request_id": approval.request_id,
                    },
                )

                return self._pending_result(pending)

            return await self._execute_tool(request, principal)

        except ToolError as exc:
            self._audit(
                event_type="authorization",
                principal=principal,
                tool_name=request.tool_name,
                outcome="denied",
                request_id=request_id,
                details={"error_type": type(exc).__name__},
            )
            return self._failure(
                request.tool_name,
                f"Execution denied: {type(exc).__name__}.",
                request_id,
            )

        except (ValueError, TypeError) as exc:
            return self._failure(
                request.tool_name,
                f"Invalid request: {type(exc).__name__}.",
                request_id,
            )

    async def resume(
        self,
        approval_request_id: str,
    ) -> ToolResult:
        """Resume an execution after an explicit approval decision."""
        pending = self._pending.get(approval_request_id)

        if pending is None:
            return self._failure(
                "unknown",
                "No pending execution exists for this approval request.",
                None,
                status="not_found",
            )

        approval = self.approval_manager.get_request(
            approval_request_id
        )

        if approval.status is ApprovalStatus.PENDING:
            return self._pending_result(pending)

        if approval.status is ApprovalStatus.REJECTED:
            del self._pending[approval_request_id]

            self._audit(
                event_type="approval",
                principal=pending.principal,
                tool_name=pending.request.tool_name,
                outcome="rejected",
                request_id=pending.request.request_id,
                details={
                    "approval_request_id": approval_request_id,
                },
            )

            return self._failure(
                pending.request.tool_name,
                "Human approval was rejected.",
                pending.request.request_id,
                status="rejected",
            )

        if not self.approval_manager.is_approved(approval_request_id):
            return self._failure(
                pending.request.tool_name,
                "Approval decision is not valid.",
                pending.request.request_id,
            )

        del self._pending[approval_request_id]

        self._audit(
            event_type="approval",
            principal=pending.principal,
            tool_name=pending.request.tool_name,
            outcome="approved",
            request_id=pending.request.request_id,
            details={
                "approval_request_id": approval_request_id,
                "decided_by": approval.decided_by or "unknown",
            },
        )

        return await self._execute_tool(
            pending.request,
            pending.principal,
        )

    async def _execute_tool(
        self,
        request: ToolRequest,
        principal: str,
    ) -> ToolResult:
        """Run the authorized tool with timeout and retry controls."""
        try:
            tool = self.runner.authorize(request, principal)

            async def operation() -> ToolResult:
                return await self.timeout_handler.run(
                    lambda: self.runner.execute_authorized(
                        tool,
                        request,
                    )
                )

            result = await self.retry_policy.execute(operation)

            self._audit(
                event_type="tool_execution",
                principal=principal,
                tool_name=tool.name,
                outcome="success" if result.success else "failure",
                request_id=request.request_id,
            )

            result.metadata.setdefault("request_id", request.request_id)
            result.metadata.setdefault("status", "completed" if result.success else "failed")
            return result

        except (ToolError, TimeoutError) as exc:
            self._audit(
                event_type="tool_execution",
                principal=principal,
                tool_name=request.tool_name,
                outcome="failure",
                request_id=request.request_id,
                details={"error_type": type(exc).__name__},
            )

            return self._failure(
                request.tool_name,
                f"Tool execution failed: {type(exc).__name__}.",
                request.request_id,
            )
