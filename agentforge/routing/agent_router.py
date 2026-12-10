
from dataclasses import dataclass

from agentforge.agents.base import BaseAgent
from agentforge.agents.models import AgentRequest
from agentforge.agents.specialists import (
    AutomationAgent,
    CodingAgent,
    PlanningAgent,
    ResearchAgent,
    VerificationAgent,
)
from agentforge.core.exceptions import (
    AmbiguousAgentError,
    NoSuitableAgentError,
)
from agentforge.routing.registry import AgentRegistry
from agentforge.routing.strategies import KeywordRoutingStrategy


@dataclass(frozen=True)
class RoutingDecision:
    """Describes the result of an agent routing operation."""

    agent: BaseAgent
    matched_capabilities: tuple[str, ...]
    strategy: str


class AgentRouter:
    """Selects specialist agents based on task requirements."""

    def __init__(
        self,
        registry: AgentRegistry | None = None,
        strategy: KeywordRoutingStrategy | None = None,
    ) -> None:
        self.registry = registry if registry is not None else AgentRegistry()
        self.strategy = (
            strategy if strategy is not None else KeywordRoutingStrategy()
        )

        if registry is None:
            self.register_default_agents()

    def register_default_agents(self) -> None:
        """Register AgentForge's built-in specialist agents."""

        for agent in (
            PlanningAgent(),
            ResearchAgent(),
            CodingAgent(),
            AutomationAgent(),
            VerificationAgent(),
        ):
            self.registry.register(agent)

    def register_agent(self, agent: BaseAgent) -> None:
        """Register an additional specialist agent."""

        self.registry.register(agent)

    def route(
        self,
        request: AgentRequest,
        agent_name: str | None = None,
        required_capabilities: set[str] | None = None,
    ) -> RoutingDecision:
        """Select an agent for a task.

        An explicitly requested agent takes precedence. Otherwise, the
        router uses supplied capabilities or infers them from the task.
        """

        if agent_name is not None:
            agent = self.registry.get(agent_name)

            required = {
                capability.strip().lower()
                for capability in (required_capabilities or set())
                if capability.strip()
            }

            matched = set(agent.capabilities).intersection(required)

            if required and matched != required:
                raise NoSuitableAgentError(
                    f"Agent '{agent.name}' does not support all "
                    "required capabilities."
                )

            return RoutingDecision(
                agent=agent,
                matched_capabilities=tuple(sorted(matched)),
                strategy="explicit",
            )

        capabilities = (
            required_capabilities
            if required_capabilities is not None
            else self.strategy.infer_capabilities(request.description)
        )

        normalized_capabilities = {
            capability.strip().lower()
            for capability in capabilities
            if capability.strip()
        }

        if not normalized_capabilities:
            raise NoSuitableAgentError(
                "Could not determine the capabilities required for this task."
            )

        candidates = self.registry.find_by_capabilities(
            normalized_capabilities
        )

        if not candidates:
            raise NoSuitableAgentError(
                "No registered agent supports all required capabilities: "
                f"{', '.join(sorted(normalized_capabilities))}."
            )

        if len(candidates) > 1:
            names = ", ".join(sorted(agent.name for agent in candidates))
            raise AmbiguousAgentError(
                f"Multiple agents match the requested capabilities: {names}."
            )

        selected_agent = candidates[0]

        return RoutingDecision(
            agent=selected_agent,
            matched_capabilities=tuple(sorted(normalized_capabilities)),
            strategy="capability",
        )
