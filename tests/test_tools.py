
import json

from src.tools.claims import get_claim_details
from src.tools.policy import lookup_policy_coverage
from src.tools.estimates import calculate_repair_estimate


def test_get_claim_details():
    result = get_claim_details.invoke({
        "claim_id": "CLM-1001"
    })

    claim = json.loads(result)

    assert claim["claim_id"] == "CLM-1001"
    assert claim["policy_number"] == "POLICY-5001"


def test_lookup_policy_coverage():
    result = lookup_policy_coverage.invoke({
        "policy_number": "POLICY-5001",
        "incident_date": "2026-02-10",
        "damage_type": "windscreen"
    })

    coverage = json.loads(result)

    assert coverage["rule_id"] == "OD-ACC-001"
    assert coverage["coverage_result"] == "needs_review"
    assert coverage["final_decision"] == "Requires authorized human review"


def test_calculate_repair_estimate():
    result = calculate_repair_estimate.invoke({
        "damage_type": "windscreen",
        "vehicle_type": "sedan",
        "severity": "minor"
    })

    estimate = json.loads(result)

    assert estimate["parts_cost"] == 9400
    assert estimate["labour_cost"] == 2000
    assert estimate["subtotal"] == 8550
    assert estimate["tax_amount"] == 1539
    assert estimate["total_estimate"] == 10089
