
from agentforge.agents.base import BaseAgent
from agentforge.core.exceptions import (
    AgentNotFoundError,
    DuplicateAgentError,
)


class AgentRegistry:
    """Stores and provides access to registered specialist agents."""

    def __init__(self) -> None:
        self._agents: dict[str, BaseAgent] = {}

    def register(self, agent: BaseAgent) -> None:
        """Register an agent using its unique name."""

        name = agent.name.strip().lower()

        if not name:
            raise ValueError("Agent name cannot be empty.")

        if name in self._agents:
            raise DuplicateAgentError(
                f"Agent '{name}' is already registered."
            )

        self._agents[name] = agent

    def unregister(self, name: str) -> BaseAgent:
        """Remove and return a registered agent."""

        normalized_name = name.strip().lower()

        if normalized_name not in self._agents:
            raise AgentNotFoundError(
                f"Agent '{normalized_name}' is not registered."
            )

        return self._agents.pop(normalized_name)

    def get(self, name: str) -> BaseAgent:
        """Retrieve an agent by name."""

        normalized_name = name.strip().lower()

        if normalized_name not in self._agents:
            raise AgentNotFoundError(
                f"Agent '{normalized_name}' is not registered."
            )

        return self._agents[normalized_name]

    def list_agents(self) -> list[BaseAgent]:
        """Return all registered agents."""

        return list(self._agents.values())

    def find_by_capabilities(
        self,
        capabilities: set[str],
    ) -> list[BaseAgent]:
        """Return agents that support every requested capability."""

        return [
            agent
            for agent in self._agents.values()
            if capabilities.issubset(set(agent.capabilities))
        ]

    def __len__(self) -> int:
        return len(self._agents)
