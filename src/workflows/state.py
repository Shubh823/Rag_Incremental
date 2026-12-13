from typing import TypedDict, NotRequired


class ClaimAssessmentState(TypedDict):

    claim_id: str
    claim: dict | None
    policy_result: dict | None
    retrieved_evidence: list
    estimate: dict | None
    preliminary_report: dict | None
    missing_information: list
    errors: list
    status: str
    role: str
    question: str

    # Day 37: Parallel specialist agents
    policy_findings: NotRequired[dict | None]
    evidence_findings: NotRequired[dict | None]

    # Day 37: Human-in-the-loop
    review_request: NotRequired[dict | None]
    reviewer_decision: NotRequired[dict | None]
    workflow_mode: NotRequired[str]