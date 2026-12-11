import json

from src.tools.claims import get_claim_details
from src.workflows.state import ClaimAssessmentState
from src.tools.policy import lookup_policy_coverage
from src.tools.knowledge import search_knowledge
from src.tools.estimates import calculate_repair_estimate
from src.tools.knowledge import search_knowledge_for_graph
from langchain_google_genai import ChatGoogleGenerativeAI

from uuid import uuid4
from langgraph.types import interrupt
from src.memory.review_store import save_review

from dotenv import load_dotenv
load_dotenv()

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite"
)



def load_claim(state: ClaimAssessmentState):

    result = get_claim_details.invoke({
        "claim_id": state["claim_id"]
    })

    if result.startswith("No claim found"):
        return {
            "claim": None,
            "status": "claim_not_found",
            "errors": [result]
        }

    claim = json.loads(result)

    return {
        "claim": claim,
        "status": "claim_loaded"
    }



def check_policy(state: ClaimAssessmentState):

    claim = state["claim"]

    result = lookup_policy_coverage.invoke({
        "policy_number": claim["policy_number"],
        "incident_date": claim["incident_date"],
        "damage_type": claim["damage_type"]
    })

    if result.startswith("No policy found"):
        return {
            "policy_result": None,
            "status": "policy_not_found",
            "errors": [result]
        }

    policy_result = json.loads(result)

    return {
        "policy_result": policy_result,
        "status": "policy_checked"
    }


def set_assessment_status(state: ClaimAssessmentState):

    route = route_assessment(state)

    return {"status": route}



def retrieve_evidence(state: ClaimAssessmentState):

    claim = state["claim"]

    # Use user's question if provided
    question = state.get("question")

    # Otherwise generate a question from claim details
    if not question:
        question = (
            f"What policy clauses and SOP evidence requirements apply "
            f"to {claim['damage_type']} damage?"
        )

    documents = search_knowledge_for_graph(
        question,
        state.get("role")
    )

    evidence = []

    for doc in documents:
        evidence.append({
            "content": doc.page_content,
            "document_id": doc.metadata.get("document_id"),
            "page": doc.metadata.get("page"),
            "section": doc.metadata.get("section")
        })

    return {
        "retrieved_evidence": evidence,
        "status": "evidence_retrieved" if evidence else "evidence_not_found"
    }



def calculate_estimate(state: ClaimAssessmentState):

    claim = state["claim"]

    result = calculate_repair_estimate.invoke({
        "damage_type": claim["damage_type"],
        "vehicle_type": claim["vehicle_type"],
        "severity": claim["severity"]
    })

    try:
        estimate = json.loads(result)

    except json.JSONDecodeError:
        return {
            "estimate": None,
            "errors": [result],
            "status": "estimate_failed"
        }

    return {
        "estimate": estimate,
        "status": "estimate_calculated"
    }




def prepare_assessment(state: ClaimAssessmentState):

    claim = state["claim"]
    policy = state["policy_result"]
    evidence = state["retrieved_evidence"]
    estimate = state["estimate"]

    missing = claim.get("evidence_missing", [])

    mandatory_missing = []
    conditional_missing = []

    for item in missing:
        if item == "police_report_if_required":
            conditional_missing.append(item)
        else:
            mandatory_missing.append(item)

    report = {
        "claim_id": state["claim_id"],
        "claim_status": claim["claim_status"],
        "summary": claim["reported_description"],
        "coverage_result": policy["coverage_result"] if policy else "needs_review",
        "policy_reason": policy["reason"] if policy else "Policy information unavailable",
        "retrieved_evidence": evidence,
        "missing_information": missing,
        "conditional_evidence": conditional_missing,
        "estimate": estimate,
        "recommendation": "Requires human review"
    }

    return {
        "preliminary_report": report,
        "missing_information": mandatory_missing,
        "status": "assessment_prepared"
    }




def route_assessment(state: ClaimAssessmentState):

    if state["claim"] is None:
        return "claim_not_found"

    policy = state["policy_result"]

    if policy is None:
        return "needs_review"

    if policy["rule_id"] in ["PERIOD-001", "CANCEL-001"]:
        return "needs_review"

    if state["missing_information"]:
        return "needs_information"

    return "ready_for_human_review"




def create_review_request(state: ClaimAssessmentState):

    review = {
        "review_id": "REV-" + str(uuid4())[:8],
        "claim_id": state["claim_id"],
        "recommendation": state["status"]
    }

    return {
        "review_request": review,
        "status": "pending_human_review"
    }


def await_human_review(state: ClaimAssessmentState):

    review = state["review_request"]

    decision = interrupt({
        "review_id": review["review_id"],
        "claim_id": state["claim_id"],
        "recommendation": review["recommendation"]
    })

    return {
        "reviewer_decision": decision,
        "status": "review_received"
    }


def apply_review_decision(state: ClaimAssessmentState):

    decision = state["reviewer_decision"]["decision"]

    if decision == "approve":
        status = "approved"

    elif decision == "request_more_information":
        status = "needs_more_information"

    else:
        raise ValueError(f"Invalid reviewer decision: {decision}")

    return {"status": status}



def finalise_case(state: ClaimAssessmentState):

    report = state["preliminary_report"].copy()

    decision = state["reviewer_decision"]

    report["human_decision"] = decision

    report["claim_status"] = state["status"]

    report["original_recommendation"] = (
        state["review_request"]["recommendation"]
    )

    report["revised_recommendation"] = (
        decision.get("new_recommendation")
        if decision["decision"] == "override"
        else None
    )

    return {
        "preliminary_report": report
    }







# def policy_specialist(state: ClaimAssessmentState):

#     claim = state["claim"]

#     # Only policy documents
#     policies = [
#         doc for doc in state["retrieved_evidence"]
#         if doc["document_id"].startswith("POL-")
#     ]

#     context = "\n\n".join(
#         f"Document: {doc['document_id']}\n"
#         f"Page: {doc['page']}\n"
#         f"Content: {doc['content']}"
#         for doc in policies
#     )

#     prompt = f"""
#     You are a motor insurance policy specialist.

#     Claim details:
#     {claim}

#     Retrieved policy documents:
#     {context}

#     Identify:
#     1. Applicable policy clauses
#     2. Relevant exclusions
#     3. Conflicting or uncertain information
#     4. Supporting document IDs and pages

#     Use only the provided documents.
#     Do not invent clauses.
#     Do not calculate repair estimates.
#     Do not approve or reject claims.

#     If evidence is insufficient, clearly say so.
#     """

#     response = llm.invoke(prompt)

#     findings = state.get("specialist_findings", {}).copy()
#     findings["policy"] = response.content

#     return {
#         "specialist_findings": findings
#     }



# def evidence_specialist(state: ClaimAssessmentState):

#     claim = state["claim"]

#     # Only SOP documents
#     sops = [
#         doc for doc in state["retrieved_evidence"]
#         if doc["document_id"].startswith("SOP-")
#     ]

#     context = "\n\n".join(
#         f"Document: {doc['document_id']}\n"
#         f"Page: {doc['page']}\n"
#         f"Content: {doc['content']}"
#         for doc in sops
#     )

#     prompt = f"""
#     You are a motor insurance evidence specialist.

#     Claim details:
#     {claim}

#     Retrieved SOP documents:
#     {context}

#     Identify:
#     1. Required evidence according to the SOPs
#     2. Evidence already present
#     3. Missing or conditional evidence
#     4. Next process step
#     5. Supporting document IDs and pages

#     Use only the provided claim details and SOPs.
#     Do not invent evidence requirements.
#     Do not decide policy coverage.
#     Do not approve or reject claims.

#     If information is insufficient, clearly mention it.
#     """

#     response = llm.invoke(prompt)

#     findings = state.get("specialist_findings", {}).copy()
#     findings["evidence"] = response.content

#     return {
#         "specialist_findings": findings
#     }




# def assessment_coordinator(state: ClaimAssessmentState):

#     findings = state.get("specialist_findings", {})

#     report = state["preliminary_report"].copy()

#     # Add specialist findings to existing report
#     report["policy_specialist"] = findings.get("policy")
#     report["evidence_specialist"] = findings.get("evidence")

#     return {
#         "preliminary_report": report,
#         "status": "specialists_completed"
#     }