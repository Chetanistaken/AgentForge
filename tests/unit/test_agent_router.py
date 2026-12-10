import pytest

from agentforge.agents import (
    AgentRequest,
    AutomationAgent,
    BaseAgent,
    CodingAgent,
    PlanningAgent,
    ResearchAgent,
    VerificationAgent,
)
from agentforge.core.exceptions import (
    AgentExecutionError,
    AgentNotConfiguredError,
)


class WorkingAgent(BaseAgent):
    name = "working"

    async def run(self, request: AgentRequest) -> str:
        return f"Processed: {request.description}"


class FailingAgent(BaseAgent):
    name = "failing"

    async def run(self, request: AgentRequest) -> str:
        raise RuntimeError("Something went wrong")


@pytest.mark.parametrize(
    ("agent_class", "expected_name"),
    [
        (PlanningAgent, "planning"),
        (ResearchAgent, "research"),
        (CodingAgent, "coding"),
        (AutomationAgent, "automation"),
        (VerificationAgent, "verification"),
    ],
)
def test_specialist_agent_profiles(
    agent_class: type[BaseAgent],
    expected_name: str,
) -> None:
    agent = agent_class()

    assert agent.name == expected_name
    assert agent.description
    assert agent.capabilities


@pytest.mark.asyncio
async def test_agent_execution_returns_standardized_response() -> None:
    agent = WorkingAgent()

    request = AgentRequest(
        task_id="task-1",
        description="Research AI frameworks",
    )

    response = await agent.execute(request)

    assert response.task_id == "task-1"
    assert response.agent_name == "working"
    assert response.content == "Processed: Research AI frameworks"
    assert response.success is True


@pytest.mark.asyncio
async def test_agent_rejects_empty_task_id() -> None:
    agent = WorkingAgent()

    request = AgentRequest(
        task_id="",
        description="Research AI frameworks",
    )

    with pytest.raises(AgentExecutionError):
        await agent.execute(request)


@pytest.mark.asyncio
async def test_agent_rejects_empty_description() -> None:
    agent = WorkingAgent()

    request = AgentRequest(
        task_id="task-1",
        description="",
    )

    with pytest.raises(AgentExecutionError):
        await agent.execute(request)


@pytest.mark.asyncio
async def test_unconfigured_agent_raises_error() -> None:
    agent = ResearchAgent()

    request = AgentRequest(
        task_id="task-2",
        description="Research AI frameworks",
    )

    with pytest.raises(AgentNotConfiguredError):
        await agent.execute(request)


@pytest.mark.asyncio
async def test_unexpected_agent_error_is_wrapped() -> None:
    agent = FailingAgent()

    request = AgentRequest(
        task_id="task-3",
        description="Perform a task",
    )

    with pytest.raises(AgentExecutionError):
        await agent.execute(request)


def test_agent_request_has_independent_context() -> None:
    first = AgentRequest(
        task_id="task-1",
        description="First task",
    )
    second = AgentRequest(
        task_id="task-2",
        description="Second task",
    )

    first.context["source"] = "test"

    assert "source" not in second.context