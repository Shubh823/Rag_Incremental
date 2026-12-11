from src.retrieval.retriever import retrieve_documents
from src.rag.answer_generator import generate_answer

from src.memory.chat_store import (
    get_chat_messages,
    save_chat_message
)


def ask_question(question, user_id, chat_id):

    # Get conversation history
    history = get_chat_messages(user_id, chat_id)

    retrieval_question = question

    previous_questions = [
        message["content"]
        for message in history
        if message["role"] == "user"
    ]

    # Handle short follow-up questions
    if previous_questions and len(question.split()) < 8:
        retrieval_question = previous_questions[-1] + " " + question

    # Retrieve documents
    documents = retrieve_documents(retrieval_question)

    # Generate answer
    answer = generate_answer(question, documents, history)

    # Prepare citations
    citations = []

    for doc in documents:

        page = doc.metadata.get("page")

        if page is not None:
            page += 1

        citations.append({
            "document_id": doc.metadata.get("document_id"),
            "source": doc.metadata.get("source"),
            "source_type": doc.metadata.get("source_type"),
            "page": page,
            "section": doc.metadata.get("section"),
            "chunk_id": doc.metadata.get("chunk_id")
        })

    # Save conversation
    save_chat_message(user_id, chat_id, "user", question)
    save_chat_message(user_id, chat_id, "assistant", answer)

    return {
        "answer": answer,
        "citations": citations
    }