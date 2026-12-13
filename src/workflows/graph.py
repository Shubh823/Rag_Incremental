import sqlite3
import logging
import time

from pathlib import Path
from functools import wraps

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.errors import GraphInterrupt

from src.workflows.state import ClaimAssessmentState

from src.workflows.nodes import (
    load_claim,
    check_policy,
    retrieve_evidence,
    calculate_estimate,
    prepare_assessment,
    set_assessment_status,

    # Multi-agent nodes
    specialist_supervisor,
    policy_specialist,
    evidence_specialist,
    assessment_coordinator,

    # Human review nodes
    create_review_request,
    await_human_review,
    apply_review_decision,
    finalise_case
)


# --------------------------------------------------
# Logging configuration
# --------------------------------------------------

PROJECT_FOLDER = Path(__file__).resolve().parents[2]

LOG_FOLDER = PROJECT_FOLDER / "logs"
LOG_FOLDER.mkdir(parents=True, exist_ok=True)

LOG_PATH = LOG_FOLDER / "knowledgehub.log"

logger = logging.getLogger("knowledgehub.langgraph")
logger.setLevel(logging.INFO)

if not logger.handlers:

    handler = logging.FileHandler(
        LOG_PATH,
        encoding="utf-8"
    )

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    handler.setFormatter(formatter)
    logger.addHandler(handler)


# --------------------------------------------------
# Node logging and tracing
# --------------------------------------------------

def trace_node(node_name, node_function):

    @wraps(node_function)
    def wrapper(state):

        start_time = time.perf_counter()

        logger.info(
            "START | Node=%s | Claim=%s",
            node_name,
            state.get("claim_id")
        )

        try:

            result = node_function(state)

            duration = time.perf_counter() - start_time

            logger.info(
                "SUCCESS | Node=%s | Claim=%s | Duration=%.4fs",
                node_name,
                state.get("claim_id"),
                duration
            )

            return result

        except GraphInterrupt:

            duration = time.perf_counter() - start_time

            logger.info(
                "INTERRUPTED | Node=%s | Claim=%s | Duration=%.4fs",
                node_name,
                state.get("claim_id"),
                duration
            )

            raise

        except Exception:

            duration = time.perf_counter() - start_time

            logger.exception(
                "FAILED | Node=%s | Claim=%s | Duration=%.4fs",
                node_name,
                state.get("claim_id"),
                duration
            )

            raise

    return wrapper


# --------------------------------------------------
# Create LangGraph
# --------------------------------------------------

builder = StateGraph(ClaimAssessmentState)


# --------------------------------------------------
# Register all nodes with tracing
# --------------------------------------------------

nodes = {

    # Existing assessment nodes
    "load_claim": load_claim,
    "check_policy": check_policy,
    "retrieve_evidence": retrieve_evidence,
    "calculate_estimate": calculate_estimate,
    "prepare_assessment": prepare_assessment,

    # Multi-agent nodes
    "specialist_supervisor": specialist_supervisor,
    "policy_specialist": policy_specialist,
    "evidence_specialist": evidence_specialist,
    "assessment_coordinator": assessment_coordinator,

    # Assessment routing
    "set_assessment_status": set_assessment_status,

    # Existing HITL nodes
    "create_review_request": create_review_request,
    "await_human_review": await_human_review,
    "apply_review_decision": apply_review_decision,
    "finalise_case": finalise_case
}


for node_name, node_function in nodes.items():

    builder.add_node(
        node_name,
        trace_node(node_name, node_function)
    )


# --------------------------------------------------
# Existing claim assessment workflow
# --------------------------------------------------

builder.add_edge(START, "load_claim")


# Stop if claim does not exist
builder.add_conditional_edges(
    "load_claim",
    lambda state: (
        "stop"
        if state["claim"] is None
        else "continue"
    ),
    {
        "stop": END,
        "continue": "check_policy"
    }
)


builder.add_edge(
    "check_policy",
    "retrieve_evidence"
)

builder.add_edge(
    "retrieve_evidence",
    "calculate_estimate"
)

builder.add_edge(
    "calculate_estimate",
    "prepare_assessment"
)


# --------------------------------------------------
# Multi-agent workflow
# --------------------------------------------------

# Send preliminary assessment to supervisor
builder.add_edge(
    "prepare_assessment",
    "specialist_supervisor"
)


# Supervisor dispatches both specialists in parallel
builder.add_edge(
    "specialist_supervisor",
    "policy_specialist"
)

builder.add_edge(
    "specialist_supervisor",
    "evidence_specialist"
)


# Wait for both specialists before combining results
builder.add_edge(
    ["policy_specialist", "evidence_specialist"],
    "assessment_coordinator"
)


# Continue existing assessment routing
builder.add_edge(
    "assessment_coordinator",
    "set_assessment_status"
)


# --------------------------------------------------
# Decide whether human review is required
# --------------------------------------------------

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


# --------------------------------------------------
# Existing Human-in-the-Loop workflow
# --------------------------------------------------

builder.add_edge(
    "create_review_request",
    "await_human_review"
)

builder.add_edge(
    "await_human_review",
    "apply_review_decision"
)

builder.add_edge(
    "apply_review_decision",
    "finalise_case"
)

builder.add_edge(
    "finalise_case",
    END
)


# --------------------------------------------------
# SQLite checkpoint storage
# --------------------------------------------------

DB_PATH = PROJECT_FOLDER / "storage" / "checkpoints.db"

DB_PATH.parent.mkdir(
    parents=True,
    exist_ok=True
)

connection = sqlite3.connect(
    DB_PATH,
    check_same_thread=False
)

checkpointer = SqliteSaver(connection)


# --------------------------------------------------
# Compile the same LangGraph
# --------------------------------------------------

graph = builder.compile(
    checkpointer=checkpointer
)