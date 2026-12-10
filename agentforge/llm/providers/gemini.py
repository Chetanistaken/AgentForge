import httpx

from agentforge.core.exceptions import LLMRequestError
from agentforge.llm.base import BaseLLMProvider
from agentforge.llm.models import GenerationRequest, GenerationResponse


class GeminiProvider(BaseLLMProvider):
    provider_name = "gemini"

    def __init__(
        self,
        model: str,
        api_key: str,
        base_url: str = "https://generativelanguage.googleapis.com",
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
        contents = [
            {
                "role": "model" if message.role == "assistant" else "user",
                "parts": [{"text": message.content}],
            }
            for message in request.messages
        ]

        payload = {
            "contents": contents,
            "generationConfig": {
                "temperature": request.temperature,
                "maxOutputTokens": request.max_tokens,
            },
        }

        if request.system_prompt:
            payload["systemInstruction"] = {
                "parts": [{"text": request.system_prompt}]
            }

        data = await self.post(
            f"{self.base_url}/v1beta/models/{self.model}:generateContent",
            payload,
            params={"key": self.api_key or ""},
        )

        try:
            content = "".join(
                part["text"]
                for part in data["candidates"][0]["content"]["parts"]
                if "text" in part
            )
        except (KeyError, IndexError, TypeError) as error:
            raise LLMRequestError(
                "Gemini returned an unexpected response."
            ) from error

        return GenerationResponse(
            content=content,
            provider=self.provider_name,
            model=self.model,
            usage=data.get("usageMetadata", {}),
        )