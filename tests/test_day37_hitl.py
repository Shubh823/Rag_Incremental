"""Day 37 HITL tests. Run: python -m pytest tests/test_day37_hitl.py -v"""

from types import SimpleNamespace
from fastapi.testclient import TestClient
from src.api.main import app
from src.api.routes import claims as routes
from src.workflows.nodes import apply_review_decision, finalise_case

client = TestClient(app)


def test_approve_node():
    result = apply_review_decision({"reviewer_decision": {"decision": "approve"}})
    assert result["status"] == "approved_for_next_step"


def test_override_node():
    result = apply_review_decision({"reviewer_decision": {"decision": "override", "new_recommendation": "needs_information"}})
    assert result["status"] == "recommendation_overridden"


def test_more_information_node():
    result = apply_review_decision({"reviewer_decision": {"decision": "request_more_information"}})
    assert result["status"] == "needs_information"


def test_original_recommendation_preserved():
    state = {
        "preliminary_report": {"claim_id": "CLM-1005"},
        "review_request": {"recommendation": "needs_review"},
        "reviewer_decision": {
            "decision": "override", "new_recommendation": "needs_information",
            "reviewer_id": "reviewer_01", "reason": "Updated documents required"
        },
    }
    report = finalise_case(state)["preliminary_report"]
    assert report["original_recommendation"] == "needs_review"
    assert report["revised_recommendation"] == "needs_information"
    assert report["human_decision"]["reviewer_id"] == "reviewer_01"


def test_unauthorized_reviewer():
    response = client.post(
        "/reviews/REV-TEST/decision", headers={"user-id": "officer_01"},
        json={"decision": "approve", "reason": "Reviewed"},
    )
    assert response.status_code == 403


def test_override_requires_new_recommendation(monkeypatch):

    # Simulate an existing pending review
    monkeypatch.setattr(routes, "get_review", lambda review_id: {
        "review_id": review_id,
        "status": "pending_human_review",
        "thread_id": "test-thread"
    })

    response = client.post(
        "/reviews/REV-TEST/decision",
        headers={"user-id": "reviewer_01"},
        json={
            "decision": "override",
            "reason": "Reason longer than ten characters"
        }
    )

    assert response.status_code == 400


def test_duplicate_decision_rejected(monkeypatch):
    monkeypatch.setattr(routes, "get_review", lambda review_id: {
        "review_id": review_id, "status": "reviewed", "thread_id": "test-thread"
    })
    response = client.post(
        "/reviews/REV-TEST/decision", headers={"user-id": "reviewer_01"},
        json={"decision": "approve", "reason": "Reviewed"},
    )
    assert response.status_code == 400


def test_audit_endpoint(monkeypatch):
    record = {
        "claim_id": "CLM-1007", "decision": "override",
        "original_recommendation": "needs_review",
        "revised_recommendation": "needs_information",
    }
    monkeypatch.setattr(routes, "get_audit", lambda claim_id: [record])
    response = client.get("/cases/CLM-1007/audit", headers={"user-id": "reviewer_01"})
    assert response.status_code == 200
    assert response.json()[0]["revised_recommendation"] == "needs_information"
