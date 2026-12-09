
from src.ingestion.indexer import get_vector_store


def test_chroma_retrieval():
    vector_store = get_vector_store()

    stored_data = vector_store.get()

    assert len(stored_data["ids"]) > 0

    results = vector_store.similarity_search(
        "What does the comprehensive motor policy cover?",
        k=3
    )

    assert len(results) > 0

    for document in results:
        assert document.page_content
        assert document.metadata.get("document_id")
        assert document.metadata.get("source_type")
