import httpx
import pytest

from agentforge.core.exceptions import (
    LLMConfigurationError,
    LLMRequestError,
)
from agentforge.llm import (
    AnthropicProvider,
    ChatMessage,
    GeminiProvider,
    GenerationRequest,
    LLMConfig,
    LLMFactory,
    OllamaProvider,
    OpenAICompatibleProvider,
)


def make_request() -> GenerationRequest:
    return GenerationRequest(
        messages=[ChatMessage(role="user", content="Hello")],
        system_prompt="You are a helpful assistant.",
    )


def test_default_config() -> None:
    config = LLMConfig()

    assert config.provider == "ollama"
    assert config.model == "llama3.2"


def test_config_rejects_unsupported_provider() -> None:
    config = LLMConfig(provider="unknown")

    with pytest.raises(LLMConfigurationError):
        config.validate()


def test_config_requires_api_key() -> None:
    config = LLMConfig(provider="openai")

    with pytest.raises(LLMConfigurationError):
        config.validate()


@pytest.mark.parametrize(
    ("provider", "expected_type"),
    [
        ("ollama", OllamaProvider),
        ("openai", OpenAICompatibleProvider),
        ("anthropic", AnthropicProvider),
        ("gemini", GeminiProvider),
    ],
)
def test_factory_creates_provider(
    provider: str,
    expected_type: type,
) -> None:
    config = LLMConfig(
        provider=provider,
        api_key="test-key" if provider != "ollama" else None,
    )

    instance = LLMFactory.create(config)

    assert isinstance(instance, expected_type)


@pytest.mark.asyncio
async def test_ollama_generation() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "model": "llama3.2",
                "message": {"role": "assistant", "content": "Hello back"},
                "prompt_eval_count": 5,
                "eval_count": 3,
            },
        )

    async with httpx.AsyncClient(
        transport=httpx.MockTransport(handler)
    ) as client:
        provider = OllamaProvider(client=client)
        response = await provider.generate(make_request())

    assert response.content == "Hello back"
    assert response.provider == "ollama"
    assert response.usage["prompt_tokens"] == 5


@pytest.mark.asyncio
async def test_openai_compatible_generation() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "Bearer test-key"

        return httpx.Response(
            200,
            json={
                "model": "test-model",
                "choices": [
                    {"message": {"role": "assistant", "content": "Generated"}}
                ],
                "usage": {"total_tokens": 10},
            },
        )

    async with httpx.AsyncClient(
        transport=httpx.MockTransport(handler)
    ) as client:
        provider = OpenAICompatibleProvider(
            model="test-model",
            api_key="test-key",
            client=client,
        )
        response = await provider.generate(make_request())

    assert response.content == "Generated"
    assert response.usage["total_tokens"] == 10


@pytest.mark.asyncio
async def test_anthropic_generation() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers["x-api-key"] == "test-key"

        return httpx.Response(
            200,
            json={
                "model": "claude-test",
                "content": [{"type": "text", "text": "Anthropic response"}],
                "usage": {"input_tokens": 4, "output_tokens": 6},
            },
        )

    async with httpx.AsyncClient(
        transport=httpx.MockTransport(handler)
    ) as client:
        provider = AnthropicProvider(
            model="claude-test",
            api_key="test-key",
            client=client,
        )
        response = await provider.generate(make_request())

    assert response.content == "Anthropic response"
    assert response.provider == "anthropic"


@pytest.mark.asyncio
async def test_gemini_generation() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.params["key"] == "test-key"

        return httpx.Response(
            200,
            json={
                "candidates": [
                    {
                        "content": {
                            "parts": [{"text": "Gemini response"}]
                        }
                    }
                ],
                "usageMetadata": {"totalTokenCount": 12},
            },
        )

    async with httpx.AsyncClient(
        transport=httpx.MockTransport(handler)
    ) as client:
        provider = GeminiProvider(
            model="gemini-test",
            api_key="test-key",
            client=client,
        )
        response = await provider.generate(make_request())

    assert response.content == "Gemini response"
    assert response.provider == "gemini"


@pytest.mark.asyncio
async def test_provider_wraps_http_errors() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(500, text="Server error")

    async with httpx.AsyncClient(
        transport=httpx.MockTransport(handler)
    ) as client:
        provider = OllamaProvider(client=client)

        with pytest.raises(LLMRequestError):
            await provider.generate(make_request())