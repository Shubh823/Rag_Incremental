from src.ingestion.loaders import load_documents
from src.ingestion.normalizer import normalise_documents
from src.ingestion.metadata import validate_metadata

documents = load_documents()

documents = normalise_documents(documents)

valid_documents= validate_metadata(documents)

from src.ingestion.chunking import chunk_documents

chunks = chunk_documents(valid_documents, chunk_size=500, chunk_overlap=50)

from src.ingestion.indexer import get_vector_store

# Reopen the existing ChromaDB collection
vector_store = get_vector_store()

# Check stored chunks
stored_data = vector_store.get()

print("\nChromaDB Verification")
print("Stored chunks:", len(stored_data["ids"]))

# Test semantic search
results = vector_store.similarity_search(
    "What does the comprehensive motor policy cover?",
    k=3
)

print("\nSemantic Search Results:")

for doc in results:
    print("\nDocument ID:", doc.metadata["document_id"])
    print("Source Type:", doc.metadata["source_type"])
    print("Content:", doc.page_content[:300])

stored_data = vector_store.get()
print("Stored chunks:", len(stored_data["ids"]))