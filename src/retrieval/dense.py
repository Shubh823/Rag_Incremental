from src.ingestion.indexer import get_vector_store


def dense_search(question, top_k=8):

    vector_store = get_vector_store()

    results = vector_store.similarity_search(
        question,
        k=top_k
    )

    return results