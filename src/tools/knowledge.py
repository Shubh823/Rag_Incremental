
from langchain_core.tools import tool
from src.retrieval.retriever import retrieve_documents


@tool
def search_knowledge(question: str) -> str:
    """
    Search the KnowledgeHub document collection for information
    about motor insurance policies, procedures and claim-related topics.
    Returns relevant document content with source information.
    """

    documents = retrieve_documents(question)

    if not documents:
        return "No relevant information found in the knowledge base."

    results = []

    for doc in documents:

        page = doc.metadata.get("page")

        if page is not None:
            page = page + 1

        results.append(
            f"""
            Content:
            {doc.page_content}

            Source: {doc.metadata.get("source")}
            Document ID: {doc.metadata.get("document_id")}
            Page: {page}
            Section: {doc.metadata.get("section")}
            """
        )

    return "\n\n".join(results)
