"""Test LangGraph node execution order."""

from uuid import uuid4

from src.workflows.graph import graph


def test_node_execution_stream():

    config = {
        "configurable": {
            "thread_id": str(uuid4())
        },
        "recursion_limit": 15
    }

    events = list(
        graph.stream(
            {
                "claim_id": "CLM-1004",
                "role": "claims_officer",
                "workflow_mode": "assessment"
            },
            config=config
        )
    )

    names = [
        name
        for event in events
        for name in event
    ]

    # Existing assessment nodes
    assert names[:6] == [
        "load_claim",
        "check_policy",
        "retrieve_evidence",
        "calculate_estimate",
        "prepare_assessment",
        "specialist_supervisor"
    ]

    # Both specialists must execute
    assert set(names[6:8]) == {
        "policy_specialist",
        "evidence_specialist"
    }

    # Coordinator must run after both specialists
    assert names[8:] == [
        "assessment_coordinator",
        "set_assessment_status"
    ]