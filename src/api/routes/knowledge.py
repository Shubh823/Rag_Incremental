from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from src.rag.chain import ask_question
from src.memory.chat_store import get_chats


router = APIRouter(prefix="/knowledge", tags=["Knowledge"])


class QuestionRequest(BaseModel):
    question: str
    user_id: str
    chat_id: int


@router.post("/ask")
def ask(request: QuestionRequest):

    # Check chat belongs to user
    chats = get_chats(request.user_id)

    if request.chat_id not in [chat["chat_id"] for chat in chats]:
        raise HTTPException(404, "Chat not found")

    result = ask_question(
        request.question,
        request.user_id,
        request.chat_id
    )

    return result