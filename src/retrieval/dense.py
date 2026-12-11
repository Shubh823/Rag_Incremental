from src.ingestion.indexer import get_vector_store


def dense_search(question, top_k=8, allowed_access=None):

    vector_store = get_vector_store()

    if allowed_access is not None:

        if not allowed_access:
            return []

        return vector_store.similarity_search(
            question,
            k=top_k,
            filter={"access_level": {"$in": allowed_access}}
        )

    return vector_store.similarity_search(
        question,
        k=top_k
    )