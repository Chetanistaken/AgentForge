
import pytest

from agentforge.core.exceptions import ToolPermissionError
from agentforge.security.permissions import PermissionManager
from agentforge.security.policy import ToolExecutionPolicy


class TestPermissionManager:
    def test_grant_and_check_permission(self) -> None:
        manager = PermissionManager()
        manager.grant("agent:coding", "filesystem")

        assert manager.has_permission("agent:coding", "filesystem")

        manager.check_permissions(
            "agent:coding",
            {"filesystem"},
        )

    def test_permissions_are_denied_by_default(self) -> None:
        manager = PermissionManager()

        assert not manager.has_permission(
            "agent:research",
            "filesystem",
        )

    def test_missing_permission_raises_error(self) -> None:
        manager = PermissionManager()

        with pytest.raises(ToolPermissionError):
            manager.check_permissions(
                "agent:research",
                {"filesystem"},
            )

    def test_grant_many(self) -> None:
        manager = PermissionManager()

        manager.grant_many(
            "agent:coding",
            {"filesystem", "network"},
        )

        assert manager.get_permissions("agent:coding") == {
            "filesystem",
            "network",
        }

    def test_revoke_permission(self) -> None:
        manager = PermissionManager()
        manager.grant("agent:coding", "filesystem")

        assert manager.revoke("agent:coding", "filesystem")
        assert not manager.has_permission(
            "agent:coding",
            "filesystem",
        )

    def test_revoke_nonexistent_permission(self) -> None:
        manager = PermissionManager()

        assert not manager.revoke(
            "agent:coding",
            "filesystem",
        )

    def test_revoke_all(self) -> None:
        manager = PermissionManager()
        manager.grant_many(
            "agent:coding",
            {"filesystem", "network"},
        )

        assert manager.revoke_all("agent:coding")
        assert manager.get_permissions("agent:coding") == frozenset()

    def test_invalid_principal(self) -> None:
        manager = PermissionManager()

        with pytest.raises(ValueError):
            manager.grant("", "filesystem")

    def test_invalid_permission(self) -> None:
        manager = PermissionManager()

        with pytest.raises(ValueError):
            manager.grant("agent:coding", "")


class TestToolExecutionPolicy:
    def test_allows_tool_when_no_restrictions_exist(self) -> None:
        policy = ToolExecutionPolicy()

        policy.ensure_tool_allowed("calculator")

    def test_allows_tool_on_allowlist(self) -> None:
        policy = ToolExecutionPolicy(
            allowed_tools=frozenset({"calculator"})
        )

        policy.ensure_tool_allowed("calculator")

    def test_blocks_tool_not_on_allowlist(self) -> None:
        policy = ToolExecutionPolicy(
            allowed_tools=frozenset({"calculator"})
        )

        with pytest.raises(ToolPermissionError):
            policy.ensure_tool_allowed("http")

    def test_explicit_deny_takes_precedence(self) -> None:
        policy = ToolExecutionPolicy(
            allowed_tools=frozenset({"http"}),
            denied_tools=frozenset({"http"}),
        )

        with pytest.raises(ToolPermissionError):
            policy.ensure_tool_allowed("http")

    def test_tool_requires_approval(self) -> None:
        policy = ToolExecutionPolicy(
            approval_required_tools=frozenset({"http"})
        )

        assert policy.requires_approval("http")

    def test_permission_requires_approval(self) -> None:
        policy = ToolExecutionPolicy(
            approval_required_permissions=frozenset({"network"})
        )

        assert policy.requires_approval(
            "http",
            {"network"},
        )

    def test_approval_not_required(self) -> None:
        policy = ToolExecutionPolicy()

        assert not policy.requires_approval(
            "calculator",
            {"calculation"},
        )

from agentforge.security.approval import (
    ApprovalManager,
    ApprovalStatus,
)
from agentforge.security.audit import (
    AuditEvent,
    InMemoryAuditLogger,
)


class TestApprovalManager:
    def test_create_request_starts_pending(self) -> None:
        manager = ApprovalManager()

        request = manager.create_request(
            tool_name="filesystem",
            principal="agent:coding",
            reason="Write a project file.",
        )

        assert request.status is ApprovalStatus.PENDING
        assert request.decided_at is None
        assert request.decided_by is None

    def test_pending_requests_can_be_listed(self) -> None:
        manager = ApprovalManager()

        first = manager.create_request(
            "filesystem",
            "agent:coding",
            "Write a file.",
        )
        second = manager.create_request(
            "http",
            "agent:research",
            "Make a network request.",
        )

        assert {item.request_id for item in manager.list_pending()} == {
            first.request_id,
            second.request_id,
        }

    def test_approve_request(self) -> None:
        manager = ApprovalManager()
        request = manager.create_request(
            "filesystem",
            "agent:coding",
            "Write a file.",
        )

        approved = manager.approve(
            request.request_id,
            "human:admin",
        )

        assert approved.status is ApprovalStatus.APPROVED
        assert approved.decided_by == "human:admin"
        assert approved.decided_at is not None
        assert manager.is_approved(request.request_id)

    def test_reject_request(self) -> None:
        manager = ApprovalManager()
        request = manager.create_request(
            "http",
            "agent:research",
            "Make a network request.",
        )

        rejected = manager.reject(
            request.request_id,
            "human:admin",
        )

        assert rejected.status is ApprovalStatus.REJECTED
        assert not manager.is_approved(request.request_id)

    def test_decided_request_cannot_be_decided_again(self) -> None:
        manager = ApprovalManager()
        request = manager.create_request(
            "filesystem",
            "agent:coding",
            "Write a file.",
        )
        manager.approve(request.request_id, "human:admin")

        with pytest.raises(ValueError):
            manager.reject(request.request_id, "human:admin")

    def test_unknown_request_raises_error(self) -> None:
        manager = ApprovalManager()

        with pytest.raises(ValueError):
            manager.get_request("unknown-request")

    def test_empty_decision_maker_is_rejected(self) -> None:
        manager = ApprovalManager()
        request = manager.create_request(
            "filesystem",
            "agent:coding",
            "Write a file.",
        )

        with pytest.raises(ValueError):
            manager.approve(request.request_id, "")


class TestInMemoryAuditLogger:
    def test_log_and_retrieve_event(self) -> None:
        logger = InMemoryAuditLogger()
        event = AuditEvent(
            event_type="tool_execution",
            principal="agent:coding",
            tool_name="calculator",
            outcome="success",
        )

        logger.log(event)

        assert len(logger) == 1
        assert logger.get_events() == (event,)

    def test_events_have_unique_ids(self) -> None:
        first = AuditEvent(
            event_type="permission_check",
            principal="agent:coding",
            tool_name="filesystem",
            outcome="allowed",
        )
        second = AuditEvent(
            event_type="permission_check",
            principal="agent:coding",
            tool_name="filesystem",
            outcome="allowed",
        )

        assert first.event_id != second.event_id

    def test_filter_events_by_principal(self) -> None:
        logger = InMemoryAuditLogger()

        logger.log(
            AuditEvent(
                event_type="tool_execution",
                principal="agent:coding",
                tool_name="calculator",
                outcome="success",
            )
        )
        logger.log(
            AuditEvent(
                event_type="tool_execution",
                principal="agent:research",
                tool_name="http",
                outcome="success",
            )
        )

        results = logger.find_events(principal="agent:coding")

        assert len(results) == 1
        assert results[0].tool_name == "calculator"

    def test_filter_events_by_tool_and_outcome(self) -> None:
        logger = InMemoryAuditLogger()

        logger.log(
            AuditEvent(
                event_type="tool_execution",
                principal="agent:coding",
                tool_name="filesystem",
                outcome="success",
            )
        )
        logger.log(
            AuditEvent(
                event_type="tool_execution",
                principal="agent:coding",
                tool_name="filesystem",
                outcome="failure",
            )
        )

        results = logger.find_events(
            tool_name="filesystem",
            outcome="failure",
        )

        assert len(results) == 1
        assert results[0].outcome == "failure"

    def test_clear_events(self) -> None:
        logger = InMemoryAuditLogger()
        logger.log(
            AuditEvent(
                event_type="tool_execution",
                principal="agent:coding",
                tool_name="calculator",
                outcome="success",
            )
        )

        logger.clear()

        assert len(logger) == 0
        assert logger.get_events() == ()

    def test_invalid_event_is_rejected(self) -> None:
        logger = InMemoryAuditLogger()

        with pytest.raises(TypeError):
            logger.log("not an audit event")  # type: ignore[arg-type]
