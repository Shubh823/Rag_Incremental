from src.memory.chat_store import (
    create_chat,
    save_chat_message,
    get_chat_messages,
    get_chats
)


def test_save_and_get_messages():

    chat_id = create_chat("test_user_1", "Test Chat")

    save_chat_message(
        "test_user_1",
        chat_id,
        "user",
        "Hello"
    )

    messages = get_chat_messages("test_user_1", chat_id)

    assert messages == [
        {"role": "user", "content": "Hello"}
    ]


def test_session_isolation():

    chat_id = create_chat("test_user_1", "Private Chat")

    save_chat_message(
        "test_user_1",
        chat_id,
        "user",
        "Private message"
    )

    # Another user cannot access this chat
    messages = get_chat_messages("test_user_2", chat_id)

    assert messages == []


def test_get_chats():

    chat_id = create_chat("test_user_3", "Insurance Chat")

    chats = get_chats("test_user_3")

    assert chat_id in [
        chat["chat_id"]
        for chat in chats
    ]