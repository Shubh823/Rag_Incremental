def reciprocal_rank_fusion(dense_results, bm25_results, k=60, top_k=8):

    scores = {}
    documents = {}

    # Process dense retrieval results.
    for rank, doc in enumerate(dense_results, start=1):
        chunk_id = doc.metadata["chunk_id"]

        scores[chunk_id] = scores.get(chunk_id, 0) + 1 / (k + rank)
        documents[chunk_id] = doc

    # Process BM25 retrieval results.
    for rank, doc in enumerate(bm25_results, start=1):
        chunk_id = doc.metadata["chunk_id"]

        scores[chunk_id] = scores.get(chunk_id, 0) + 1 / (k + rank)
        documents[chunk_id] = doc

    # Sort chunks by their combined RRF scores.
    ranked_chunks = sorted(
        scores,
        key=scores.get,
        reverse=True
    )

    # Return the top results.
    results = []

    for chunk_id in ranked_chunks[:top_k]:
        results.append(documents[chunk_id])

    return results