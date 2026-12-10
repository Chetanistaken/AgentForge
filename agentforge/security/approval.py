
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum
from uuid import uuid4


class ApprovalStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


@dataclass
class ApprovalRequest:
    """Represents a request for human approval before tool execution."""

    tool_name: str
    principal: str
    reason: str
    request_id: str = field(default_factory=lambda: str(uuid4()))
    status: ApprovalStatus = ApprovalStatus.PENDING
    created_at: datetime = field(
        default_factory=lambda: datetime.now(UTC)
    )
    decided_at: datetime | None = None
    decided_by: str | None = None


class ApprovalManager:
    """Creates and manages explicit human approval decisions."""

    def __init__(self) -> None:
        self._requests: dict[str, ApprovalRequest] = {}

    @staticmethod
    def _validate_text(value: str, field_name: str) -> None:
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field_name} must be a non-empty string.")

    def create_request(
        self,
        tool_name: str,
        principal: str,
        reason: str,
    ) -> ApprovalRequest:
        """Create a pending approval request.

        Creating a request never grants approval.
        """
        self._validate_text(tool_name, "Tool name")
        self._validate_text(principal, "Principal")
        self._validate_text(reason, "Reason")

        request = ApprovalRequest(
            tool_name=tool_name,
            principal=principal,
            reason=reason,
        )
        self._requests[request.request_id] = request
        return request

    def get_request(self, request_id: str) -> ApprovalRequest:
        """Retrieve an approval request by ID."""
        self._validate_text(request_id, "Request ID")

        try:
            return self._requests[request_id]
        except KeyError as exc:
            raise ValueError(
                f"Unknown approval request: {request_id}"
            ) from exc

    def list_pending(self) -> list[ApprovalRequest]:
        """Return all requests awaiting a decision."""
        return [
            request
            for request in self._requests.values()
            if request.status is ApprovalStatus.PENDING
        ]

    def approve(
        self,
        request_id: str,
        decided_by: str,
    ) -> ApprovalRequest:
        """Approve a pending request."""
        return self._decide(
            request_id,
            decided_by,
            ApprovalStatus.APPROVED,
        )

    def reject(
        self,
        request_id: str,
        decided_by: str,
    ) -> ApprovalRequest:
        """Reject a pending request."""
        return self._decide(
            request_id,
            decided_by,
            ApprovalStatus.REJECTED,
        )

    def _decide(
        self,
        request_id: str,
        decided_by: str,
        status: ApprovalStatus,
    ) -> ApprovalRequest:
        self._validate_text(decided_by, "Decision maker")
        request = self.get_request(request_id)

        if request.status is not ApprovalStatus.PENDING:
            raise ValueError(
                f"Approval request '{request_id}' has already been decided."
            )

        request.status = status
        request.decided_by = decided_by
        request.decided_at = datetime.now(UTC)

        return request

    def is_approved(self, request_id: str) -> bool:
        """Return whether a request has been explicitly approved."""
        return (
            self.get_request(request_id).status
            is ApprovalStatus.APPROVED
        )
