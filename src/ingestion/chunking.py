
from langchain_text_splitters import RecursiveCharacterTextSplitter
from dotenv import load_dotenv

from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_experimental.text_splitter import SemanticChunker

from src.ingestion.loaders import load_documents
from src.ingestion.metadata import attach_metadata

def chunk_documents(documents, chunk_size=500, chunk_overlap=50):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )

    chunks = splitter.split_documents(documents)

    return chunks




load_dotenv()


def semantic_chunker():

    # Load the same document
    documents = load_documents("data/raw/policies/policy.pdf")
    documents = attach_metadata(documents)

    # Initialize Gemini embeddings
    embeddings = GoogleGenerativeAIEmbeddings(
        model="gemini-embedding-001"
    )

    # Recursive chunking
    recursive_chunks = chunk_documents(
        documents,
        chunk_size=500,
        chunk_overlap=100
    )

    # Semantic chunking
    semantic_splitter = SemanticChunker(
        embeddings=embeddings
    )

    semantic_chunks = semantic_splitter.split_documents(documents)

    print("\n===== CHUNKING COMPARISON =====")

    print("Recursive chunks:", len(recursive_chunks))
    print("Semantic chunks:", len(semantic_chunks))

    print("\n===== SEMANTIC CHUNK DETAILS =====")

    for i, chunk in enumerate(semantic_chunks):

        print(f"\nChunk {i + 1}")
        print("Length:", len(chunk.page_content))
        print("Start:", repr(chunk.page_content[:100]))
        print("End:", repr(chunk.page_content[-100:]))
        print("Metadata:", chunk.metadata)


    return semantic_chunks
