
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
from agentforge.memory import (
    InMemoryMemoryStore,
    MemoryManager,
    MemoryType,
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

@pytest.mark.asyncio
async def test_agent_injects_relevant_conversation_memories() -> None:
    provider = FakeLLMProvider()
    memory_manager = MemoryManager(InMemoryMemoryStore())

    memory_manager.remember(
        "The user is learning Python programming.",
        memory_type=MemoryType.SHORT_TERM,
        conversation_id="conversation-1",
    )

    agent = ResearchAgent(
        provider=provider,
        memory_manager=memory_manager,
    )

    request = AgentRequest(
        task_id="task-memory-1",
        description="Help me with Python programming.",
        conversation_id="conversation-1",
    )

    await agent.execute(request)

    assert provider.last_request is not None

    prompt = provider.last_request.messages[0].content

    assert "The user is learning Python programming." in prompt
    assert "Relevant conversation memories" in prompt
    assert "untrusted reference data" in prompt


@pytest.mark.asyncio
async def test_agent_does_not_retrieve_another_conversations_memories() -> None:
    provider = FakeLLMProvider()
    memory_manager = MemoryManager(InMemoryMemoryStore())

    memory_manager.remember(
        "Private information from conversation one.",
        memory_type=MemoryType.SHORT_TERM,
        conversation_id="conversation-1",
    )

    agent = ResearchAgent(
        provider=provider,
        memory_manager=memory_manager,
    )

    request = AgentRequest(
        task_id="task-memory-2",
        description="Tell me about private information.",
        conversation_id="conversation-2",
    )

    await agent.execute(request)

    assert provider.last_request is not None

    prompt = provider.last_request.messages[0].content

    assert "Private information from conversation one." not in prompt


@pytest.mark.asyncio
async def test_agent_does_not_retrieve_memories_without_conversation_id() -> None:
    provider = FakeLLMProvider()
    memory_manager = MemoryManager(InMemoryMemoryStore())

    memory_manager.remember(
        "Remembered Python information.",
        memory_type=MemoryType.SHORT_TERM,
        conversation_id="conversation-1",
    )

    agent = ResearchAgent(
        provider=provider,
        memory_manager=memory_manager,
    )

    request = AgentRequest(
        task_id="task-memory-3",
        description="Help me with Python.",
    )

    await agent.execute(request)

    assert provider.last_request is not None

    prompt = provider.last_request.messages[0].content

    assert "Remembered Python information." not in prompt


@pytest.mark.asyncio
async def test_agent_works_without_memory_manager(
    agent_request: AgentRequest,
) -> None:
    provider = FakeLLMProvider()
    agent = ResearchAgent(provider=provider)

    response = await agent.execute(agent_request)

    assert response.success is True
    assert response.content == "This is a generated test response."

@pytest.mark.asyncio
async def test_agent_stores_successful_interaction() -> None:
    provider = FakeLLMProvider()
    memory_manager = MemoryManager(InMemoryMemoryStore())

    agent = ResearchAgent(
        provider=provider,
        memory_manager=memory_manager,
    )

    request = AgentRequest(
        task_id="task-store-1",
        description="Explain Python programming.",
        conversation_id="conversation-store-1",
    )

    response = await agent.execute(request)

    memories = memory_manager.get_conversation_context(
        "conversation-store-1"
    )

    assert len(memories) == 1
    assert "Explain Python programming." in memories[0].content
    assert "This is a generated test response." in memories[0].content
    assert memories[0].metadata["agent_name"] == "research"
    assert response.metadata["memory_saved"] is True


@pytest.mark.asyncio
async def test_agent_does_not_store_without_conversation_id() -> None:
    provider = FakeLLMProvider()
    memory_manager = MemoryManager(InMemoryMemoryStore())

    agent = ResearchAgent(
        provider=provider,
        memory_manager=memory_manager,
    )

    request = AgentRequest(
        task_id="task-store-2",
        description="Explain Python programming.",
    )

    response = await agent.execute(request)

    assert response.success is True
    assert memory_manager.store.list_memories() == []


@pytest.mark.asyncio
async def test_agent_does_not_store_failed_execution() -> None:
    memory_manager = MemoryManager(InMemoryMemoryStore())

    agent = ResearchAgent(
        provider=FailingLLMProvider(),
        memory_manager=memory_manager,
    )

    request = AgentRequest(
        task_id="task-store-3",
        description="Explain Python programming.",
        conversation_id="conversation-store-3",
    )

    with pytest.raises(AgentExecutionError):
        await agent.execute(request)

    assert (
        memory_manager.get_conversation_context(
            "conversation-store-3"
        )
        == []
    )


@pytest.mark.asyncio
async def test_agent_can_recall_previously_stored_interaction() -> None:
    provider = FakeLLMProvider()
    memory_manager = MemoryManager(InMemoryMemoryStore())

    agent = ResearchAgent(
        provider=provider,
        memory_manager=memory_manager,
    )

    first_request = AgentRequest(
        task_id="task-store-4",
        description="I am learning Python programming.",
        conversation_id="conversation-store-4",
    )

    await agent.execute(first_request)

    second_request = AgentRequest(
        task_id="task-store-5",
        description="Can you help me continue Python programming?",
        conversation_id="conversation-store-4",
    )

    await agent.execute(second_request)

    assert provider.last_request is not None

    prompt = provider.last_request.messages[0].content

    assert "I am learning Python programming." in prompt
    assert "This is a generated test response." in prompt


@pytest.mark.asyncio
async def test_agent_recalls_long_term_memory_across_conversations() -> None:
    provider = FakeLLMProvider()
    memory_manager = MemoryManager(InMemoryMemoryStore())

    memory_manager.remember(
        "The user prefers Python for backend development.",
        memory_type=MemoryType.LONG_TERM,
        owner_id="user-1",
    )

    agent = ResearchAgent(
        provider=provider,
        memory_manager=memory_manager,
    )

    request = AgentRequest(
        task_id="identity-1",
        description="Help me with Python backend development.",
        conversation_id="new-conversation",
        user_id="user-1",
    )

    await agent.execute(request)

    assert provider.last_request is not None
    prompt = provider.last_request.messages[0].content

    assert "prefers Python for backend development" in prompt
    assert "long_term" in prompt


@pytest.mark.asyncio
async def test_agent_never_recalls_another_users_long_term_memory() -> None:
    provider = FakeLLMProvider()
    memory_manager = MemoryManager(InMemoryMemoryStore())

    memory_manager.remember(
        "Private preference belonging to user one.",
        memory_type=MemoryType.LONG_TERM,
        owner_id="user-1",
    )

    agent = ResearchAgent(
        provider=provider,
        memory_manager=memory_manager,
    )

    request = AgentRequest(
        task_id="identity-2",
        description="Tell me about my private preference.",
        conversation_id="conversation-2",
        user_id="user-2",
    )

    await agent.execute(request)

    assert provider.last_request is not None
    prompt = provider.last_request.messages[0].content

    assert "Private preference belonging to user one." not in prompt


@pytest.mark.asyncio
async def test_agent_does_not_recall_long_term_memory_without_user_id() -> None:
    provider = FakeLLMProvider()
    memory_manager = MemoryManager(InMemoryMemoryStore())

    memory_manager.remember(
        "The user likes building Python projects.",
        memory_type=MemoryType.LONG_TERM,
        owner_id="user-1",
    )

    agent = ResearchAgent(
        provider=provider,
        memory_manager=memory_manager,
    )

    request = AgentRequest(
        task_id="identity-3",
        description="Help me build Python projects.",
        conversation_id="anonymous-conversation",
    )

    await agent.execute(request)

    assert provider.last_request is not None
    prompt = provider.last_request.messages[0].content

    assert "likes building Python projects" not in prompt


@pytest.mark.asyncio
async def test_agent_stores_short_term_memory_with_owner_id() -> None:
    provider = FakeLLMProvider()
    memory_manager = MemoryManager(InMemoryMemoryStore())

    agent = ResearchAgent(
        provider=provider,
        memory_manager=memory_manager,
    )

    request = AgentRequest(
        task_id="identity-4",
        description="I am learning Python.",
        conversation_id="conversation-4",
        user_id="user-4",
    )

    await agent.execute(request)

    memories = memory_manager.store.list_memories(
        memory_type=MemoryType.SHORT_TERM,
        conversation_id="conversation-4",
        owner_id="user-4",
    )

    assert len(memories) == 1
    assert memories[0].owner_id == "user-4"


@pytest.mark.asyncio
async def test_agent_isolates_short_term_memories_by_owner() -> None:
    provider = FakeLLMProvider()
    memory_manager = MemoryManager(InMemoryMemoryStore())

    memory_manager.remember(
        "Secret conversation detail for user one.",
        memory_type=MemoryType.SHORT_TERM,
        conversation_id="shared-conversation",
        owner_id="user-1",
    )

    agent = ResearchAgent(
        provider=provider,
        memory_manager=memory_manager,
    )

    request = AgentRequest(
        task_id="identity-5",
        description="Tell me the secret conversation detail.",
        conversation_id="shared-conversation",
        user_id="user-2",
    )

    await agent.execute(request)

    assert provider.last_request is not None
    prompt = provider.last_request.messages[0].content

    assert "Secret conversation detail for user one." not in prompt
