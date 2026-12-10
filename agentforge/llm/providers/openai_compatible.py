from typing import Any

import httpx

from agentforge.core.exceptions import LLMRequestError
from agentforge.llm.base import BaseLLMProvider
from agentforge.llm.models import GenerationRequest, GenerationResponse


class OpenAICompatibleProvider(BaseLLMProvider):
    provider_name = "openai"

    def __init__(
        self,
        model: str,
        api_key: str,
        base_url: str = "https://api.openai.com/v1",
        timeout: float = 60.0,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        super().__init__(
            model=model,
            base_url=base_url,
            api_key=api_key,
            timeout=timeout,
            client=client,
        )

    async def generate(
        self,
        request: GenerationRequest,
    ) -> GenerationResponse:
        messages = []

        if request.system_prompt:
            messages.append({
                "role": "system",
                "content": request.system_prompt,
            })

        messages.extend(
            {"role": message.role, "content": message.content}
            for message in request.messages
        )

        payload: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": request.temperature,
            "max_tokens": request.max_tokens,
        }
        

        data = await self.post(
            f"{self.base_url}/chat/completions",
            payload,
            headers={"Authorization": f"Bearer {self.api_key}"},
        )

        try:
            content = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as error:
            raise LLMRequestError(
                "OpenAI-compatible provider returned an unexpected response."
            ) from error

        return GenerationResponse(
            content=content,
            provider=self.provider_name,
            model=data.get("model", self.model),
            usage=data.get("usage", {}),
        )