from src.retrieval.dense import dense_search
from src.retrieval.lexical import bm25_search
from src.retrieval.fusion import reciprocal_rank_fusion


def retrieve_documents(question):

    dense_results = dense_search(question, top_k=8)

    bm25_results = bm25_search(question, top_k=8)

    results = reciprocal_rank_fusion(
        dense_results,
        bm25_results,
        k=60,
        top_k=8
    )

    return dense_results