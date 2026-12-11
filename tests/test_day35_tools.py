import json
from src.tools.claims import get_claim_details
from src.tools.policy import lookup_policy_coverage
from src.tools.estimates import calculate_repair_estimate


def test_existing_claim():
    claim = json.loads(get_claim_details.invoke({"claim_id": "CLM-1004"}))
    assert claim["claim_id"] == "CLM-1004"
    assert claim["policy_number"] == "POLICY-5004"


def test_unknown_claim():
    result = get_claim_details.invoke({"claim_id": "CLM-9999"})
    assert "No claim found" in result


def test_policy_coverage():
    result = json.loads(lookup_policy_coverage.invoke({
        "policy_number": "POLICY-5004", "incident_date": "2026-10-18", "damage_type": "front_bumper"
    }))
    assert result["coverage_result"] == "needs_review"


def test_expired_policy():
    result = json.loads(lookup_policy_coverage.invoke({
        "policy_number": "POLICY-5005", "incident_date": "2026-02-12", "damage_type": "side_mirror"
    }))
    assert result["coverage_result"] == "not_covered"


def test_repair_estimate_repeatable():
    args = {"damage_type": "front_bumper", "vehicle_type": "hatchback", "severity": "moderate"}
    first = json.loads(calculate_repair_estimate.invoke(args))
    second = json.loads(calculate_repair_estimate.invoke(args))
    assert first["total_estimate"] == second["total_estimate"] == 29500


def test_invalid_damage_type():
    result = calculate_repair_estimate.invoke({
        "damage_type": "unknown_part", "vehicle_type": "hatchback", "severity": "moderate"
    })
    assert "No rate card information" in result
