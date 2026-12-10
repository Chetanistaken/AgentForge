
from pathlib import Path
from typing import Any

from agentforge.core.exceptions import (
    ToolExecutionError,
    ToolValidationError,
)
from agentforge.tools.base import BaseTool, ToolResult


class FileSystemTool(BaseTool):
    """Provides restricted file access inside a configured workspace."""

    name = "filesystem"
    description = (
        "Reads, writes, and lists files inside an assigned workspace."
    )
    required_permissions = frozenset({"filesystem"})

    def __init__(
        self,
        workspace: str | Path,
        max_file_size: int = 1_000_000,
    ) -> None:
        self.workspace = Path(workspace).expanduser().resolve()
        self.max_file_size = max_file_size

        if not self.workspace.exists():
            self.workspace.mkdir(parents=True, exist_ok=True)

        if not self.workspace.is_dir():
            raise ValueError("Workspace must be a directory.")

        if max_file_size <= 0:
            raise ValueError("Maximum file size must be positive.")

        super().__init__()

    def _resolve_path(self, relative_path: str) -> Path:
        """Resolve a path and ensure it remains inside the workspace."""
        if not isinstance(relative_path, str) or not relative_path.strip():
            raise ToolValidationError("A non-empty path is required.")

        requested_path = Path(relative_path)

        if requested_path.is_absolute():
            raise ToolValidationError("Absolute paths are not allowed.")

        resolved_path = (self.workspace / requested_path).resolve()

        try:
            resolved_path.relative_to(self.workspace)
        except ValueError as exc:
            raise ToolValidationError(
                "Path is outside the configured workspace."
            ) from exc

        return resolved_path

    def validate_arguments(self, arguments: dict[str, Any]) -> None:
        super().validate_arguments(arguments)

        operation = arguments.get("operation")

        if operation not in {"read", "write", "list"}:
            raise ToolValidationError(
                "Operation must be 'read', 'write', or 'list'."
            )

        expected_keys = {
            "read": {"operation", "path"},
            "write": {"operation", "path", "content"},
            "list": {"operation", "path"},
        }

        if set(arguments) != expected_keys[operation]:
            raise ToolValidationError(
                f"Invalid arguments for filesystem operation '{operation}'."
            )

        self._resolve_path(arguments["path"])

        if operation == "write" and not isinstance(
            arguments["content"], str
        ):
            raise ToolValidationError("File content must be a string.")

    async def execute(self, arguments: dict[str, Any]) -> ToolResult:
        self.validate_arguments(arguments)

        operation = arguments["operation"]
        path = self._resolve_path(arguments["path"])

        try:
            if operation == "read":
                if not path.is_file():
                    raise ToolExecutionError("Requested file does not exist.")

                if path.stat().st_size > self.max_file_size:
                    raise ToolExecutionError(
                        "File exceeds the configured size limit."
                    )

                content = path.read_text(encoding="utf-8")

                return ToolResult(
                    tool_name=self.name,
                    success=True,
                    output=content,
                    metadata={"operation": operation, "path": str(path)},
                )

            if operation == "write":
                content = arguments["content"]

                if len(content.encode("utf-8")) > self.max_file_size:
                    raise ToolValidationError(
                        "Content exceeds the configured size limit."
                    )

                path.parent.mkdir(parents=True, exist_ok=True)

                # Resolve again after creating parent directories.
                path = self._resolve_path(arguments["path"])
                path.write_text(content, encoding="utf-8")

                return ToolResult(
                    tool_name=self.name,
                    success=True,
                    output=f"Successfully wrote {len(content)} characters.",
                    metadata={"operation": operation, "path": str(path)},
                )

            if operation == "list":
                if not path.is_dir():
                    raise ToolExecutionError(
                        "Requested path is not a directory."
                    )

                entries = sorted(
                    item.name for item in path.iterdir()
                )

                return ToolResult(
                    tool_name=self.name,
                    success=True,
                    output=entries,
                    metadata={"operation": operation, "path": str(path)},
                )

            raise ToolValidationError("Unsupported filesystem operation.")

        except (OSError, UnicodeError) as exc:
            raise ToolExecutionError(
                f"Filesystem operation failed: {exc}"
            ) from exc
