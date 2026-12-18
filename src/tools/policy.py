import json
from pathlib import Path
from datetime import date

from langchain_core.tools import tool

PROJECT_FOLDER = Path(__file__).resolve().parents[2]

POLICIES_FILE = PROJECT_FOLDER / "data" / "structured_data" / "policies.json"

COVERAGE_FILE = PROJECT_FOLDER / "data" / "structured_data" / "coverage_rules.json"


@tool
def lookup_policy_coverage(
    policy_number: str, incident_date: str, damage_type: str
) -> str:
    """
    Look up a specific motor insurance policy and perform
    a preliminary coverage check.

    Use this tool when the user provides a policy number
    and asks whether particular vehicle damage is covered.

    Checks:
    - Policy effective and expiry dates
    - Policy cancellation
    - Policy type
    - Damage type
    - Applicable coverage rules

    Returns structured policy information, coverage result,
    applicable rule IDs, and supporting document references.

    This tool does not approve, reject, or settle claims.
    Final decisions require authorized human review.
    """

    # Load policy and coverage data
    with open(POLICIES_FILE, "r", encoding="utf-8") as file:
        policies = json.load(file)

    with open(COVERAGE_FILE, "r", encoding="utf-8") as file:
        coverage_data = json.load(file)

    # Find requested policy
    policy = next(
        (item for item in policies if item["policy_number"] == policy_number), None
    )

    if policy is None:
        return f"No policy found with policy number: {policy_number}"

    # Convert dates
    incident = date.fromisoformat(incident_date)
    effective = date.fromisoformat(policy["effective_date"])
    expiry = date.fromisoformat(policy["expiry_date"])

    cancellation = policy.get("cancelled_effective_date")

    # Check policy validity
    policy_active = effective <= incident <= expiry

    if cancellation:
        cancellation_date = date.fromisoformat(cancellation)

        if incident >= cancellation_date:
            policy_active = False

    # Select coverage rule
    rule_id = None

    body_damage = [
        "accidental_body_damage",
        "front_bumper",
        "rear_bumper",
        "front_fender",
        "rear_door",
        "windscreen",
        "side_mirror",
    ]

    mechanical_damage = ["engine_failure", "mechanical_breakdown", "wear_and_tear"]

    if incident < effective or incident > expiry:

        rule_id = "PERIOD-001"

    elif cancellation and incident >= date.fromisoformat(cancellation):

        rule_id = "CANCEL-001"

    elif policy["policy_type"] == "third_party_only":

        if damage_type != "third_party_damage":
            rule_id = "TP-OWN-001"

    elif policy["policy_type"] == "comprehensive":

        if damage_type in body_damage:
            rule_id = "OD-ACC-001"

        elif damage_type == "theft":
            rule_id = "THEFT-001"

        elif damage_type == "fire_damage":
            rule_id = "FIRE-001"

        elif damage_type in mechanical_damage:
            rule_id = "WEAR-001"

    # Default result
    result = "needs_review"
    reason = "The available rules do not clearly match this case."

    # Find matching coverage rule
    if rule_id is not None:

        for rule in coverage_data["rules"]:

            if rule["rule_id"] == rule_id:

                result = rule["result"]
                reason = rule["reason"]
                break

    # Supporting document IDs
    document_ids = []

    if policy.get("document_id"):
        document_ids.append(policy["document_id"])

    # Return structured response
    return json.dumps(
        {
            # Existing fields
            "policy": policy,
            "incident_date": incident_date,
            "damage_type": damage_type,
            "rule_id": rule_id,
            "coverage_result": result,
            "reason": reason,
            "final_decision": "Requires authorized human review",
            # New fields
            "policy_number": policy_number,
            "policy_active_on_date": policy_active,
            "rule_ids": [rule_id] if rule_id else [],
            "source_document_ids": document_ids,
            "exclusions_checked": [
                "policy period",
                "cancellation",
                "policy type",
                "damage type",
            ],
            "human_review_required": True,
        },
        indent=2,
    )
