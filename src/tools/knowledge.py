
from langchain_core.tools import tool
from src.retrieval.retriever import retrieve_documents


@tool
def search_knowledge(question: str) -> str:

    """
    Search the motor insurance knowledge base.

    Use this tool for:
    - Motor insurance policy questions
    - Coverage for fire, theft, accidents, and other damage
    - Policy conditions and exclusions
    - Required claim documents
    - Insurance rules and procedures
    - Questions about which type of policy covers a risk

    IMPORTANT:
    Always use this tool when answering questions
    about insurance coverage, policy conditions,
    exclusions, or documentation.

    Do not assume information is unavailable
    without searching the knowledge base first.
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


# TODO:
# In the API, obtain the role from trusted authentication/session context.
# Never trust a role supplied directly in an external user request.
def search_knowledge_for_graph(question, role):

    if role not in ["claims_officer", "claims_reviewer"]:
        return []

    return retrieve_documents(question, role=role)