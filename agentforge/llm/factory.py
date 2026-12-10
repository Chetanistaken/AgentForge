from agentforge.core.exceptions import LLMConfigurationError
from agentforge.llm.base import BaseLLMProvider
from agentforge.llm.config import LLMConfig
from agentforge.llm.providers.anthropic import AnthropicProvider
from agentforge.llm.providers.gemini import GeminiProvider
from agentforge.llm.providers.ollama import OllamaProvider
from agentforge.llm.providers.openai_compatible import OpenAICompatibleProvider


class LLMFactory:
    @staticmethod
    def create(config: LLMConfig | None = None) -> BaseLLMProvider:
        config = config or LLMConfig.from_environment()
        config.validate()

        if config.provider == "ollama":
            return OllamaProvider(
                model=config.model,
                base_url=config.base_url or "http://localhost:11434",
                timeout=config.timeout,
            )

        if config.provider == "openai":
            return OpenAICompatibleProvider(
                model=config.model,
                api_key=config.api_key or "",
                base_url=config.base_url or "https://api.openai.com/v1",
                timeout=config.timeout,
            )

        if config.provider == "anthropic":
            return AnthropicProvider(
                model=config.model,
                api_key=config.api_key or "",
                base_url=config.base_url or "https://api.anthropic.com",
                timeout=config.timeout,
            )

        if config.provider == "gemini":
            return GeminiProvider(
                model=config.model,
                api_key=config.api_key or "",
                base_url=config.base_url or "https://generativelanguage.googleapis.com",
                timeout=config.timeout,
            )

        raise LLMConfigurationError(
            f"Provider '{config.provider}' is not implemented."
        )