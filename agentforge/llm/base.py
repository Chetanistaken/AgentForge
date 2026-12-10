
from abc import ABC, abstractmethod
from typing import Any

import httpx

from agentforge.core.exceptions import LLMRequestError
from agentforge.llm.models import GenerationRequest, GenerationResponse


class BaseLLMProvider(ABC):
    provider_name = "base"

    def __init__(
        self,
        model: str,
        base_url: str,
        api_key: str | None = None,
        timeout: float = 60.0,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.timeout = timeout
        self.client = client

    @staticmethod
    def _parse_response(data: Any) -> dict[str, Any]:
        if not isinstance(data, dict):
            raise LLMRequestError(
                "Provider returned an invalid JSON response."
            )
        return data

    async def post(
        self,
        url: str,
        payload: dict[str, Any],
        headers: dict[str, str] | None = None,
        params: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        try:
            if self.client is not None:
                response = await self.client.post(
                    url,
                    json=payload,
                    headers=headers,
                    params=params,
                    timeout=self.timeout,
                )
                response.raise_for_status()
                return self._parse_response(response.json())

            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    url,
                    json=payload,
                    headers=headers,
                    params=params,
                )
                response.raise_for_status()
                return self._parse_response(response.json())

        except httpx.HTTPError as error:
            raise LLMRequestError(
                f"{self.provider_name} request failed: {error}"
            ) from error

        except ValueError as error:
            raise LLMRequestError(
                f"{self.provider_name} returned invalid JSON."
            ) from error

    @abstractmethod
    async def generate(
        self,
        request: GenerationRequest,
    ) -> GenerationResponse:
        """Generate a response using the configured language model."""
        raise NotImplementedError
