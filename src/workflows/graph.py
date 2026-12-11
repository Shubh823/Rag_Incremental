import sqlite3
from pathlib import Path

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite import SqliteSaver

from src.workflows.state import ClaimAssessmentState

from src.workflows.nodes import (
    load_claim,
    check_policy,
    retrieve_evidence,
    calculate_estimate,
    prepare_assessment,
    set_assessment_status,
    create_review_request,
    await_human_review,
    apply_review_decision,
    finalise_case
)


# Create LangGraph
builder = StateGraph(ClaimAssessmentState)


# Add existing Day 36 nodes
builder.add_node("load_claim", load_claim)
builder.add_node("check_policy", check_policy)
builder.add_node("retrieve_evidence", retrieve_evidence)
builder.add_node("calculate_estimate", calculate_estimate)
builder.add_node("prepare_assessment", prepare_assessment)
builder.add_node("set_assessment_status", set_assessment_status)


# Add Day 37 human review nodes
builder.add_node("create_review_request", create_review_request)
builder.add_node("await_human_review", await_human_review)
builder.add_node("apply_review_decision", apply_review_decision)
builder.add_node("finalise_case", finalise_case)


# Start workflow
builder.add_edge(START, "load_claim")


# Stop if claim does not exist
builder.add_conditional_edges(
    "load_claim",
    lambda state: "stop" if state["claim"] is None else "continue",
    {
        "stop": END,
        "continue": "check_policy"
    }
)


# Existing assessment workflow
builder.add_edge("check_policy", "retrieve_evidence")
builder.add_edge("retrieve_evidence", "calculate_estimate")
builder.add_edge("calculate_estimate", "prepare_assessment")
builder.add_edge("prepare_assessment", "set_assessment_status")


# Decide whether human review is required
builder.add_conditional_edges(
    "set_assessment_status",
    lambda state: (
        "review"
        if state.get("workflow_mode") == "human_review"
        else "finish"
    ),
    {
        "review": "create_review_request",
        "finish": END
    }
)


# Human-in-the-loop workflow
builder.add_edge("create_review_request", "await_human_review")
builder.add_edge("await_human_review", "apply_review_decision")
builder.add_edge("apply_review_decision", "finalise_case")
builder.add_edge("finalise_case", END)


# SQLite checkpoint storage
PROJECT_FOLDER = Path(__file__).resolve().parents[2]

DB_PATH = PROJECT_FOLDER / "storage" / "checkpoints.db"

DB_PATH.parent.mkdir(parents=True, exist_ok=True)

connection = sqlite3.connect(
    DB_PATH,
    check_same_thread=False
)

checkpointer = SqliteSaver(connection)


# Compile one graph
graph = builder.compile(checkpointer=checkpointer)