
from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field

from agentforge.core.exceptions import ToolPermissionError


@dataclass(frozen=True)
class ToolExecutionPolicy:
    """Defines which tools may execute and which require approval.

    An empty allowlist (None) means all tools are eligible unless denied.
    Denied tools always take precedence over the allowlist.
    """

    allowed_tools: frozenset[str] | None = None
    denied_tools: frozenset[str] = field(default_factory=frozenset)

    approval_required_tools: frozenset[str] = field(
        default_factory=frozenset
    )
    approval_required_permissions: frozenset[str] = field(
        default_factory=frozenset
    )

    def __post_init__(self) -> None:
        collections = {
            "allowed_tools": self.allowed_tools,
            "denied_tools": self.denied_tools,
            "approval_required_tools": self.approval_required_tools,
            "approval_required_permissions": (
                self.approval_required_permissions
            ),
        }

        for field_name, values in collections.items():
            if values is None:
                continue

            if any(
                not isinstance(value, str) or not value.strip()
                for value in values
            ):
                raise ValueError(
                    f"{field_name} must contain non-empty strings."
                )

    def ensure_tool_allowed(self, tool_name: str) -> None:
        """Raise an exception if the policy blocks a tool."""
        if not isinstance(tool_name, str) or not tool_name.strip():
            raise ValueError("Tool name must be a non-empty string.")

        if tool_name in self.denied_tools:
            raise ToolPermissionError(
                f"Execution of tool '{tool_name}' is explicitly denied."
            )

        if (
            self.allowed_tools is not None
            and tool_name not in self.allowed_tools
        ):
            raise ToolPermissionError(
                f"Tool '{tool_name}' is not included in the allowed tools."
            )

    def requires_approval(
        self,
        tool_name: str,
        required_permissions: Iterable[str] = (),
    ) -> bool:
        """Determine whether a tool execution requires human approval."""
        if not isinstance(tool_name, str) or not tool_name.strip():
            raise ValueError("Tool name must be a non-empty string.")

        permissions = set(required_permissions)

        return (
            tool_name in self.approval_required_tools
            or bool(
                permissions & self.approval_required_permissions
            )
        )
