from argparse import _StoreTrueAction
from datetime import datetime, timezone
from backend.app.schemas.chat import ChatRequest
from backend.app.schemas.task import TaskCreate

def test_chat_request():
    request = ChatRequest(
        message = "Plan my day"
    )

    assert request.message == "Plan my day"
    assert request.thread_id is None

def test_task_creation():
    task = TaskCreate(
        title = "Complete backend project",
        description = "Finish the API implementatin",
        due_at=datetime(
            2026,12,18,
            tzinfo=timezone.utc
        ),
        priority="high"
    )
    assert task.title == "Complete backend project"
    assert task.priority == "high"

def test_empty_message_rejected():
    try:
        ChatRequest(message=" ")
        assert False, "Empty message should be rejected"

    except ValueError:
        assert True            