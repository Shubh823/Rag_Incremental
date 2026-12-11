"""KnowledgeHub Streamlit UI. Start FastAPI, then streamlit run src/frontend/app.py."""
import requests
import streamlit as st

st.set_page_config(page_title="Northstar KnowledgeHub", page_icon="📘", layout="wide")
API = "http://127.0.0.1:8000"

st.markdown("""
<style>
.stApp {background: #f6f9fd; color: #243750;}
section[data-testid="stSidebar"] {background: #e8f0fb;}
h1,h2,h3 {color: #234a77 !important;}
div.stButton > button[kind="primary"],div.stFormSubmitButton > button[kind="primary"] {
 background: #277eae; border: 0; border-radius: 10px; color: white;
}
div.stButton > button,div.stFormSubmitButton > button {border-radius:10px;}
[data-testid="stMetric"] {background:white; border:1px solid #dbe5f2; padding:12px; border-radius:12px;}
[data-testid="stChatMessage"] {background:#fff; border:1px solid #dce6f1; border-radius:14px;}
[data-testid="stChatMessage"][aria-label*="user"] {background:#fff0df; border-color:#f3d5ae; margin-left:auto; max-width:82%;}
[data-testid="stChatMessage"][aria-label*="assistant"] {background:#eaf3ff; border-color:#cbdff5; margin-right:auto; max-width:88%;}
</style>
""", unsafe_allow_html=True)


def api(method, path, *, body=None, params=None, user_header=None, role=None):
    headers = {}
    if user_header:
        headers["user-id"] = user_header
    if role:
        headers["role"] = role
    try:
        response = requests.request(method, API + path, json=body, params=params, headers=headers, timeout=120)
        try:
            data = response.json()
        except ValueError:
            st.error(f"Unexpected API response ({response.status_code})")
            return None
        if not response.ok:
            st.error(f"{response.status_code}: {data.get('detail', data) if isinstance(data, dict) else data}")
            return None
        return data
    except requests.RequestException as exc:
        st.error(f"FastAPI is unavailable: {exc}")
        return None


def badge(status):
    names = {
        "not_submitted": "Not submitted", "pending_human_review": "Pending human review",
        "approved_for_next_step": "Approved for next step", "needs_information": "Needs information",
        "recommendation_overridden": "Recommendation overridden", "needs_review": "Needs review",
        "registered": "Registered", "closed": "Closed",
    }
    return names.get(status, (status or "Not available").replace("_", " ").title())


def evidence_list(items):
    if not items:
        st.caption("None recorded")
    else:
        for item in items:
            st.markdown(f"- {str(item).replace('_', ' ')}")


def render_evidence(passages):
    if not passages:
        st.caption("No retrieved passages recorded.")
        return
    with st.expander(f"Supporting evidence ({len(passages)} passages)"):
        for i, item in enumerate(passages, 1):
            if not isinstance(item, dict):
                continue
            doc = item.get("document_id") or "Document"
            page = item.get("page")
            location = f" · Page {page + 1}" if isinstance(page, int) else ""
            st.markdown(f"**{i}. {doc}{location}**")
            st.caption(item.get("content", ""))


def render_report(report):
    if not report:
        st.info("No preliminary report available yet.")
        return
    st.markdown("#### Preliminary assessment")
    a, b, c = st.columns(3)
    a.metric("Claim", report.get("claim_id", "N/A"))
    b.metric("Coverage", badge(report.get("coverage_result")))
    estimate = report.get("estimate") or {}
    amount = estimate.get("total_estimate")
    c.metric("Indicative repair cost", f"₹{amount:,.2f}" if isinstance(amount, (int, float)) else "Unavailable")
    st.write("**Incident:**", report.get("summary") or "Not available")
    st.write("**Policy explanation:**", report.get("policy_reason") or "Not available")
    if estimate:
        with st.expander("Repair estimate breakdown"):
            for label, key in [("Parts", "parts_cost"), ("Labour", "labour_cost"),
                               ("Subtotal", "subtotal"), ("Tax", "tax_amount"), ("Total", "total_estimate")]:
                value = estimate.get(key)
                if isinstance(value, (int, float)):
                    st.write(f"**{label}:** ₹{value:,.2f}")
            st.caption(estimate.get("calculation_note", "Indicative estimate only, not a settlement."))
    st.write("**Missing evidence:**")
    evidence_list(report.get("missing_information"))
    if report.get("conditional_evidence"):
        st.write("**Conditional evidence:**")
        evidence_list(report["conditional_evidence"])
    render_evidence(report.get("retrieved_evidence"))
    if report.get("human_decision"):
        decision = report["human_decision"]
        st.success(f"Human decision: {badge(decision.get('decision'))}")
        st.write("**Reason:**", decision.get("reason") or "Not provided")
    st.caption("This is a preliminary assessment, not an approval of insurance payout or settlement.")


def render_claim_details(claim, *, officer=False):
    st.markdown(f"### {claim['claim_id']}")
    a, b, c = st.columns(3)
    a.metric("Claim status", badge(claim.get("claim_status")))
    b.metric("Review status", badge(claim.get("review_status")))
    c.metric("Policy", claim.get("policy_number", "N/A"))
    st.write("**Incident:**", claim.get("reported_description") or "Not available")
    st.write("**Date:**", claim.get("incident_date") or "N/A")
    st.write("**Vehicle / Damage / Severity:**", " · ".join(str(claim.get(k) or "N/A") for k in ("vehicle_type", "damage_type", "severity")))
    st.write("**Estimated damage reported:**", f"₹{claim['estimated_damage_amount']:,.2f}" if isinstance(claim.get("estimated_damage_amount"), (int,float)) else "Not recorded")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Evidence present**")
        evidence_list(claim.get("evidence_present"))
    with col2:
        st.markdown("**Evidence missing**")
        evidence_list(claim.get("evidence_missing"))
    if claim.get("review_id"):
        st.write("**Review ID:**", claim["review_id"])
        if claim.get("reviewer_decision"):
            st.write("**Reviewer decision:**", badge(claim["reviewer_decision"]))
            st.write("**Reviewer reason:**", claim.get("reviewer_reason") or "Not recorded")
    if claim.get("preliminary_report"):
        render_report(claim["preliminary_report"])
    if officer and claim.get("review_status") == "not_submitted":
        if st.button("Submit for human review", type="primary", key=f"submit_{claim['claim_id']}"):
            result = api("POST", f"/claims/{claim['claim_id']}/submit-for-review", user_header="officer_01")
            if result:
                st.success(f"Submitted. Review ID: {result.get('review_id')}")
                st.rerun()


def claim_list(admin=False):
    user_id = "reviewer_01" if admin else "user_01"
    claims = api("GET", "/claims", params={"user_id": user_id})
    if claims is None:
        return
    if not claims:
        st.info("No claims found.")
        return
    status_options = ["All"] + sorted({
    c.get("review_status", "not_submitted")
    for c in claims
    if admin or c.get("review_status") != "recommendation_overridden"
})

    selected_status = st.selectbox("Filter review status", status_options, format_func=lambda s: "All" if s == "All" else badge(s), key=f"filter_{user_id}")
    visible = [c for c in claims if selected_status == "All" or c.get("review_status") == selected_status]
    st.caption(f"Showing {len(visible)} of {len(claims)} claims")
    st.dataframe([{
        "Claim ID": c.get("claim_id"), "Policy": c.get("policy_number"),
        "Damage": c.get("damage_type"), "Claim status": badge(c.get("claim_status")),
        "Review status": badge(c.get("review_status")),
    } for c in visible], hide_index=True, use_container_width=True)
    if not visible:
        return
    claim_id = st.selectbox("Open claim details", [c["claim_id"] for c in visible], key=f"claim_select_{user_id}")
    detail = api("GET", f"/claims/{claim_id}", params={"user_id": user_id})
    if detail:
        with st.container(border=True):
            render_claim_details(detail, officer=not admin)


def create_claim():
    st.subheader("Create a new claim")
    with st.form("create_claim_form",clear_on_submit=True):
        claim_id = st.text_input("Claim ID", placeholder="CLM-2002")
        policy = st.selectbox("Policy", [f"POLICY-{n}" for n in range(5001, 5011)])
        incident_date = st.date_input("Incident date")
        c1, c2 = st.columns(2)
        with c1:
            vehicle = st.selectbox("Vehicle type", ["hatchback", "sedan", "SUV"])
            severity = st.selectbox("Severity", ["minor", "moderate", "major"])
        with c2:
            damage = st.selectbox("Damage type", ["front_bumper", "rear_bumper", "windscreen", "rear_door", "side_mirror", "front_fender", "engine_failure", "theft", "fire_damage"])
            amount = st.number_input("Reported damage amount (₹)", min_value=0, step=1000)
        description = st.text_area("Incident description")
        present = st.text_input("Evidence present (comma-separated)", placeholder="incident_description, photos")
        missing = st.text_input("Evidence missing (comma-separated)", placeholder="police_report_if_required")
        submit = st.form_submit_button("Create claim", type="primary")
    if submit:
        if not claim_id.strip() or not description.strip():
            st.warning("Enter a claim ID and incident description.")
            return
        body = {
            "claim_id": claim_id.strip().upper(), "user_id": "user_01", "policy_number": policy,
            "incident_date": incident_date.isoformat(), "vehicle_type": vehicle,
            "damage_type": damage, "severity": severity,
            "reported_description": description.strip(), "estimated_damage_amount": int(amount),
            "evidence_present": [x.strip() for x in present.split(",") if x.strip()],
            "evidence_missing": [x.strip() for x in missing.split(",") if x.strip()],
        }
        result = api("POST", "/claims", body=body)
        if result:
            st.success(f"Claim {result['claim_id']} created. Open My Claims to view or submit it.")


def chat_screen():
    user_id = "user_01" if st.session_state.role == "Claims Officer" else "reviewer_01"
    st.subheader("Gemini AI Assistant")
    st.caption("Ask about policies, procedures and claim information. Gemini can use the knowledge retrieval tool when needed.")
    chats = api("GET", f"/users/{user_id}/chats")
    if chats is None:
        return
    with st.form("new_chat", clear_on_submit=True):
        title = st.text_input("New chat title", placeholder="Motor insurance questions")
        new_chat = st.form_submit_button("Create chat")
    if new_chat:
        created = api("POST", "/chats", body={"user_id": user_id, "title": title.strip() or "New chat"})
        if created:
            st.session_state[f"active_chat_{user_id}"] = created["chat_id"]
            st.rerun()
    if not chats:
        st.info("Create a chat to begin.")
        return
    ids = [c["chat_id"] for c in chats]
    key = f"active_chat_{user_id}"
    if st.session_state.get(key) not in ids:
        st.session_state[key] = ids[-1]
    chosen = st.selectbox("Conversation", ids, index=ids.index(st.session_state[key]),
                          format_func=lambda i: next((c["title"] for c in chats if c["chat_id"] == i), str(i)), key=f"chat_select_{user_id}")
    st.session_state[key] = chosen
    history = api("GET", f"/chats/{chosen}", params={"user_id": user_id})
    if history is None:
        return
    for msg in history.get("messages", []):
        with st.chat_message("user" if msg.get("role") == "user" else "assistant"):
            st.markdown(msg.get("content", ""))
    question = st.chat_input("Type your message...", key=f"input_{user_id}")
    if question and question.strip():
        with st.spinner("Preparing answer..."):
            result = api("POST", "/assistant/query", body={"question": question.strip(), "user_id": user_id, "chat_id": chosen})
        if result:
            st.rerun()


def pending_reviews():
    st.subheader("Pending human reviews")
    reviews = api("GET", "/reviews/pending", user_header="reviewer_01")
    if reviews is None:
        return
    if not reviews:
        st.success("No pending reviews.")
        return
    st.dataframe([{"Review ID": r["review_id"], "Claim": r["claim_id"],
                   "Created": r.get("created_at")}
                  for r in reviews], hide_index=True, use_container_width=True)
    review_id = st.selectbox("Select review to inspect", [r["review_id"] for r in reviews])
    detail = api("GET", f"/reviews/{review_id}", user_header="reviewer_01")
    if not detail:
        return
    st.markdown(f"### Review {review_id}")
    st.write("**Claim:**", detail.get("claim_id"))
    render_report(detail.get("preliminary_report"))
    with st.form(f"review_form_{review_id}"):
        decision = st.selectbox("Decision", ["approve", "request_more_information"],
                                format_func=lambda x: "Approve" if x == "approve" else "Request more information")
        reason = st.text_area("Reason", placeholder="Explain your decision")
        submit = st.form_submit_button("Submit decision", type="primary")
    if submit:
        result = api("POST", f"/reviews/{review_id}/decision", user_header="reviewer_01", body={
            "decision": decision, "reason": reason.strip(),
            "new_recommendation": None,
        })
        if result:
            st.success(f"Review updated: {badge(result.get('status'))}")
            st.rerun()


def audit_history():
    st.subheader("Review audit history")
    claims = api("GET", "/claims", params={"user_id": "reviewer_01"})
    if claims is None:
        return
    reviewed = [c for c in claims if c.get("review_status") != "not_submitted"]
    if not reviewed:
        st.info("No reviewed or submitted claims yet.")
        return
    st.caption("Audit records load automatically for all claims with review activity.")
    all_records = []
    for claim in reviewed:
        records = api("GET", f"/cases/{claim['claim_id']}/audit", user_header="reviewer_01")
        if records:
            all_records.extend(records)
    if not all_records:
        st.info("No completed review decisions recorded yet.")
        return
    st.dataframe([{
        "Claim": r.get("claim_id"), "Decision": badge(r.get("decision")),
        "From": badge(r.get("old_status")), "To": badge(r.get("new_status")),
        "Reviewer": r.get("reviewer_id"), "Time": r.get("created_at"),
    } for r in all_records], hide_index=True, use_container_width=True)
    for record in all_records:
        with st.expander(f"{record.get('claim_id')} · {badge(record.get('decision'))} · {record.get('created_at', '')}"):
            st.write("**Reason:**", record.get("reason") or "Not provided")


st.title("📘 Northstar KnowledgeHub")
st.caption("Motor claims intelligence · Preliminary assessment · Human review")
with st.sidebar:
    st.markdown("### Dashboard")
    role = st.radio("Choose view", ["Claims Officer", "Claims Reviewer"])
    st.session_state.role = role
    if role == "Claims Officer":
        screen = st.radio("Navigate", ["My Claims", "Create Claim", "AI Assistant"])
    else:
        screen = st.radio("Navigate", ["All Claims", "Pending Reviews", "Audit History", "AI Assistant"])
    st.divider()
    st.caption("Local demo identities. No login or verified authorization.")

if screen in ("My Claims", "All Claims"):
    st.subheader(screen)
    claim_list(admin=screen == "All Claims")
elif screen == "Create Claim":
    create_claim()
elif screen == "AI Assistant":
    chat_screen()
elif screen == "Pending Reviews":
    pending_reviews()
elif screen == "Audit History":
    audit_history()
