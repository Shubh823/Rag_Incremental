from uuid import uuid4
from src.workflows.graph import graph


def test_checkpoint_saved():
    thread_id = str(uuid4())
    config = {"configurable": {"thread_id": thread_id}, "recursion_limit": 15}
    result = graph.invoke({"claim_id": "CLM-1004", "role": "claims_officer"}, config=config)
    saved = graph.get_state(config)
    assert saved.values["status"] == result["status"]
    assert saved.values["claim_id"] == "CLM-1004"

# TODO: Add a separate-process restart test to prove SQLite persistence.
