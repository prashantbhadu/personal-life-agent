from backend.app.database.base import Base
import backend.app.models


def test_all_models_registered():

    expected_tables = {
        "users",
        "conversations",
        "messages",
        "tasks",
        "approvals",
        "oauth_connections",
        "email_sync_state",
        "processed_emails",
        "tool_executions",
    }

    actual_tables = set(Base.metadata.tables.keys())

    assert expected_tables.issubset(actual_tables)


def test_user_relationships():

    from sqlalchemy import inspect
    from backend.app.models import User

    relationships = inspect(User).relationships

    assert "tasks" in relationships
    assert "conversations" in relationships
    assert "approvals" in relationships
    assert "oauth_connections" in relationships
    assert "processed_emails" in relationships