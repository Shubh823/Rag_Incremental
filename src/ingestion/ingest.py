
from src.ingestion.loaders import load_documents
from src.ingestion.normalizer import normalize_documents
from src.ingestion.metadata import attach_metadata
from src.ingestion.chunking import chunk_documents
from src.ingestion.indexer import index_documents


def run_ingestion():

    print("\nStarting KnowledgeHub ingestion...\n")

    # Step 1: Load PDF documents
    documents = load_documents()
    print("Documents loaded:", len(documents))

    # Step 2: Normalize documents
    documents = normalize_documents(documents)
    print("Documents normalized:", len(documents))

    # Step 3: Attach metadata
    documents = attach_metadata(documents)
    print("Metadata attached")

    # Step 4: Split documents into chunks
    chunks = chunk_documents(documents)
    print("Chunks created:", len(chunks))

    # Step 5: Generate embeddings and store in ChromaDB
    index_documents(chunks)

    print("\nKnowledgeHub ingestion completed!")


if __name__ == "__main__":
    run_ingestion()
