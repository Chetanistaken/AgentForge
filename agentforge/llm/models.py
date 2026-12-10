from dataclasses import dataclass, field
from typing import Any


@dataclass
class ChatMessage:
    role: str
    content: str


@dataclass
class GenerationRequest:
    messages: list[ChatMessage]
    temperature: float = 0.7
    max_tokens: int = 1024
    system_prompt: str | None = None


@dataclass
class GenerationResponse:
    content: str
    provider: str
    model: str
    usage: dict[str, Any] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)