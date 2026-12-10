from typing import Any

from agentforge.agents.models import AgentRequest, AgentResponse
from agentforge.core.exceptions import (
    AgentExecutionError,
    AgentNotConfiguredError,
)


class BaseAgent:
    name = "base"
    description = "Base class for AgentForge agents."
    capabilities: tuple[str, ...] = ()

    async def execute(self, request: AgentRequest) -> AgentResponse:
        """Validate a request, execute the agent, and standardize its response."""

        if not request.task_id.strip():
            raise AgentExecutionError("Task ID cannot be empty.")

        if not request.description.strip():
            raise AgentExecutionError("Task description cannot be empty.")

        try:
            result = await self.run(request)

        except AgentExecutionError:
            raise

        except Exception as error:
            raise AgentExecutionError(
                f"Agent '{self.name}' failed: {error}"
            ) from error

        return AgentResponse(
            task_id=request.task_id,
            agent_name=self.name,
            content=result,
        )

    async def run(self, request: AgentRequest) -> Any:
        """Implement the actual agent behavior in a subclass."""

        raise AgentNotConfiguredError(
            f"Agent '{self.name}' has no execution backend configured yet."
        )