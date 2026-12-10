from dataclasses import dataclass, field
from typing import Any


@dataclass
class AgentRequest:
    task_id: str
    description: str
    context: dict[str, Any] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class AgentResponse:
    task_id: str
    agent_name: str
    content: Any
    success: bool = True
    metadata: dict[str, Any] = field(default_factory=dict)