from src.retrieval.dense import dense_search
from src.retrieval.BM25 import bm25_search
from src.retrieval.fusion import reciprocal_rank_fusion


def retrieve_documents(question, role=None):

    # Normal RAG: no filtering
    allowed_access = None

    # LangGraph: apply role-based filtering
    if role is not None:

        permissions = {
            "claims_officer": ["shared", "claims_officer"],
            "claims_reviewer": ["shared", "claims_officer", "claims_reviewer"]
        }

        allowed_access = permissions.get(role, [])

        if not allowed_access:
            return []

    dense_results = dense_search(
        question,
        top_k=5,
        allowed_access=allowed_access
    )

    bm25_results = bm25_search(
        question,
        top_k=5,
        allowed_access=allowed_access
    )

    results = reciprocal_rank_fusion(
        dense_results,
        bm25_results,
        k=60,
        top_k=8
    )

    return results