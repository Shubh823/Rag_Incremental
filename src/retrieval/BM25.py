import re
from langchain_core.documents import Document
from rank_bm25 import BM25Okapi

from src.ingestion.indexer import get_vector_store


def tokenize(text):
    return re.findall(r"\w+", text.lower())


def bm25_search(question, top_k=5):

    vector_store = get_vector_store()

    # Get all existing chunks from ChromaDB.
    stored_data = vector_store.get(
        include=["documents", "metadatas"]
    )

    documents = []

    for i, content in enumerate(stored_data["documents"]):
        metadata = stored_data["metadatas"][i]

        # Preserve the original Chroma chunk ID.
        metadata["chunk_id"] = stored_data["ids"][i]

        documents.append(
            Document(
                page_content=content,
                metadata=metadata
            )
        )

    # Prepare documents for BM25.
    tokenized_documents = [
        tokenize(doc.page_content)
        for doc in documents
    ]

    bm25 = BM25Okapi(tokenized_documents)

    # Search using the question.
    tokenized_question = tokenize(question)
    scores = bm25.get_scores(tokenized_question)

    # Get the indexes of the top results.
    ranked_indexes = sorted(
        range(len(scores)),
        key=lambda i: scores[i],
        reverse=True
    )[:top_k]

    results = []

    for index in ranked_indexes:
        results.append(documents[index])

    return results