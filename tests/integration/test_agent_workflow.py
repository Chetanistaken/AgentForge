
import pytest

from agentforge.agents.models import AgentRequest
from agentforge.agents.specialists import ResearchAgent
from agentforge.core.orchestrator import Orchestrator
from agentforge.llm.base import BaseLLMProvider
from agentforge.llm.models import GenerationRequest, GenerationResponse
from agentforge.memory import InMemoryMemoryStore, MemoryManager
from agentforge.memory.models import MemoryType
from agentforge.routing.agent_router import AgentRouter


class FakeLLMProvider(BaseLLMProvider):
    provider_name = "fake"

    def __init__(self) -> None:
        super().__init__(
            model="integration-test-model",
            base_url="http://localhost",
        )

    async def generate(
        self,
        request: GenerationRequest,
    ) -> GenerationResponse:
        return GenerationResponse(
            content="Python is a versatile programming language.",
            provider=self.provider_name,
            model=self.model,
            usage={
                "prompt_tokens": 10,
                "completion_tokens": 8,
            },
        )


@pytest.mark.asyncio
async def test_complete_agent_workflow_with_memory() -> None:
    # 1. Prepare a task through the orchestrator.
    orchestrator = Orchestrator()

    orchestration = orchestrator.prepare_task(
        task_id="integration-task-001",
        description="Research Python programming.",
        steps=[
            "Gather information about Python.",
            "Summarize the findings.",
        ],
    )

    assert orchestration.task.task_id == "integration-task-001"
    assert len(orchestration.execution_order) == 2

    # 2. Configure memory and the LLM provider.
    memory_manager = MemoryManager(InMemoryMemoryStore())
    provider = FakeLLMProvider()

    research_agent = ResearchAgent(
        provider=provider,
        memory_manager=memory_manager,
    )

    # 3. Register and route to the research agent.
    from agentforge.routing.registry import AgentRegistry
    
    router = AgentRouter(registry=AgentRegistry())
    router.register_agent(research_agent)

    request = AgentRequest(
        task_id="integration-task-001",
        description="Research Python programming.",
        conversation_id="integration-conversation-001",
        user_id="integration-user-001",
    )

    decision = router.route(
        request,
        agent_name="research",
    )

    assert decision.agent is research_agent
    assert decision.strategy == "explicit"

    # 4. Execute the selected agent.
    response = await decision.agent.execute(request)

    assert response.success is True
    assert response.content == (
        "Python is a versatile programming language."
    )

    # 5. Verify that the interaction was stored.
    memories = memory_manager.store.list_memories(
        memory_type=MemoryType.SHORT_TERM,
        conversation_id="integration-conversation-001",
        owner_id="integration-user-001",
    )

    assert len(memories) == 1
    assert "Research Python programming." in memories[0].content
    assert memories[0].owner_id == "integration-user-001"

    # 6. Verify that the same user can recall the memory.
    recalled = memory_manager.recall(
        query="Python programming",
        memory_type=MemoryType.SHORT_TERM,
        conversation_id="integration-conversation-001",
        owner_id="integration-user-001",
    )

    assert len(recalled) == 1

    # 7. Verify that another user cannot retrieve it.
    isolated = memory_manager.recall(
        query="Python programming",
        memory_type=MemoryType.SHORT_TERM,
        conversation_id="integration-conversation-001",
        owner_id="different-user",
    )

    assert isolated == []

