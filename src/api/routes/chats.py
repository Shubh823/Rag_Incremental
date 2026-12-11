from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from src.memory.chat_store import (
    create_chat,
    get_chats,
    get_chat_messages
)


router = APIRouter()


class ChatRequest(BaseModel):
    user_id: str
    title: str


@router.post("/chats")
def new_chat(request: ChatRequest):

    chat_id = create_chat(
        request.user_id,
        request.title
    )

    return {
        "chat_id": chat_id,
        "title": request.title
    }


@router.get("/users/{user_id}/chats")
def list_chats(user_id: str):

    return get_chats(user_id)


@router.get("/chats/{chat_id}")
def chat_history(chat_id: int, user_id: str):

    chats = get_chats(user_id)

    if chat_id not in [chat["chat_id"] for chat in chats]:
        raise HTTPException(404, "Chat not found")

    return {
        "chat_id": chat_id,
        "messages": get_chat_messages(user_id, chat_id)
    }