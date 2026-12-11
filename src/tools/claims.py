import json
from langchain_core.tools import tool

from src.database.database import SessionLocal
from src.database.models import Claim


@tool
def get_claim_details(claim_id: str) -> str:
    """
    Get claim details using a claim ID.
    """

    with SessionLocal() as db:

        claim = db.get(Claim, claim_id)

        if not claim:
            return f"No claim found with claim ID: {claim_id}"

        result = {
            "claim_id": claim.claim_id,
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
            "evidence_missing": claim.evidence_missing
        }

        return json.dumps(result, indent=2)