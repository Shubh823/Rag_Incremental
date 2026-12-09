
import json
from pathlib import Path
from datetime import date
from langchain_core.tools import tool


PROJECT_FOLDER = Path(__file__).resolve().parents[2]

POLICIES_FILE = PROJECT_FOLDER / "data" / "structured_data" / "policies.json"
COVERAGE_FILE = PROJECT_FOLDER / "data" / "structured_data" / "coverage_rules.json"


@tool
def lookup_policy_coverage(policy_number: str, incident_date: str, damage_type: str) -> str:
    """
    Look up a policy and check its preliminary coverage status
    using the policy number, incident date and damage type.
    This tool does not make final claim decisions.
    """

    with open(POLICIES_FILE, "r", encoding="utf-8") as file:
        policies = json.load(file)

    with open(COVERAGE_FILE, "r", encoding="utf-8") as file:
        coverage_data = json.load(file)

    policy = None

    for item in policies:
        if item["policy_number"] == policy_number:
            policy = item
            break

    if policy is None:
        return f"No policy found with policy number: {policy_number}"

    incident = date.fromisoformat(incident_date)
    effective = date.fromisoformat(policy["effective_date"])
    expiry = date.fromisoformat(policy["expiry_date"])

    rule_id = None

    # Check whether the incident occurred during the policy period.
    if incident < effective or incident > expiry:
        rule_id = "PERIOD-001"

    # Check whether the policy was cancelled before the incident.
    elif policy["cancelled_effective_date"]:
        cancellation_date = date.fromisoformat(
            policy["cancelled_effective_date"]
        )

        if cancellation_date <= incident:
            rule_id = "CANCEL-001"

    # Check third-party-only policies.
    if rule_id is None and policy["policy_type"] == "third_party_only":
        if damage_type != "third_party_damage":
            rule_id = "TP-OWN-001"

    # Check comprehensive policy damage types.
    elif rule_id is None and policy["policy_type"] == "comprehensive":

        if damage_type in [
            "accidental_body_damage",
            "front_bumper",
            "rear_bumper",
            "front_fender",
            "rear_door",
            "windscreen",
            "side_mirror"
        ]:
            rule_id = "OD-ACC-001"

        elif damage_type == "theft":
            rule_id = "THEFT-001"

        elif damage_type == "fire_damage":
            rule_id = "FIRE-001"

        elif damage_type in [
            "engine_failure",
            "mechanical_breakdown",
            "wear_and_tear"
        ]:
            rule_id = "WEAR-001"

    # Read the result and reason from coverage_rules.json.
    result = "needs_review"
    reason = "The available rules do not clearly match this case."

    if rule_id is not None:
        for rule in coverage_data["rules"]:
            if rule["rule_id"] == rule_id:
                result = rule["result"]
                reason = rule["reason"]
                break

    return json.dumps({
        "policy": policy,
        "incident_date": incident_date,
        "damage_type": damage_type,
        "rule_id": rule_id,
        "coverage_result": result,
        "reason": reason,
        "final_decision": "Requires authorized human review"
    }, indent=2)
