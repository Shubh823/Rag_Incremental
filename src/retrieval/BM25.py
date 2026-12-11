from langchain_community.retrievers import BM25Retriever
from langchain_core.documents import Document

from src.ingestion.indexer import get_vector_store


def bm25_search(question, top_k=5, allowed_access=None):

    vector_store = get_vector_store()

    # Normal RAG: all documents
    if allowed_access is None:
        stored_data = vector_store.get(
            include=["documents", "metadatas"]
        )

    else:
        # Unknown role: no access
        if not allowed_access:
            return []

        # LangGraph: only permitted documents
        stored_data = vector_store.get(
            where={"access_level": {"$in": allowed_access}},
            include=["documents", "metadatas"]
        )

    documents = []

    for i, content in enumerate(stored_data["documents"]):

        metadata = stored_data["metadatas"][i].copy()

        metadata["chunk_id"] = stored_data["ids"][i]

        documents.append(
            Document(
                page_content=content,
                metadata=metadata
            )
        )

    if not documents:
        return []

    # Create LangChain BM25 retriever
    retriever = BM25Retriever.from_documents(documents)

    retriever.k = top_k

    # Retrieve matching documents
    results = retriever.invoke(question)

    return results



results = bm25_search("motor insurance coverage")