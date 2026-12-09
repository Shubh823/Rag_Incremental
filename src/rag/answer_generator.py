
from pathlib import Path
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_google_genai import ChatGoogleGenerativeAI
from src.rag.prompts import RAG_PROMPT


PROJECT_FOLDER = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_FOLDER / ".env")


class RAGAnswer(BaseModel):
    answer: str = Field(
        description="Answer based on conversation history and available documents."
    )



llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash",
    temperature=0
)

structured_llm = llm.with_structured_output(RAGAnswer)


def generate_answer(question, documents, history=None):

    # Prepare document context
    context = "\n\n".join(
        doc.page_content for doc in documents
    ) if documents else ""

    # Prepare conversation history
    history_text = ""

    if history:
        history_text = "\n".join(
            f"{message['role']}: {message['content']}"
            for message in history
        )

    # Generate answer using history and retrieved documents
    response = structured_llm.invoke(
        RAG_PROMPT.format(
            history=history_text,
            context=context,
            question=question
        )
    )

    return response.answer
