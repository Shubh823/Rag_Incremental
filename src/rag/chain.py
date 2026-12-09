
from src.retrieval.retriever import retrieve_documents
from src.rag.answer_generator import generate_answer


def ask_question(question):
    documents = retrieve_documents(question)

    answer = generate_answer(question, documents)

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

    return {
        "answer": answer,
        "citations": citations
    }
