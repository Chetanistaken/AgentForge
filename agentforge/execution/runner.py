
from __future__ import annotations

from agentforge.core.exceptions import (
    ToolError,
    ToolExecutionError,
)
from agentforge.security.permissions import PermissionManager
from agentforge.security.policy import ToolExecutionPolicy
from agentforge.tools.base import BaseTool, ToolRequest, ToolResult
from agentforge.tools.registry import ToolRegistry


class ToolRunner:
    """Validates, authorizes and executes registered tools."""

    def __init__(
        self,
        registry: ToolRegistry,
        permissions: PermissionManager,
        policy: ToolExecutionPolicy,
    ) -> None:
        self.registry = registry
        self.permissions = permissions
        self.policy = policy

    def authorize(
        self,
        request: ToolRequest,
        principal: str,
    ) -> BaseTool:

        """Validate a request and check its execution permissions."""
        if not isinstance(principal, str) or not principal.strip():
            raise ValueError("Principal must be a non-empty string.")

        tool = self.registry.get(request.tool_name)

        self.policy.ensure_tool_allowed(tool.name)
        self.permissions.check_permissions(
            principal,
            tool.required_permissions,
        )
        tool.validate_arguments(request.arguments)

        return tool

    async def execute_authorized(
        self,
        tool: BaseTool,
        request: ToolRequest,
    ) -> ToolResult:

        """Execute a tool that has already passed authorization."""
        try:
            result = await tool.execute(request.arguments)
        except ToolError:
            raise
        except Exception as exc:
            raise ToolExecutionError(
                f"Tool '{tool.name}' failed during execution."
            ) from exc

        if not isinstance(result, ToolResult):
            raise ToolExecutionError(
                f"Tool '{tool.name}' returned an invalid result."
            )

        if result.tool_name != tool.name:
            raise ToolExecutionError(
                f"Tool '{tool.name}' returned a mismatched tool name."
            )

        return result

    async def run(
        self,
        request: ToolRequest,
        principal: str,
    ) -> ToolResult:
        """Authorize and execute a tool request."""
        tool = self.authorize(request, principal)
        return await self.execute_authorized(tool, request)
