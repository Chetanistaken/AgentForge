import httpx

from agentforge.core.exceptions import LLMRequestError
from agentforge.llm.base import BaseLLMProvider
from agentforge.llm.models import GenerationRequest, GenerationResponse


class AnthropicProvider(BaseLLMProvider):
    provider_name = "anthropic"

    def __init__(
        self,
        model: str,
        api_key: str,
        base_url: str = "https://api.anthropic.com",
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
        payload = {
            "model": self.model,
            "messages": [
                {"role": message.role, "content": message.content}
                for message in request.messages
            ],
            "max_tokens": request.max_tokens,
            "temperature": request.temperature,
        }

        if request.system_prompt:
            payload["system"] = request.system_prompt

        data = await self.post(
            f"{self.base_url}/v1/messages",
            payload,
            headers={
                "x-api-key": self.api_key or "",
                "anthropic-version": "2023-06-01",
            },
        )

        try:
            content = "".join(
                block["text"]
                for block in data["content"]
                if block.get("type") == "text"
            )
        except (KeyError, TypeError) as error:
            raise LLMRequestError(
                "Anthropic returned an unexpected response."
            ) from error

        return GenerationResponse(
            content=content,
            provider=self.provider_name,
            model=data.get("model", self.model),
            usage=data.get("usage", {}),
        )