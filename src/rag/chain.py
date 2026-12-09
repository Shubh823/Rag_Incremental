
from src.retrieval.retriever import retrieve_documents
from src.rag.answer_generator import generate_answer
from src.memory.conversation import add_message, get_history


def ask_question(question, session_id):

    # Load previous conversation for this session
    history = get_history(session_id)

    # Prepare retrieval query using the previous user question
    retrieval_question = question

    previous_user_questions = [
        message["content"]
        for message in history
        if message["role"] == "user"
    ]

    if previous_user_questions and len(question.split()) < 8:
        retrieval_question = previous_user_questions[-1] + " " + question

    # Retrieve relevant documents
    documents = retrieve_documents(retrieval_question)
    
    # Generate answer using history and document context
    answer = generate_answer(question, documents, history)
    
    # Prepare citations
    citations = []

    for doc in documents:
        page = doc.metadata.get("page")

        if page is not None:
            page = page + 1

        citations.append({
            "document_id": doc.metadata.get("document_id"),
            "source": doc.metadata.get("source"),
            "source_type": doc.metadata.get("source_type"),
            "page": page,
            "section": doc.metadata.get("section"),
            "chunk_id": doc.metadata.get("chunk_id")
        })

    # Save the latest conversation
    add_message(session_id, "user", question)
    add_message(session_id, "assistant", answer)

    return {
        "answer": answer,
        "citations": citations
    }
