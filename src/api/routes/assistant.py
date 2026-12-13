from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from src.agents.gemini_tool_agent import ask_agent
from src.memory.chat_store import get_chats


router = APIRouter()


class AgentRequest(BaseModel):
    question: str
    user_id: str
    chat_id: int
    role: str


@router.post("/assistant/query")
def assistant_query(request: AgentRequest):

    # Validate the role against the demo user identity
    user_roles = {
        "user_01": "claims_officer",
        "reviewer_01": "claims_reviewer"
    }

    expected_role = user_roles.get(request.user_id)

    if expected_role is None or request.role != expected_role:
        raise HTTPException(
            status_code=403,
            detail="Invalid role for this user"
        )

    # Check chat belongs to user
    chats = get_chats(request.user_id)

    if request.chat_id not in [
        chat["chat_id"] for chat in chats
    ]:
        raise HTTPException(
            status_code=404,
            detail="Chat not found"
        )

    # Pass the role to Gemini
    answer = ask_agent(
        request.question,
        request.user_id,
        request.chat_id,
        expected_role
    )

    return {
        "answer": answer,
        "chat_id": request.chat_id
    }