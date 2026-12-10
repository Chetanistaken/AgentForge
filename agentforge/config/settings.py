import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    environment: str = "development"
    log_level: str = "INFO"
    default_provider: str = "ollama"
    model: str = "llama3.2"
    api_host: str = "127.0.0.1"
    api_port: int = 8000

    @classmethod
    def from_environment(cls) -> "Settings":
        return cls(
            environment=os.getenv("AGENTFORGE_ENVIRONMENT", "development"),
            log_level=os.getenv("AGENTFORGE_LOG_LEVEL", "INFO"),
            default_provider=os.getenv("DEFAULT_PROVIDER", "ollama"),
            model=os.getenv("AGENTFORGE_MODEL", "llama3.2"),
            api_host=os.getenv("AGENTFORGE_API_HOST", "127.0.0.1"),
            api_port=int(os.getenv("AGENTFORGE_API_PORT", "8000")),
        )
settings = Settings.from_environment()        