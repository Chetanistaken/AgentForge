
from dataclasses import dataclass, field
from typing import Any


@dataclass
class AgentRequest:
    """Represents a task submitted to an agent."""

    task_id: str
    description: str
    context: dict[str, Any] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)
    conversation_id: str | None = None
    user_id: str | None = None


@dataclass
class AgentResponse:
    """Represents the standardized response from an agent."""

    task_id: str
    agent_name: str
    content: Any
    success: bool = True
    metadata: dict[str, Any] = field(default_factory=dict)
