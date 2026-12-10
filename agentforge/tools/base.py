
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, ClassVar

from agentforge.core.exceptions import ToolValidationError


@dataclass
class ToolRequest:
    """Represents a request to execute a tool."""

    tool_name: str
    arguments: dict[str, Any] = field(default_factory=dict)
    request_id: str | None = None


@dataclass
class ToolResult:
    """Represents the result of a tool execution."""

    tool_name: str
    success: bool
    output: Any = None
    error: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


class BaseTool(ABC):
    """Abstract base class for all AgentForge tools."""

    name: str
    description: str
    required_permissions: ClassVar[frozenset[str]] = frozenset()

    def __init__(self) -> None:
        if not getattr(self, "name", ""):
            raise ValueError("Tool must define a name.")

        if not getattr(self, "description", ""):
            raise ValueError("Tool must define a description.")

    def validate_arguments(self, arguments: dict[str, Any]) -> None:
        """Validate arguments before execution."""
        if not isinstance(arguments, dict):
            raise ToolValidationError("Tool arguments must be a dictionary.")

    @abstractmethod
    async def execute(self, arguments: dict[str, Any]) -> ToolResult:
        """Execute the tool asynchronously."""
        raise NotImplementedError
