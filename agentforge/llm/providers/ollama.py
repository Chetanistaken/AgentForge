import httpx

from agentforge.llm.base import BaseLLMProvider
from agentforge.llm.models import GenerationRequest, GenerationResponse


class OllamaProvider(BaseLLMProvider):
    provider_name = "ollama"

    def __init__(
        self,
        model: str = "llama3.2",
        base_url: str = "http://localhost:11434",
        timeout: float = 60.0,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        super().__init__(
            model=model,
            base_url=base_url,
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

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": request.temperature,
                "num_predict": request.max_tokens,
            },
        }

        data = await self.post(
            f"{self.base_url}/api/chat",
            payload,
        )

        try:
            content = data["message"]["content"]
        except (KeyError, TypeError) as error:
            from agentforge.core.exceptions import LLMRequestError

            raise LLMRequestError(
                "Ollama returned an unexpected response."
            ) from error

        return GenerationResponse(
            content=content,
            provider=self.provider_name,
            model=data.get("model", self.model),
            usage={
                "prompt_tokens": data.get("prompt_eval_count", 0),
                "completion_tokens": data.get("eval_count", 0),
            },
        )