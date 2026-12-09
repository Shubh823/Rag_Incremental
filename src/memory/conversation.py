
from src.memory.session_store import (
    save_message,
    get_session,
    delete_session
)


def add_message(session_id, role, content):
    save_message(session_id, role, content)


def get_history(session_id):
    return get_session(session_id)


def clear_history(session_id):
    delete_session(session_id)
