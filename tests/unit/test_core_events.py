
from datetime import UTC

from agentforge.core.events import AgentEvent, EventType


def test_event_creation():
    event = AgentEvent(
        event_type=EventType.TASK_CREATED,
        task_id="task-001",
    )

    assert event.event_type == EventType.TASK_CREATED
    assert event.task_id == "task-001"
    assert event.payload == {}


def test_event_generates_unique_ids():
    event_one = AgentEvent(
        event_type=EventType.TASK_CREATED,
        task_id="task-001",
    )
    event_two = AgentEvent(
        event_type=EventType.TASK_CREATED,
        task_id="task-001",
    )

    assert event_one.event_id != event_two.event_id


def test_event_timestamp_is_utc():
    event = AgentEvent(
        event_type=EventType.TASK_STARTED,
        task_id="task-001",
    )

    assert event.timestamp.tzinfo == UTC


def test_event_custom_payload():
    payload = {
        "tool_name": "web_search",
        "status": "success",
    }

    event = AgentEvent(
        event_type=EventType.TOOL_EXECUTED,
        task_id="task-001",
        payload=payload,
    )

    assert event.payload == payload


def test_event_payload_is_independent():
    event_one = AgentEvent(
        event_type=EventType.TASK_CREATED,
        task_id="task-001",
    )
    event_two = AgentEvent(
        event_type=EventType.TASK_CREATED,
        task_id="task-002",
    )

    event_one.payload["source"] = "API"

    assert "source" not in event_two.payload
