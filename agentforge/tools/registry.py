
from agentforge.core.exceptions import (
    DuplicateToolError,
    ToolNotFoundError,
)
from agentforge.tools.base import BaseTool


class ToolRegistry:
    """Stores and manages registered tools."""

    def __init__(self) -> None:
        self._tools: dict[str, BaseTool] = {}

    def register(self, tool: BaseTool) -> None:
        """Register a tool."""
        if tool.name in self._tools:
            raise DuplicateToolError(
                f"Tool '{tool.name}' is already registered."
            )

        self._tools[tool.name] = tool

    def unregister(self, name: str) -> None:
        """Remove a registered tool."""
        if name not in self._tools:
            raise ToolNotFoundError(f"Tool '{name}' is not registered.")

        del self._tools[name]

    def get(self, name: str) -> BaseTool:
        """Retrieve a tool by name."""
        tool = self._tools.get(name)

        if tool is None:
            raise ToolNotFoundError(f"Tool '{name}' is not registered.")

        return tool

    def list_tools(self) -> list[BaseTool]:
        """Return all registered tools."""
        return list(self._tools.values())

    def list_names(self) -> list[str]:
        """Return the names of registered tools."""
        return list(self._tools.keys())

    def __len__(self) -> int:
        return len(self._tools)
