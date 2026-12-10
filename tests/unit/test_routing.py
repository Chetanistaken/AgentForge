
import pytest

from agentforge.agents import (
    AgentRequest,
    BaseAgent,
    CodingAgent,
    ResearchAgent,
)
from agentforge.core.exceptions import (
    AgentNotFoundError,
    AmbiguousAgentError,
    DuplicateAgentError,
    NoSuitableAgentError,
)
from agentforge.routing import (
    AgentRegistry,
    AgentRouter,
    KeywordRoutingStrategy,
)


@pytest.fixture
def task_request() -> AgentRequest:
    return AgentRequest(
        task_id="routing-001",
        description="Research artificial intelligence frameworks.",
    )


def test_default_router_registers_all_specialists() -> None:
    router = AgentRouter()

    agents = router.registry.list_agents()

    assert len(agents) == 5
    assert {agent.name for agent in agents} == {
        "planning",
        "research",
        "coding",
        "automation",
        "verification",
    }


def test_registry_registers_and_retrieves_agent() -> None:
    registry = AgentRegistry()
    agent = ResearchAgent()

    registry.register(agent)

    assert registry.get("research") is agent
    assert len(registry) == 1


def test_registry_rejects_duplicate_agent() -> None:
    registry = AgentRegistry()

    registry.register(ResearchAgent())

    with pytest.raises(DuplicateAgentError):
        registry.register(ResearchAgent())


def test_registry_rejects_unknown_agent() -> None:
    registry = AgentRegistry()

    with pytest.raises(AgentNotFoundError):
        registry.get("unknown")


def test_registry_unregisters_agent() -> None:
    registry = AgentRegistry()
    agent = ResearchAgent()
    registry.register(agent)

    removed = registry.unregister("research")

    assert removed is agent
    assert len(registry) == 0


def test_registry_finds_agent_by_capabilities() -> None:
    registry = AgentRegistry()
    research_agent = ResearchAgent()
    coding_agent = CodingAgent()

    registry.register(research_agent)
    registry.register(coding_agent)

    matches = registry.find_by_capabilities(
        {"code_generation", "debugging"}
    )

    assert matches == [coding_agent]


def test_automatic_routing_selects_research_agent(
    task_request: AgentRequest,
) -> None:
    router = AgentRouter()

    decision = router.route(task_request)

    assert decision.agent.name == "research"
    assert decision.strategy == "capability"
    assert "information_gathering" in decision.matched_capabilities


def test_automatic_routing_selects_coding_agent() -> None:
    router = AgentRouter()

    request = AgentRequest(
        task_id="routing-002",
        description="Develop a Python application.",
    )

    decision = router.route(request)

    assert decision.agent.name == "coding"


def test_automatic_routing_selects_planning_agent() -> None:
    router = AgentRouter()

    request = AgentRequest(
        task_id="routing-003",
        description="Create a roadmap and plan the project.",
    )

    decision = router.route(request)

    assert decision.agent.name == "planning"


def test_automatic_routing_selects_automation_agent() -> None:
    router = AgentRouter()

    request = AgentRequest(
        task_id="routing-004",
        description="Automate this repetitive workflow.",
    )

    decision = router.route(request)

    assert decision.agent.name == "automation"


def test_automatic_routing_selects_verification_agent() -> None:
    router = AgentRouter()

    request = AgentRequest(
        task_id="routing-005",
        description="Verify and validate the generated results.",
    )

    decision = router.route(request)

    assert decision.agent.name == "verification"


def test_explicit_routing_selects_requested_agent(
    task_request: AgentRequest,
) -> None:
    router = AgentRouter()

    decision = router.route(
        task_request,
        agent_name="coding",
    )

    assert decision.agent.name == "coding"
    assert decision.strategy == "explicit"


def test_explicit_routing_rejects_unknown_agent(
    task_request: AgentRequest,
) -> None:
    router = AgentRouter()

    with pytest.raises(AgentNotFoundError):
        router.route(
            task_request,
            agent_name="unknown",
        )


def test_routing_uses_explicit_capabilities(
    task_request: AgentRequest,
) -> None:
    router = AgentRouter()

    decision = router.route(
        task_request,
        required_capabilities={"code_generation"},
    )

    assert decision.agent.name == "coding"


def test_routing_rejects_unsupported_capabilities(
    task_request: AgentRequest,
) -> None:
    router = AgentRouter()

    with pytest.raises(NoSuitableAgentError):
        router.route(
            task_request,
            required_capabilities={"quantum_computing"},
        )


def test_routing_rejects_task_without_recognized_capabilities() -> None:
    router = AgentRouter()

    request = AgentRequest(
        task_id="routing-006",
        description="Hello there.",
    )

    with pytest.raises(NoSuitableAgentError):
        router.route(request)


def test_routing_rejects_ambiguous_matches(
    task_request: AgentRequest,
) -> None:
    registry = AgentRegistry()

    first = ResearchAgent()
    second = ResearchAgent()
    second.name = "research_backup"

    registry.register(first)
    registry.register(second)

    router = AgentRouter(registry=registry)

    with pytest.raises(AmbiguousAgentError):
        router.route(
            task_request,
            required_capabilities={"information_gathering"},
        )


def test_router_supports_custom_agent_registration(
    task_request: AgentRequest,
) -> None:
    class CustomResearchAgent(BaseAgent):
        name = "custom_research"
        capabilities = ("information_gathering",)

    registry = AgentRegistry()
    router = AgentRouter(registry=registry)

    custom_agent = CustomResearchAgent()
    router.register_agent(custom_agent)

    decision = router.route(
        task_request,
        agent_name="custom_research",
    )

    assert decision.agent is custom_agent


def test_keyword_strategy_returns_empty_for_unknown_task() -> None:
    strategy = KeywordRoutingStrategy()

    assert strategy.infer_capabilities("Hello there.") == set()
