
import pytest

from agentforge.agents.models import AgentRequest
from agentforge.agents.specialists import (
    AutomationAgent,
    CodingAgent,
    PlanningAgent,
    ResearchAgent,
    VerificationAgent,
)
from agentforge.core.exceptions import (
    AgentExecutionError,
    AgentNotConfiguredError,
)
from agentforge.llm.base import BaseLLMProvider
from agentforge.llm.models import (
    GenerationRequest,
    GenerationResponse,
)


class FakeLLMProvider(BaseLLMProvider):
    provider_name = "fake"

    def __init__(self) -> None:
        super().__init__(
            model="fake-model",
            base_url="http://localhost",
        )
        self.last_request: GenerationRequest | None = None

    async def generate(
        self,
        request: GenerationRequest,
    ) -> GenerationResponse:
        self.last_request = request

        return GenerationResponse(
            content="This is a generated test response.",
            provider=self.provider_name,
            model=self.model,
            usage={
                "prompt_tokens": 10,
                "completion_tokens": 8,
            },
        )


class FailingLLMProvider(FakeLLMProvider):
    async def generate(
        self,
        request: GenerationRequest,
    ) -> GenerationResponse:
        raise RuntimeError("Simulated provider failure")


@pytest.fixture
def agent_request() -> AgentRequest:
    return AgentRequest(
        task_id="task-001",
        description="Explain how an API works.",
        context={
            "audience": "beginner",
            "format": "step-by-step",
        },
    )


@pytest.mark.asyncio
async def test_agent_executes_using_llm_provider(
    agent_request: AgentRequest,
) -> None:
    provider = FakeLLMProvider()
    agent = ResearchAgent(provider=provider)

    response = await agent.execute(agent_request)

    assert response.task_id == "task-001"
    assert response.agent_name == "research"
    assert response.content == "This is a generated test response."
    assert response.success is True

    assert response.metadata["provider"] == "fake"
    assert response.metadata["model"] == "fake-model"
    assert response.metadata["usage"]["prompt_tokens"] == 10


@pytest.mark.asyncio
async def test_agent_includes_context_in_generation_request(
    agent_request: AgentRequest,
) -> None:
    provider = FakeLLMProvider()
    agent = ResearchAgent(provider=provider)

    await agent.execute(agent_request)

    assert provider.last_request is not None

    prompt = provider.last_request.messages[0].content

    assert "Explain how an API works." in prompt
    assert '"audience": "beginner"' in prompt
    assert '"format": "step-by-step"' in prompt


@pytest.mark.asyncio
async def test_agent_uses_specialist_system_prompt(
    agent_request: AgentRequest,
) -> None:
    provider = FakeLLMProvider()
    agent = CodingAgent(provider=provider)

    await agent.execute(agent_request)

    assert provider.last_request is not None
    assert provider.last_request.system_prompt is not None
    assert "software engineering" in (
        provider.last_request.system_prompt.lower()
    )
    assert provider.last_request.temperature == 0.2
    assert provider.last_request.max_tokens == 4096


@pytest.mark.asyncio
async def test_agent_without_provider_raises_configuration_error(
    agent_request: AgentRequest,
) -> None:
    agent = ResearchAgent()

    with pytest.raises(AgentNotConfiguredError):
        await agent.execute(agent_request)


@pytest.mark.asyncio
async def test_provider_failure_is_wrapped_as_agent_error(
    agent_request: AgentRequest,
) -> None:
    agent = ResearchAgent(provider=FailingLLMProvider())

    with pytest.raises(AgentExecutionError, match="Simulated provider failure"):
        await agent.execute(agent_request)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "agent_class",
    [
        PlanningAgent,
        ResearchAgent,
        CodingAgent,
        AutomationAgent,
        VerificationAgent,
    ],
)
async def test_all_specialists_support_llm_integration(
    agent_class: type[ResearchAgent],
    agent_request: AgentRequest,
) -> None:
    agent = agent_class(provider=FakeLLMProvider())

    response = await agent.execute(agent_request)

    assert response.success is True
    assert response.agent_name == agent.name
    assert response.content == "This is a generated test response."
