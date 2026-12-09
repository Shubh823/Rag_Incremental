
from pathlib import Path
from dotenv import load_dotenv
from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma

PROJECT_FOLDER = Path(__file__).resolve().parents[2]
CHROMA_PATH = PROJECT_FOLDER / "storage" / "chroma_db"

COLLECTION_NAME = "knowledgehub_claims"

load_dotenv(PROJECT_FOLDER / ".env")

def index_documents(chunks):
    embeddings = GoogleGenerativeAIEmbeddings(
        model="gemini-embedding-001"
    )

    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=str(CHROMA_PATH)
    )

    documents = []
    ids = []
    chunk_counts = {}

    for chunk in chunks:
        document_id = chunk.metadata["document_id"]

        chunk_index = chunk_counts.get(document_id, 0)
        chunk_counts[document_id] = chunk_index + 1

        chunk_id = f"{document_id}-chunk-{chunk_index}"

        # ChromaDB does not accept None metadata values.
        metadata = {
            key: value
            for key, value in chunk.metadata.items()
            if value is not None
        }
        metadata["chunk_id"] = chunk_id

        documents.append(
            Document(
                page_content=chunk.page_content,
                metadata=metadata
            )
        )

        ids.append(chunk_id)

    vector_store.add_documents(
        documents=documents,
        ids=ids
    )

    return {
        "indexed_chunks": len(documents),
        "collection_name": COLLECTION_NAME
    }


def get_vector_store():
    embeddings = GoogleGenerativeAIEmbeddings(
        model="gemini-embedding-001"
    )

    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=str(CHROMA_PATH)
    )

    return vector_store