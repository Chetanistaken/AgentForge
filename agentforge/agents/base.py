
import json
from typing import Any

from agentforge.agents.models import AgentRequest, AgentResponse
from agentforge.core.exceptions import (
    AgentExecutionError,
    AgentNotConfiguredError,
)
from agentforge.llm.base import BaseLLMProvider
from agentforge.llm.models import (
    ChatMessage,
    GenerationRequest,
    GenerationResponse,
)


class BaseAgent:
    name = "base"
    description = "Base class for AgentForge agents."
    capabilities: tuple[str, ...] = ()

    system_prompt = (
        "You are an AI agent operating within AgentForge. "
        "Complete the user's task accurately and clearly."
    )
    temperature = 0.7
    max_tokens = 1024

    def __init__(
        self,
        provider: BaseLLMProvider | None = None,
    ) -> None:
        self.provider = provider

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

        if isinstance(result, GenerationResponse):
            return AgentResponse(
                task_id=request.task_id,
                agent_name=self.name,
                content=result.content,
                metadata={
                    "provider": result.provider,
                    "model": result.model,
                    "usage": result.usage,
                    "llm_metadata": result.metadata,
                },
            )

        return AgentResponse(
            task_id=request.task_id,
            agent_name=self.name,
            content=result,
        )

    def build_generation_request(
        self,
        request: AgentRequest,
    ) -> GenerationRequest:
        """Convert an agent request into an LLM generation request."""

        prompt = request.description

        if request.context:
            context_json = json.dumps(
                request.context,
                ensure_ascii=False,
                default=str,
                indent=2,
            )
            prompt = (
                f"{request.description}\n\n"
                f"Additional context:\n{context_json}"
            )

        return GenerationRequest(
            messages=[
                ChatMessage(
                    role="user",
                    content=prompt,
                )
            ],
            temperature=self.temperature,
            max_tokens=self.max_tokens,
            system_prompt=self.system_prompt,
        )

    async def run(
        self,
        request: AgentRequest,
    ) -> Any:
        """Execute the task using the configured LLM provider."""

        if self.provider is None:
            raise AgentNotConfiguredError(
                f"Agent '{self.name}' has no LLM provider configured."
            )

        generation_request = self.build_generation_request(request)
        return await self.provider.generate(generation_request)
