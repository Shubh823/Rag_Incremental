
from langchain_core.tools import tool
from src.retrieval.retriever import retrieve_documents


@tool
def search_knowledge(question: str, role: str) -> str:
    """
    Search the motor insurance knowledge base.

    Use this tool for insurance coverage, policy conditions,
    exclusions, claim procedures and required documents.

    The role identifies the user's document access level:
    - claims_officer
    - claims_reviewer

    Always use the user's assigned role.
    """

    if role not in ["claims_officer", "claims_reviewer"]:
        return "Access denied: Invalid role."

    documents = retrieve_documents(question, role=role)

    if not documents:
        return "No relevant accessible information found."

    results = []

    for doc in documents:
        page = doc.metadata.get("page")

        if page is not None:
            page += 1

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