import os
from dataclasses import dataclass

from agentforge.core.exceptions import LLMConfigurationError


@dataclass(frozen=True)
class LLMConfig:
    provider: str = "ollama"
    model: str = "llama3.2"
    base_url: str | None = None
    api_key: str | None = None
    timeout: float = 60.0

    @classmethod
    def from_environment(cls) -> "LLMConfig":
        return cls(
            provider=os.getenv("AGENTFORGE_DEFAULT_PROVIDER", "ollama").lower(),
            model=os.getenv("AGENTFORGE_MODEL", "llama3.2"),
            base_url=os.getenv("AGENTFORGE_LLM_BASE_URL") or None,
            api_key=os.getenv("AGENTFORGE_LLM_API_KEY") or None,
            timeout=float(os.getenv("AGENTFORGE_LLM_TIMEOUT", "60")),
        )

    def validate(self) -> None:
        supported = {"ollama", "openai", "anthropic", "gemini"}

        if self.provider not in supported:
            raise LLMConfigurationError(
                f"Unsupported provider '{self.provider}'. "
                f"Supported providers: {', '.join(sorted(supported))}."
            )

        if not self.model.strip():
            raise LLMConfigurationError("Model name cannot be empty.")

        if self.timeout <= 0:
            raise LLMConfigurationError("Timeout must be greater than zero.")

        if self.provider != "ollama" and not self.api_key:
            raise LLMConfigurationError(
                f"An API key is required for provider '{self.provider}'."
            )