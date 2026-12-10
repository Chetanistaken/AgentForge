
from __future__ import annotations

from collections.abc import Iterable

from agentforge.core.exceptions import ToolPermissionError


class PermissionManager:
    """Manages permissions granted to agents and other principals.

    Permissions are denied by default. A principal must explicitly receive
    every permission required by a tool before it can execute that tool.
    """

    def __init__(self) -> None:
        self._permissions: dict[str, set[str]] = {}

    @staticmethod
    def _validate_principal(principal: str) -> None:
        if not isinstance(principal, str) or not principal.strip():
            raise ValueError("Principal must be a non-empty string.")

    @staticmethod
    def _validate_permission(permission: str) -> None:
        if not isinstance(permission, str) or not permission.strip():
            raise ValueError("Permission must be a non-empty string.")

    def grant(self, principal: str, permission: str) -> None:
        """Grant one permission to a principal."""
        self._validate_principal(principal)
        self._validate_permission(permission)

        self._permissions.setdefault(principal, set()).add(permission)

    def grant_many(
        self,
        principal: str,
        permissions: Iterable[str],
    ) -> None:
        """Grant multiple permissions to a principal."""
        self._validate_principal(principal)

        for permission in permissions:
            self.grant(principal, permission)

    def revoke(self, principal: str, permission: str) -> bool:
        """Revoke a permission. Return True if it existed."""
        self._validate_principal(principal)
        self._validate_permission(permission)

        granted = self._permissions.get(principal)

        if granted is None or permission not in granted:
            return False

        granted.remove(permission)

        if not granted:
            del self._permissions[principal]

        return True

    def revoke_all(self, principal: str) -> bool:
        """Remove all permissions from a principal."""
        self._validate_principal(principal)
        return self._permissions.pop(principal, None) is not None

    def has_permission(self, principal: str, permission: str) -> bool:
        """Check whether a principal has a specific permission."""
        self._validate_principal(principal)
        self._validate_permission(permission)

        return permission in self._permissions.get(principal, set())

    def get_permissions(self, principal: str) -> frozenset[str]:
        """Return an immutable snapshot of a principal's permissions."""
        self._validate_principal(principal)
        return frozenset(self._permissions.get(principal, set()))

    def missing_permissions(
        self,
        principal: str,
        required_permissions: Iterable[str],
    ) -> frozenset[str]:
        """Return permissions the principal has not been granted."""
        self._validate_principal(principal)

        required = set(required_permissions)

        for permission in required:
            self._validate_permission(permission)

        granted = self._permissions.get(principal, set())
        return frozenset(required - granted)

    def check_permissions(
        self,
        principal: str,
        required_permissions: Iterable[str],
    ) -> None:
        """Raise ToolPermissionError if any required permission is missing."""
        missing = self.missing_permissions(principal, required_permissions)

        if missing:
            missing_list = ", ".join(sorted(missing))
            raise ToolPermissionError(
                f"Principal '{principal}' lacks required permissions: "
                f"{missing_list}"
            )
