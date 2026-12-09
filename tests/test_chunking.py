
from langchain_core.documents import Document
from src.ingestion.chunking import chunk_documents


def test_chunk_documents():
    documents = [
        Document(
            page_content="This is a sample policy document. " * 50,
            metadata={
                "document_id": "POL-001",
                "source_type": "policy"
            }
        )
    ]

    chunks = chunk_documents(documents)

    assert len(chunks) > 1

    for chunk in chunks:
        assert len(chunk.page_content) <= 500
        assert chunk.metadata["document_id"] == "POL-001"
        assert chunk.metadata["source_type"] == "policy"
