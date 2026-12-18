"""KnowledgeHub claim and human-review API routes (local demo identities)."""
import json
from datetime import date
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Header, HTTPException
from langgraph.types import Command
from pydantic import BaseModel, Field

from src.database.database import SessionLocal
from src.database.models import Claim
from src.memory.review_store import (
    get_audit, get_claim_review, get_pending_reviews, get_review,
    save_audit, save_decision, save_review,
)
from src.workflows.graph import graph

router = APIRouter()
POLICIES_FILE = Path(__file__).resolve().parents[3] / "data" / "structured_data" / "policies.json"
USERS = {"officer_01": "claims_officer", "reviewer_01": "claims_reviewer"}


class NewClaim(BaseModel):
    claim_id: str
    policy_number: str
    incident_date: str
    vehicle_type: str
    damage_type: str
    severity: str
    reported_description: str
    estimated_damage_amount: int = Field(default=0, ge=0)
    evidence_present: list[str] = Field(default_factory=list)
    evidence_missing: list[str] = Field(default_factory=list)
    user_id: str = "user_01"


class ReviewDecision(BaseModel):
    decision: str
    reason: str
    new_recommendation: str | None = None


def review_info(claim_id: str) -> dict:
    """Read the latest review and its checkpoint status in one place."""
    review = get_claim_review(claim_id)
    if not review:
        return {"review_status": "not_submitted", "review_id": None,
                "original_recommendation": None, "reviewer_decision": None, "reviewer_reason": None}

    status = "pending_human_review"
    if review["status"] != "pending_human_review":
        saved = graph.get_state({"configurable": {"thread_id": review["thread_id"]}})
        status = saved.values.get("status", "reviewed") if saved.values else "reviewed"

    return {
        "review_status": status,
        "review_id": review["review_id"],
        "original_recommendation": review["recommendation"],
        "reviewer_decision": review["decision"],
        "reviewer_reason": review["reason"],
    }


@router.get("/claims")
def list_claims(user_id: str = "user_01"):
    with SessionLocal() as db:
        query = db.query(Claim)
        if user_id != "reviewer_01":
            query = query.filter(Claim.user_id == user_id)
        return [
            {
                "claim_id": claim.claim_id,
                "user_id": claim.user_id,
                "policy_number": claim.policy_number,
                "damage_type": claim.damage_type,
                "vehicle_type": claim.vehicle_type,
                "claim_status": claim.claim_status,
                **review_info(claim.claim_id),
            }
            for claim in query.all()
        ]


@router.get("/claims/{claim_id}")
def get_claim(claim_id: str, user_id: str = "user_01"):
    with SessionLocal() as db:
        claim = db.get(Claim, claim_id)
        if not claim:
            raise HTTPException(404, "Claim not found")
        if user_id != "reviewer_01" and claim.user_id != user_id:
            raise HTTPException(403, "You cannot view this claim")
        return {
            "claim_id": claim.claim_id,
            "user_id": claim.user_id,
            "policy_number": claim.policy_number,
            "incident_date": claim.incident_date,
            "claim_status": claim.claim_status,
            "vehicle_type": claim.vehicle_type,
            "damage_type": claim.damage_type,
            "severity": claim.severity,
            "reported_description": claim.reported_description,
            "estimated_damage_amount": claim.estimated_damage_amount,
            "assigned_team": claim.assigned_team,
            "evidence_present": claim.evidence_present,
            "evidence_missing": claim.evidence_missing,
            "preliminary_report": claim.preliminary_assessment,
            **review_info(claim_id),
        }


@router.post("/claims")
def create_claim(data: NewClaim):
    with open(POLICIES_FILE, "r", encoding="utf-8") as file:
        policies = json.load(file)
    if data.policy_number not in {p["policy_number"] for p in policies}:
        raise HTTPException(400, "Invalid policy number")
    try:
        date.fromisoformat(data.incident_date)
    except ValueError:
        raise HTTPException(400, "Invalid incident date. Use YYYY-MM-DD")
    if data.vehicle_type not in {"hatchback", "sedan", "SUV"}:
        raise HTTPException(400, "Invalid vehicle type")
    if data.damage_type not in {
        "front_bumper", "rear_bumper", "windscreen", "rear_door", "side_mirror",
        "front_fender", "engine_failure", "theft", "fire_damage"
    }:
        raise HTTPException(400, "Invalid damage type")
    if data.severity not in {"minor", "moderate", "major"}:
        raise HTTPException(400, "Invalid severity")
    if not data.claim_id.strip() or not data.reported_description.strip():
        raise HTTPException(400, "Claim ID and description are required")
    if not data.user_id.strip():
        raise HTTPException(400, "User ID is required")

    with SessionLocal() as db:
        if db.get(Claim, data.claim_id):
            raise HTTPException(400, "Claim ID already exists")
        claim = Claim(**data.model_dump(), claim_status="registered", assigned_team="motor_assessment")
        db.add(claim)
        db.commit()
        return {"claim_id": claim.claim_id, "policy_number": claim.policy_number, "status": claim.claim_status}


# Retained for Day 36 API/tests; not a separate Streamlit screen.
@router.post("/claims/{claim_id}/preliminary-assessment")
def preliminary_assessment(claim_id: str, role: str | None = Header(default=None)):
    if role not in USERS.values():
        raise HTTPException(403, "Invalid role")
    result = graph.invoke(
        {"claim_id": claim_id, "role": role, "workflow_mode": "assessment"},
        config={"configurable": {"thread_id": str(uuid4())}, "recursion_limit": 15},
    )

    if result["status"] == "claim_not_found":
        raise HTTPException(404, "Claim not found")
    
    return {"claim_id": claim_id, "status": result["status"],
            "preliminary_report": result.get("preliminary_report")}


@router.post("/claims/{claim_id}/submit-for-review")
def submit_for_review(claim_id: str, user_id: str = Header()):
    if USERS.get(user_id) != "claims_officer":
        raise HTTPException(403, "Only claims officers can submit")
    existing = get_claim_review(claim_id)
    if existing and existing["status"] == "pending_human_review":
        return {"claim_id": claim_id, "review_id": existing["review_id"],
                "status": "pending_human_review"}

    thread_id = str(uuid4())
    config = {"configurable": {"thread_id": thread_id}, "recursion_limit": 15}
    result = graph.invoke(
        {"claim_id": claim_id, "role": "claims_officer", "workflow_mode": "human_review"},
        config=config,
    )
    
    if result["status"] == "claim_not_found":
        raise HTTPException(404, "Claim not found")
    if not result.get("__interrupt__"):
        raise HTTPException(500, "Workflow did not pause for review")
    review = result["review_request"]
    save_review(review["review_id"], claim_id, thread_id, review["recommendation"])
    return {"claim_id": claim_id, "review_id": review["review_id"], "status": "pending_human_review"}


# Static /reviews/pending must be registered before /reviews/{review_id}.
@router.get("/reviews/pending")
def pending_reviews(user_id: str = Header()):
    if USERS.get(user_id) != "claims_reviewer":
        raise HTTPException(403, "Only reviewers can access")
    return get_pending_reviews()


@router.get("/reviews/{review_id}")
def review_details(review_id: str, user_id: str = Header()):
    if USERS.get(user_id) != "claims_reviewer":
        raise HTTPException(403, "Only reviewers can view review details")
    review = get_review(review_id)
    if not review:
        raise HTTPException(404, "Review not found")
    saved = graph.get_state({"configurable": {"thread_id": review["thread_id"]}})
    if not saved.values:
        raise HTTPException(404, "Assessment checkpoint not found")
    return {
        "review_id": review_id,
        "claim_id": review["claim_id"],
        "status": review["status"],
        "original_recommendation": review["recommendation"],
        "reviewer_id": review["reviewer_id"],
        "decision": review["decision"],
        "reason": review["reason"],
        "preliminary_report": saved.values.get("preliminary_report"),
        "claim": saved.values.get("claim"),
        "policy_result": saved.values.get("policy_result"),
        "estimate": saved.values.get("estimate"),
        "missing_information": saved.values.get("missing_information"),
    }


@router.post("/reviews/{review_id}/decision")
def review_decision(review_id: str, data: ReviewDecision, user_id: str = Header()):
    if USERS.get(user_id) != "claims_reviewer":
        raise HTTPException(403, "Only reviewers can decide")
    if data.decision not in {"approve", "override", "request_more_information"}:
        raise HTTPException(400, "Invalid decision")
    if data.decision == "override":
        if len(data.reason.strip()) < 10:
            raise HTTPException(400, "Override requires a reason of at least 10 characters")
        if not data.new_recommendation or not data.new_recommendation.strip():
            raise HTTPException(400, "New recommendation is required for override")

    review = get_review(review_id)
    if not review:
        raise HTTPException(404, "Review not found")
    if review["status"] != "pending_human_review":
        raise HTTPException(400, "Review already processed")

    config = {"configurable": {"thread_id": review["thread_id"]}, "recursion_limit": 15}
    if "await_human_review" not in graph.get_state(config).next:
        raise HTTPException(409, "Workflow is not waiting for human review")
    decision = {"reviewer_id": user_id, "decision": data.decision,
                "reason": data.reason, "new_recommendation": data.new_recommendation}
    result = graph.invoke(Command(resume=decision), config=config)
    if graph.get_state(config).next:
        raise HTTPException(500, "Workflow did not complete")
    if not save_decision(review_id, user_id, data.decision, data.reason):
        raise HTTPException(409, "Review could not be updated")



    save_audit(
        review_id=review_id, claim_id=review["claim_id"], reviewer_id=user_id,
        decision=data.decision, old_status=review["status"], new_status=result["status"],
        reason=data.reason, original_recommendation=review["recommendation"],
        revised_recommendation=data.new_recommendation,
    )

    # Persist final claim status in the database
    with SessionLocal() as db:
        claim = db.get(Claim, review["claim_id"])

        if not claim:
            raise HTTPException(404, "Claim not found")

        claim.claim_status = result["status"]
        db.commit()


    return {"review_id": review_id, "claim_id": review["claim_id"],
            "status": result["status"], "decision": data.decision}


# Legacy status route retained for existing clients; UI uses GET /claims/{claim_id}.
@router.get("/cases/{claim_id}/status")
def claim_status(claim_id: str, user_id: str = Header()):
    if USERS.get(user_id) not in USERS.values():
        raise HTTPException(403, "Invalid user")
    review = get_claim_review(claim_id)
    if not review:
        raise HTTPException(404, "No review found")
    info = review_info(claim_id)
    return {"claim_id": claim_id, "review_id": info["review_id"],
            "status": info["review_status"], "decision": info["reviewer_decision"]}


@router.get("/cases/{claim_id}/audit")
def case_audit(claim_id: str, user_id: str = Header()):
    if USERS.get(user_id) != "claims_reviewer":
        raise HTTPException(403, "Only reviewers can view audit history")
    return get_audit(claim_id)
