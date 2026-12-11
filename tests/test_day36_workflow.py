from uuid import uuid4
from src.workflows.graph import graph


def run_claim(claim_id, role="claims_officer"):
    return graph.invoke(
        {"claim_id": claim_id, "role": role},
        config={"configurable": {"thread_id": str(uuid4())}, "recursion_limit": 15},
    )


def test_existing_claim_assessment():
    result = run_claim("CLM-1004")
    assert result["status"] == "ready_for_human_review"
    assert result["preliminary_report"]["claim_id"] == "CLM-1004"
    assert result["estimate"]["total_estimate"] == 29500


def test_unknown_claim_stops():
    result = run_claim("CLM-9999")
    assert result["status"] == "claim_not_found"
    assert result["claim"] is None
    assert result.get("preliminary_report") is None


def test_expired_policy_route():
    assert run_claim("CLM-1005")["status"] == "needs_review"


def test_missing_evidence_route():
    assert run_claim("CLM-1003")["status"] == "needs_information"


def test_unknown_role_gets_no_evidence():
    result = run_claim("CLM-1004", "unknown")
    assert result["retrieved_evidence"] == []
    # TODO: Deny the entire workflow for unauthorized roles, not just retrieval.
