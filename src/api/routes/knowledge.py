
from fastapi import APIRouter
from pydantic import BaseModel
from src.rag.chain import ask_question

router = APIRouter(prefix="/knowledge", tags=["Knowledge"])


class QuestionRequest(BaseModel):
    question: str
    session_id: str


@router.post("/ask")
def ask(request: QuestionRequest):

    result = ask_question(
        request.question,
        request.session_id
    )

    return result
