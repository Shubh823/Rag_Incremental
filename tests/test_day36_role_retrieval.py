from src.retrieval.retriever import retrieve_documents


def test_normal_rag_can_search_all():
    assert retrieve_documents("motor insurance coverage")


def test_officer_access():
    docs = retrieve_documents("motor insurance coverage", role="claims_officer")
    assert docs
    assert all(d.metadata.get("access_level") in {"shared", "claims_officer"} for d in docs)


def test_reviewer_access():
    docs = retrieve_documents("motor insurance coverage", role="claims_reviewer")
    assert docs
    assert all(d.metadata.get("access_level") in {"shared", "claims_officer", "claims_reviewer"} for d in docs)


def test_unknown_role_no_access():
    assert retrieve_documents("motor insurance coverage", role="unknown") == []
