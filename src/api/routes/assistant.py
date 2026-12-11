from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from src.agents.gemini_tool_agent import ask_agent
from src.memory.chat_store import get_chats


router = APIRouter()


class AgentRequest(BaseModel):
    question: str
    user_id: str
    chat_id: int


@router.post("/assistant/query")
def assistant_query(request: AgentRequest):

    # Check chat belongs to user
    chats = get_chats(request.user_id)

    if request.chat_id not in [chat["chat_id"] for chat in chats]:
        raise HTTPException(404, "Chat not found")

    answer = ask_agent(
        request.question,
        request.user_id,
        request.chat_id
    )

    return {
        "answer": answer,
        "chat_id": request.chat_id
    }