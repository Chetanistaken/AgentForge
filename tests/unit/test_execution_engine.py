
import asyncio

import pytest

from agentforge.core.exceptions import ToolExecutionError
from agentforge.execution.engine import ToolExecutionEngine
from agentforge.execution.retry import RetryPolicy
from agentforge.execution.timeout import TimeoutHandler
from agentforge.security.audit import InMemoryAuditLogger
from agentforge.security.permissions import PermissionManager
from agentforge.security.policy import ToolExecutionPolicy
from agentforge.tools.base import BaseTool, ToolRequest, ToolResult
from agentforge.tools.registry import ToolRegistry


class CountingTool(BaseTool):
    name = "counting"
    description = "A tool used for execution tests."

    def __init__(self) -> None:
        self.calls = 0
        super().__init__()

    async def execute(self, arguments: dict) -> ToolResult:
        self.calls += 1
        return ToolResult(
            tool_name=self.name,
            success=True,
            output={"calls": self.calls},
        )


class ProtectedTool(BaseTool):
    name = "protected"
    description = "A tool requiring network permission."
    required_permissions = frozenset({"network"})

    def __init__(self) -> None:
        self.calls = 0
        super().__init__()

    async def execute(self, arguments: dict) -> ToolResult:
        self.calls += 1
        return ToolResult(
            tool_name=self.name,
            success=True,
            output="executed",
        )


class FlakyTool(BaseTool):
    name = "flaky"
    description = "Fails once before succeeding."

    def __init__(self) -> None:
        self.calls = 0
        super().__init__()

    async def execute(self, arguments: dict) -> ToolResult:
        self.calls += 1

        if self.calls == 1:
            raise ToolExecutionError("Temporary failure.")

        return ToolResult(
            tool_name=self.name,
            success=True,
            output="recovered",
        )


class SlowTool(BaseTool):
    name = "slow"
    description = "A deliberately slow tool."

    async def execute(self, arguments: dict) -> ToolResult:
        await asyncio.sleep(0.1)
        return ToolResult(
            tool_name=self.name,
            success=True,
            output="finished",
        )


def create_engine(
    tool: BaseTool,
    *,
    policy: ToolExecutionPolicy | None = None,
    permissions: PermissionManager | None = None,
    retry_policy: RetryPolicy | None = None,
    timeout_handler: TimeoutHandler | None = None,
    audit_logger: InMemoryAuditLogger | None = None,
) -> ToolExecutionEngine:
    registry = ToolRegistry()
    registry.register(tool)

    return ToolExecutionEngine(
        registry=registry,
        permissions=permissions,
        policy=policy,
        retry_policy=retry_policy,
        timeout_handler=timeout_handler,
        audit_logger=audit_logger,
    )


@pytest.mark.asyncio
async def test_engine_executes_registered_tool() -> None:
    tool = CountingTool()
    engine = create_engine(tool)

    result = await engine.execute(
        ToolRequest(tool_name="counting"),
        "agent:test",
    )

    assert result.success
    assert result.output == {"calls": 1}
    assert tool.calls == 1
    assert result.metadata["status"] == "completed"


@pytest.mark.asyncio
async def test_engine_denies_missing_permission() -> None:
    tool = ProtectedTool()
    engine = create_engine(tool)

    result = await engine.execute(
        ToolRequest(tool_name="protected"),
        "agent:test",
    )

    assert not result.success
    assert result.metadata["status"] == "failed"
    assert tool.calls == 0


@pytest.mark.asyncio
async def test_engine_creates_pending_approval() -> None:
    tool = CountingTool()
    policy = ToolExecutionPolicy(
        approval_required_tools=frozenset({"counting"})
    )
    engine = create_engine(tool, policy=policy)

    result = await engine.execute(
        ToolRequest(tool_name="counting"),
        "agent:test",
    )

    assert not result.success
    assert result.metadata["status"] == "pending_approval"
    assert tool.calls == 0
    assert result.metadata["approval_request_id"]


@pytest.mark.asyncio
async def test_pending_execution_does_not_run_before_approval() -> None:
    tool = CountingTool()
    policy = ToolExecutionPolicy(
        approval_required_tools=frozenset({"counting"})
    )
    engine = create_engine(tool, policy=policy)

    result = await engine.execute(
        ToolRequest(tool_name="counting"),
        "agent:test",
    )
    approval_id = result.metadata["approval_request_id"]

    resumed = await engine.resume(approval_id)

    assert not resumed.success
    assert resumed.metadata["status"] == "pending_approval"
    assert tool.calls == 0


@pytest.mark.asyncio
async def test_approved_execution_can_resume() -> None:
    tool = CountingTool()
    policy = ToolExecutionPolicy(
        approval_required_tools=frozenset({"counting"})
    )
    engine = create_engine(tool, policy=policy)

    result = await engine.execute(
        ToolRequest(tool_name="counting"),
        "agent:test",
    )
    approval_id = result.metadata["approval_request_id"]

    engine.approval_manager.approve(
        approval_id,
        "human:admin",
    )

    resumed = await engine.resume(approval_id)

    assert resumed.success
    assert resumed.output == {"calls": 1}
    assert tool.calls == 1


@pytest.mark.asyncio
async def test_rejected_execution_never_runs() -> None:
    tool = CountingTool()
    policy = ToolExecutionPolicy(
        approval_required_tools=frozenset({"counting"})
    )
    engine = create_engine(tool, policy=policy)

    result = await engine.execute(
        ToolRequest(tool_name="counting"),
        "agent:test",
    )
    approval_id = result.metadata["approval_request_id"]

    engine.approval_manager.reject(
        approval_id,
        "human:admin",
    )

    resumed = await engine.resume(approval_id)

    assert not resumed.success
    assert resumed.metadata["status"] == "rejected"
    assert tool.calls == 0


@pytest.mark.asyncio
async def test_engine_retries_execution_error() -> None:
    tool = FlakyTool()
    engine = create_engine(
        tool,
        retry_policy=RetryPolicy(max_attempts=2),
    )

    result = await engine.execute(
        ToolRequest(tool_name="flaky"),
        "agent:test",
    )

    assert result.success
    assert result.output == "recovered"
    assert tool.calls == 2


@pytest.mark.asyncio
async def test_engine_enforces_timeout() -> None:
    tool = SlowTool()
    engine = create_engine(
        tool,
        timeout_handler=TimeoutHandler(timeout_seconds=0.01),
    )

    result = await engine.execute(
        ToolRequest(tool_name="slow"),
        "agent:test",
    )

    assert not result.success
    assert result.metadata["status"] == "failed"


@pytest.mark.asyncio
async def test_engine_records_execution_in_audit_log() -> None:
    tool = CountingTool()
    audit = InMemoryAuditLogger()
    engine = create_engine(tool, audit_logger=audit)

    await engine.execute(
        ToolRequest(tool_name="counting"),
        "agent:test",
    )

    events = audit.find_events(event_type="tool_execution")

    assert len(events) == 1
    assert events[0].outcome == "success"


@pytest.mark.asyncio
async def test_approved_execution_is_not_reusable() -> None:
    tool = CountingTool()
    policy = ToolExecutionPolicy(
        approval_required_tools=frozenset({"counting"})
    )
    engine = create_engine(tool, policy=policy)

    result = await engine.execute(
        ToolRequest(tool_name="counting"),
        "agent:test",
    )
    approval_id = result.metadata["approval_request_id"]

    engine.approval_manager.approve(
        approval_id,
        "human:admin",
    )

    first = await engine.resume(approval_id)
    second = await engine.resume(approval_id)

    assert first.success
    assert not second.success
    assert tool.calls == 1
