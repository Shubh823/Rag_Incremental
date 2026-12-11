from uuid import uuid4
from src.workflows.graph import graph


def test_node_execution_stream():
    config = {"configurable": {"thread_id": str(uuid4())}, "recursion_limit": 15}
    events = list(graph.stream({"claim_id": "CLM-1004", "role": "claims_officer"}, config=config))
    names = [name for event in events for name in event]
    assert names == [
        "load_claim", "check_policy", "retrieve_evidence", "calculate_estimate",
        "prepare_assessment", "set_assessment_status"
    ]
    assert events[-1]["set_assessment_status"]["status"] == "ready_for_human_review"
