
from pathlib import Path
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_google_genai import ChatGoogleGenerativeAI
from src.rag.prompts import RAG_PROMPT

PROJECT_FOLDER = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_FOLDER / ".env")


class RAGAnswer(BaseModel):
    answer: str = Field(description="Answer based only on the context.")
    abstained: bool = Field(description="Whether the context is insufficient.")


llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash",
    temperature=0
)

structured_llm = llm.with_structured_output(RAGAnswer)


def generate_answer(question, documents):

    if not documents:
        return "I don't have enough information to answer this question."

    context = "\n\n".join(
        doc.page_content for doc in documents
    )

    response = structured_llm.invoke(
        RAG_PROMPT.format(
            context=context,
            question=question
        )
    )

    if response.abstained:
        return "I don't have enough information to answer this question."

    return response.answer
