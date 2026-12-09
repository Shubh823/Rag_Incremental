
from src.memory.conversation import (
    add_message,
    get_history,
    clear_history
)


def test_save_and_get_messages():
    session_id = "test_memory_1"

    clear_history(session_id)

    add_message(session_id, "user", "My name is Shubham.")
    add_message(session_id, "assistant", "Hello Shubham!")

    history = get_history(session_id)

    assert len(history) == 2
    assert history[0]["content"] == "My name is Shubham."
    assert history[1]["content"] == "Hello Shubham!"

    clear_history(session_id)


def test_session_isolation():
    session_a = "test_session_a"
    session_b = "test_session_b"

    clear_history(session_a)
    clear_history(session_b)

    add_message(session_a, "user", "My claim ID is CLM-1001.")
    add_message(session_b, "user", "My claim ID is CLM-1002.")

    history_a = get_history(session_a)
    history_b = get_history(session_b)

    assert "CLM-1001" in history_a[0]["content"]
    assert "CLM-1002" in history_b[0]["content"]

    assert "CLM-1002" not in history_a[0]["content"]
    assert "CLM-1001" not in history_b[0]["content"]

    clear_history(session_a)
    clear_history(session_b)


def test_clear_history():
    session_id = "test_memory_clear"

    clear_history(session_id)

    add_message(session_id, "user", "Test message")

    clear_history(session_id)

    history = get_history(session_id)

    assert history == []
