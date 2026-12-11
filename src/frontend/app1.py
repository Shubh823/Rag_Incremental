"""Northstar KnowledgeHub Streamlit UI.
Start FastAPI first, then: streamlit run src/frontend/app.py

UI-only enhancements. Existing API routes and demo identities are preserved.
"""
import html
from datetime import date

import requests
import streamlit as st

API = "http://127.0.0.1:8000"
OFFICER = "user_01"
REVIEWER = "reviewer_01"

st.set_page_config(page_title="Northstar | KnowledgeHub", page_icon="🛡️", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');
:root {--navy:#10213d;--blue:#2563eb;--muted:#66758d;--line:#e5eaf3;--surface:#ffffff}
html,body,[class*="css"],.stApp {font-family:'DM Sans',sans-serif}
.stApp {background:#f5f7fc;color:#182b46}
.block-container {max-width:1450px;padding-top:1.6rem;padding-bottom:3rem}
h1,h2,h3,h4 {font-family:'Manrope',sans-serif!important;letter-spacing:-.035em;color:#172b49!important}
h1 {font-weight:800!important}
p {line-height:1.55}
[data-testid="stSidebar"] {background:#101e35!important;border-right:1px solid #263852}
[data-testid="stSidebar"] * {color:#eaf1ff!important}
[data-testid="stSidebar"] [data-testid="stRadio"] label {border-radius:10px}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {background:#263a5b}
[data-testid="stSidebar"] hr {border-color:#33445d}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] * {color:#9fb0cd!important}
[data-testid="stMetric"] {background:white;padding:19px 20px;border:1px solid var(--line);border-radius:16px;box-shadow:0 4px 18px #20375a08}
[data-testid="stMetricLabel"] {color:#64748b}
[data-testid="stMetricValue"] {font-family:'Manrope',sans-serif;color:#142d4c;font-weight:800}
[data-testid="stVerticalBlockBorderWrapper"] > div {border-color:#e4eaf3!important;border-radius:16px!important}
.stButton button[kind="primary"],.stFormSubmitButton button[kind="primary"] {background:#2563eb!important;border-color:#2563eb!important;color:white!important}
.stButton button,.stFormSubmitButton button {border-radius:10px!important;font-weight:700!important;min-height:40px}
[data-testid="stChatMessage"] {background:#fff;border:1px solid #e4eaf3;border-radius:16px;margin-bottom:10px}
[data-testid="stChatMessage"][aria-label*="assistant"] {background:#edf4ff}
[data-testid="stDataFrame"] {border-radius:12px;overflow:hidden}
[data-testid="stForm"] {background:#fff;border:1px solid #e3eaf4;border-radius:18px;padding:20px}
.hero {background:linear-gradient(115deg,#142b4e,#205caa 72%,#3687d9);padding:28px 32px;border-radius:22px;color:white;margin:5px 0 24px;box-shadow:0 10px 30px #1a4a8a20}
.hero .eyebrow {color:#b9d7ff;font-size:12px;font-weight:800;letter-spacing:.15em;text-transform:uppercase}
.hero h1 {color:#fff!important;margin:6px 0!important;font-size:2rem!important}
.hero p {color:#e0edff;margin:0;font-size:14px}
.section-title {font-family:'Manrope',sans-serif;font-weight:800;color:#172b49;font-size:19px;margin:20px 0 12px}
.soft-card {background:white;border:1px solid #e4eaf3;border-radius:16px;padding:18px 20px;margin:8px 0 14px;box-shadow:0 3px 14px #17335807}
.soft-card .label {font-size:12px;color:#6a7890;font-weight:700;text-transform:uppercase;letter-spacing:.06em}
.soft-card .value {font-size:17px;font-weight:800;color:#1c3556;margin-top:7px}
.status {display:inline-block;padding:5px 11px;border-radius:999px;font-size:12px;font-weight:800;white-space:nowrap;border:1px solid transparent}
.status-green {color:#047857;background:#dff8ed;border-color:#b7ebd3}
.status-amber {color:#9a5b00;background:#fff1ce;border-color:#f9d990}
.status-red {color:#b42335;background:#ffe6e9;border-color:#fac3cb}
.status-blue {color:#2058b1;background:#e5efff;border-color:#cbdcff}
.status-gray {color:#58687e;background:#eef1f6;border-color:#dfe5ed}
.kicker {color:#66758d;font-size:13px;margin-bottom:14px}
.brand {font-family:'Manrope',sans-serif;font-size:23px;font-weight:800;color:white;letter-spacing:-.05em}
.brand-sub {font-size:12px;color:#a7b9d6;margin-top:3px}
.divider {height:1px;background:#e9edf4;margin:15px 0}
@media(max-width:640px){.hero{padding:22px}.hero h1{font-size:1.5rem!important}.block-container{padding-left:1rem;padding-right:1rem}}
</style>
""", unsafe_allow_html=True)


def esc(value):
    return html.escape(str(value if value is not None else ""))


def api(method, path, *, body=None, params=None, user_header=None, role=None, quiet=False):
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
            if not quiet:
                st.error(f"Unexpected API response ({response.status_code}).")
            return None
        if not response.ok:
            if not quiet:
                detail = data.get("detail", data) if isinstance(data, dict) else data
                st.error(f"API {response.status_code}: {detail}")
            return None
        return data
    except requests.RequestException as exc:
        if not quiet:
            st.error(f"Cannot connect to FastAPI: {exc}")
        return None


STATUS_NAMES = {
    "not_submitted": "Not submitted", "pending_human_review": "Pending review",
    "approved_for_next_step": "Approved", "approve": "Approved", "approved": "Approved",
    "needs_information": "More information needed", "request_more_information": "More information needed",
    "recommendation_overridden": "Overridden", "needs_review": "Needs review",
    "registered": "Registered", "closed": "Closed", "pending": "Pending",
    "rejected": "Rejected", "covered": "Covered", "not_covered": "Not covered",
}


def badge(value):
    return STATUS_NAMES.get(value, str(value or "Not available").replace("_", " ").title())


def tone(value):
    value = str(value or "").lower()
    if value in {"approve", "approved", "approved_for_next_step", "covered", "closed"}:
        return "green"
    if value in {"pending", "pending_human_review", "needs_review", "registered"}:
        return "amber"
    if value in {"needs_information", "request_more_information", "rejected", "not_covered"}:
        return "red"
    if value in {"not_submitted", "recommendation_overridden"}:
        return "blue"
    return "gray"


def status_pill(value):
    return f'<span class="status status-{tone(value)}">{esc(badge(value))}</span>'


def card(label, value, *, status=None):
    content = status_pill(status) if status is not None else esc(value)
    st.markdown(f'<div class="soft-card"><div class="label">{esc(label)}</div><div class="value">{content}</div></div>', unsafe_allow_html=True)


def money(value):
    return f"₹{value:,.2f}" if isinstance(value, (int, float)) and not isinstance(value, bool) else "Not recorded"


def evidence_list(items):
    if not items:
        st.caption("None recorded")
    else:
        for item in items:
            st.markdown(f"• {str(item).replace('_', ' ')}")


def render_evidence(passages):
    if not passages:
        st.caption("No retrieved passages recorded.")
        return
    with st.expander(f"📚 Supporting evidence ({len(passages)} passages)"):
        for i, item in enumerate(passages, 1):
            if not isinstance(item, dict):
                continue
            page = item.get("page")
            location = f" · Page {page + 1}" if isinstance(page, int) else ""
            st.markdown(f"**{i}. {item.get('document_id') or 'Document'}{location}**")
            st.caption(item.get("content", ""))


def render_report(report):
    if not report:
        st.info("No preliminary assessment available yet.")
        return
    st.markdown('<div class="section-title">🧾 Preliminary assessment</div>', unsafe_allow_html=True)
    a, b, c = st.columns(3)
    with a:
        card("Claim", report.get("claim_id") or "N/A")
    with b:
        card("Coverage", "", status=report.get("coverage_result"))
    with c:
        card("Indicative repair cost", money((report.get("estimate") or {}).get("total_estimate")))
    st.markdown("**Incident summary**")
    st.write(report.get("summary") or "Not available")
    st.markdown("**Policy explanation**")
    st.write(report.get("policy_reason") or "Not available")
    estimate = report.get("estimate") or {}
    if estimate:
        with st.expander("💰 Repair estimate breakdown"):
            for label, key in [("Parts", "parts_cost"), ("Labour", "labour_cost"), ("Subtotal", "subtotal"), ("Tax", "tax_amount"), ("Total", "total_estimate")]:
                if isinstance(estimate.get(key), (int, float)):
                    st.write(f"**{label}:** {money(estimate[key])}")
            st.caption(estimate.get("calculation_note") or "Indicative estimate only, not a settlement.")
    left, right = st.columns(2)
    with left:
        st.markdown("**Missing evidence**")
        evidence_list(report.get("missing_information"))
    with right:
        st.markdown("**Conditional evidence**")
        evidence_list(report.get("conditional_evidence"))
    render_evidence(report.get("retrieved_evidence"))
    decision = report.get("human_decision")
    if isinstance(decision, dict):
        st.markdown(f"**Human decision:** {status_pill(decision.get('decision'))}", unsafe_allow_html=True)
        st.write("**Reason:**", decision.get("reason") or "Not provided")
    st.caption("Assessment and repair estimate are preliminary, not confirmation of payout or settlement.")


def render_claim_details(claim, *, officer=False):
    st.markdown(f"### Claim {claim.get('claim_id', 'N/A')}")
    a, b, c = st.columns(3)
    with a:
        card("Claim status", "", status=claim.get("claim_status"))
    with b:
        card("Review status", "", status=claim.get("review_status"))
    with c:
        card("Policy number", claim.get("policy_number") or "N/A")
    tab1, tab2, tab3 = st.tabs(["📋 Incident details", "🧾 Assessment", "✅ Review activity"])
    with tab1:
        st.markdown("**Incident description**")
        st.write(claim.get("reported_description") or "Not available")
        a, b, c = st.columns(3)
        with a:
            card("Incident date", claim.get("incident_date") or "N/A")
        with b:
            card("Vehicle", str(claim.get("vehicle_type") or "N/A").replace("_", " ").title())
        with c:
            card("Reported amount", money(claim.get("estimated_damage_amount")))
        st.write("**Damage type:**", str(claim.get("damage_type") or "N/A").replace("_", " ").title())
        st.write("**Severity:**", str(claim.get("severity") or "N/A").title())
        left, right = st.columns(2)
        with left:
            st.markdown("**✅ Evidence present**")
            evidence_list(claim.get("evidence_present"))
        with right:
            st.markdown("**⚠️ Evidence missing**")
            evidence_list(claim.get("evidence_missing"))
    with tab2:
        render_report(claim.get("preliminary_report"))
    with tab3:
        st.write("**Review ID:**", claim.get("review_id") or "Not assigned")
        if claim.get("reviewer_decision"):
            st.markdown(f"**Decision:** {status_pill(claim['reviewer_decision'])}", unsafe_allow_html=True)
            st.write("**Reviewer reason:**", claim.get("reviewer_reason") or "Not recorded")
        else:
            st.info("No reviewer decision recorded yet.")
        if officer and claim.get("review_status") == "not_submitted":
            if st.button("Submit for human review", type="primary", key=f"submit_{claim['claim_id']}"):
                result = api("POST", f"/claims/{claim['claim_id']}/submit-for-review", user_header="officer_01")
                if result:
                    st.toast(f"Submitted for review: {result.get('review_id', '')}", icon="✅")
                    st.rerun()


def load_claims(admin=False):
    return api("GET", "/claims", params={"user_id": REVIEWER if admin else OFFICER})


def overview(claims, admin=False):
    total = len(claims)
    pending = sum(c.get("review_status") in {"pending_human_review", "needs_review"} for c in claims)
    approved = sum(c.get("review_status") in {"approve", "approved", "approved_for_next_step"} or c.get("reviewer_decision") in {"approve", "approved"} for c in claims)
    more = sum(c.get("review_status") in {"needs_information", "request_more_information"} or c.get("reviewer_decision") == "request_more_information" for c in claims)
    cols = st.columns(4)
    for col, label, value in zip(cols, ["Total claims", "Pending review", "Approved", "Needs information"], [total, pending, approved, more]):
        with col:
            st.metric(label, value)
    st.caption("Counts reflect claim records returned by FastAPI. Review status and claim status are separate fields.")


def claim_list(admin=False):
    claims = load_claims(admin)
    if claims is None:
        return
    overview(claims, admin)
    st.markdown('<div class="section-title">Claim explorer</div>', unsafe_allow_html=True)
    if not claims:
        st.info("No claims yet. Create a claim to get started." if not admin else "No claims found.")
        return
    a, b, c = st.columns([2, 1, 1])
    with a:
        query = st.text_input("Search claims", placeholder="Claim ID, policy, damage...", key=f"search_{admin}")
    statuses = sorted({str(x.get("review_status") or "not_submitted") for x in claims})
    with b:
        selected_status = st.selectbox("Review status", ["All"] + statuses, format_func=lambda x: x if x == "All" else badge(x), key=f"filter_{admin}")
    with c:
        order = st.selectbox("Sort", ["Claim ID (A–Z)", "Claim ID (Z–A)"], key=f"sort_{admin}")
    q = query.strip().lower()
    visible = [x for x in claims if (selected_status == "All" or (x.get("review_status") or "not_submitted") == selected_status) and (not q or any(q in str(x.get(k) or "").lower() for k in ("claim_id", "policy_number", "damage_type", "reported_description")))]
    visible.sort(key=lambda x: str(x.get("claim_id", "")), reverse=order.endswith("Z–A)"))
    st.caption(f"Showing {len(visible)} of {len(claims)} claims")
    if not visible:
        st.info("No claims match your filters.")
        return
    for claim in visible:
        claim_id = claim.get("claim_id")
        with st.container(border=True):
            left, middle, right = st.columns([2, 2, 1])
            with left:
                st.markdown(f"**🛡️ {esc(claim_id)}**")
                st.caption(f"Policy: {claim.get('policy_number') or 'N/A'}")
            with middle:
                st.markdown(f"Claim: {status_pill(claim.get('claim_status'))}", unsafe_allow_html=True)
                st.markdown(f"Review: {status_pill(claim.get('review_status'))}", unsafe_allow_html=True)
            with right:
                st.caption(str(claim.get("damage_type") or "N/A").replace("_", " ").title())
                if st.button("View details →", key=f"open_{admin}_{claim_id}", use_container_width=True):
                    st.session_state[f"selected_claim_{admin}"] = claim_id
    chosen = st.session_state.get(f"selected_claim_{admin}")
    if chosen not in [x.get("claim_id") for x in visible]:
        chosen = None
    if chosen:
        st.divider()
        st.markdown('<div class="section-title">Selected claim</div>', unsafe_allow_html=True)
        detail = api("GET", f"/claims/{chosen}", params={"user_id": REVIEWER if admin else OFFICER})
        if detail:
            with st.container(border=True):
                render_claim_details(detail, officer=not admin)
            if st.button("Close details", key=f"close_{admin}"):
                st.session_state[f"selected_claim_{admin}"] = None
                st.rerun()


def create_claim():
    st.markdown('<div class="section-title">Register a motor insurance claim</div>', unsafe_allow_html=True)
    st.caption("Complete the incident details and supporting evidence. Submission for human review happens separately in My Claims.")
    with st.form("create_claim_form", clear_on_submit=True):
        st.markdown("#### 01 · Policy & incident")
        a, b, c = st.columns(3)
        with a:
            claim_id = st.text_input("Claim ID *", placeholder="CLM-2002")
        with b:
            policy = st.selectbox("Policy", [f"POLICY-{n}" for n in range(5001, 5011)])
        with c:
            incident_date = st.date_input("Incident date", max_value=date.today())
        st.markdown("#### 02 · Damage details")
        a, b, c = st.columns(3)
        with a:
            vehicle = st.selectbox("Vehicle type", ["hatchback", "sedan", "SUV"])
        with b:
            damage = st.selectbox("Damage type", ["front_bumper", "rear_bumper", "windscreen", "rear_door", "side_mirror", "front_fender", "engine_failure", "theft", "fire_damage"], format_func=lambda x: x.replace("_", " ").title())
        with c:
            severity = st.selectbox("Severity", ["minor", "moderate", "major"])
        amount = st.number_input("Reported damage amount (₹)", min_value=0, step=1000)
        description = st.text_area("Incident description *", placeholder="Describe what happened, where, and what was damaged...", height=120)
        st.markdown("#### 03 · Supporting evidence")
        a, b = st.columns(2)
        with a:
            present = st.text_input("Evidence present", placeholder="incident_description, photos")
        with b:
            missing = st.text_input("Evidence missing", placeholder="police_report_if_required")
        st.caption("Separate multiple evidence items with commas.")
        submit = st.form_submit_button("Create claim", type="primary", use_container_width=True)
        if submit:
            if not claim_id.strip() or not description.strip():
                st.warning("Claim ID and incident description are required.")
            else:
                body = {"claim_id": claim_id.strip().upper(), "user_id": OFFICER, "policy_number": policy, "incident_date": incident_date.isoformat(), "vehicle_type": vehicle, "damage_type": damage, "severity": severity, "reported_description": description.strip(), "estimated_damage_amount": int(amount), "evidence_present": [x.strip() for x in present.split(",") if x.strip()], "evidence_missing": [x.strip() for x in missing.split(",") if x.strip()]}
                result = api("POST", "/claims", body=body)
                if result:
                    st.session_state["claim_created_notice"] = str(result.get("claim_id", body["claim_id"]))
                    st.rerun()
    if st.session_state.get("claim_created_notice"):
        st.success(f"Claim {st.session_state.pop('claim_created_notice')} created. Find it under My Claims to submit for review.")


def chat_screen():
    user_id = OFFICER if st.session_state.role == "Claims Officer" else REVIEWER
    st.markdown('<div class="section-title">Gemini AI Assistant</div>', unsafe_allow_html=True)
    st.caption("Ask about insurance policies, claims and procedures. Answers are generated by the existing backend assistant.")
    chats = api("GET", f"/users/{user_id}/chats")
    if chats is None:
        return
    with st.expander("➕ Start a new conversation", expanded=not bool(chats)):
        with st.form("new_chat", clear_on_submit=True):
            title = st.text_input("Conversation title", placeholder="Motor insurance questions")
            new_chat = st.form_submit_button("Create conversation", type="primary")
            if new_chat:
                created = api("POST", "/chats", body={"user_id": user_id, "title": title.strip() or "New chat"})
                if created:
                    st.session_state[f"active_chat_{user_id}"] = created["chat_id"]
                    st.rerun()
    if not chats:
        st.info("Create a conversation to begin chatting.")
        return
    ids = [c["chat_id"] for c in chats]
    key = f"active_chat_{user_id}"
    if st.session_state.get(key) not in ids:
        st.session_state[key] = ids[-1]
    chosen = st.selectbox("Conversation", ids, index=ids.index(st.session_state[key]), format_func=lambda i: next((c.get("title") or str(i) for c in chats if c["chat_id"] == i), str(i)), key=f"chat_select_{user_id}")
    st.session_state[key] = chosen
    history = api("GET", f"/chats/{chosen}", params={"user_id": user_id})
    if history is None:
        return
    messages = history.get("messages", [])
    if not messages:
        st.info("No messages yet. Ask your first question below.")
    for msg in messages:
        with st.chat_message("user" if msg.get("role") == "user" else "assistant"):
            st.markdown(msg.get("content", ""))
    question = st.chat_input("Ask KnowledgeHub...", key=f"input_{user_id}")
    if question and question.strip():
        with st.spinner("Thinking..."):
            result = api("POST", "/assistant/query", body={"question": question.strip(), "user_id": user_id, "chat_id": chosen})
        if result:
            st.rerun()


def pending_reviews():
    st.markdown('<div class="section-title">Human review queue</div>', unsafe_allow_html=True)
    reviews = api("GET", "/reviews/pending", user_header=REVIEWER)
    if reviews is None:
        return
    st.metric("Awaiting decision", len(reviews))
    if not reviews:
        st.success("All caught up. No pending reviews.")
        return
    review_id = st.selectbox("Select review", [r["review_id"] for r in reviews], format_func=lambda x: f"{next((r.get('claim_id', '') for r in reviews if r['review_id'] == x), '')} · {x}")
    detail = api("GET", f"/reviews/{review_id}", user_header=REVIEWER)
    if not detail:
        return
    st.markdown(f"**Claim:** {detail.get('claim_id') or 'N/A'}")
    render_report(detail.get("preliminary_report"))
    with st.form(f"review_form_{review_id}"):
        st.markdown("#### Record reviewer decision")
        decision = st.radio("Decision", ["approve", "request_more_information"], format_func=lambda x: "✅ Approve" if x == "approve" else "📩 Request more information", horizontal=True)
        reason = st.text_area("Reason", placeholder="Explain your decision for the audit trail")
        submit = st.form_submit_button("Submit decision", type="primary")
        if submit:
            result = api("POST", f"/reviews/{review_id}/decision", user_header=REVIEWER, body={"decision": decision, "reason": reason.strip(), "new_recommendation": None})
            if result:
                st.toast(f"Review updated: {badge(result.get('status'))}", icon="✅")
                st.rerun()


def audit_history():
    st.markdown('<div class="section-title">Review audit history</div>', unsafe_allow_html=True)
    claims = load_claims(admin=True)
    if claims is None:
        return
    reviewed = [c for c in claims if c.get("review_status") != "not_submitted"]
    if not reviewed:
        st.info("No submitted or reviewed claims yet.")
        return
    all_records = []
    for claim in reviewed:
        records = api("GET", f"/cases/{claim['claim_id']}/audit", user_header=REVIEWER)
        if isinstance(records, list):
            all_records.extend(records)
    st.metric("Audit entries", len(all_records))
    if not all_records:
        st.info("No completed review decisions recorded yet.")
        return
    claim_options = ["All"] + sorted({str(r.get("claim_id")) for r in all_records})
    selected = st.selectbox("Filter by claim", claim_options)
    visible = [r for r in all_records if selected == "All" or str(r.get("claim_id")) == selected]
    visible.sort(key=lambda r: str(r.get("created_at") or ""), reverse=True)
    for r in visible:
        with st.container(border=True):
            a, b = st.columns([2, 1])
            with a:
                st.markdown(f"**{esc(r.get('claim_id'))}** · {esc(r.get('created_at') or '')}")
                st.caption(f"Reviewer: {r.get('reviewer_id') or 'N/A'}")
            with b:
                st.markdown(status_pill(r.get("decision")), unsafe_allow_html=True)
            st.write(f"**Status change:** {badge(r.get('old_status'))} → {badge(r.get('new_status'))}")
            st.write("**Reason:**", r.get("reason") or "Not provided")


with st.sidebar:
    st.markdown('<div class="brand">🛡️ Northstar</div><div class="brand-sub">KNOWLEDGEHUB · MOTOR CLAIMS</div>', unsafe_allow_html=True)
    st.divider()
    role = st.radio("Workspace", ["Claims Officer", "Claims Reviewer"], key="role")
    st.divider()
    screens = ["📊 My Claims", "➕ Create Claim", "🤖 AI Assistant"] if role == "Claims Officer" else ["📊 All Claims", "🕒 Pending Reviews", "📜 Audit History", "🤖 AI Assistant"]
    screen = st.radio("Navigation", screens, label_visibility="collapsed")
    st.divider()
    st.caption(f"Demo identity: {OFFICER if role == 'Claims Officer' else REVIEWER}")
    st.caption("⚠️ Demo role switch only. Authentication and authorization must be enforced by the backend.")

name = screen.split(" ", 1)[1]
subtitle = {"My Claims": "Track your submitted claims and assessment results", "All Claims": "Review claim activity across the workspace", "Create Claim": "Register an incident in a few steps", "Pending Reviews": "Make and record human review decisions", "Audit History": "Trace decisions and review changes", "AI Assistant": "Your policy and claims knowledge companion"}[name]
st.markdown(f'<div class="hero"><div class="eyebrow">{esc(role)} workspace</div><h1>{esc(name)}</h1><p>{esc(subtitle)}</p></div>', unsafe_allow_html=True)

if name in ("My Claims", "All Claims"):
    claim_list(admin=name == "All Claims")
elif name == "Create Claim":
    create_claim()
elif name == "AI Assistant":
    chat_screen()
elif name == "Pending Reviews":
    pending_reviews()
elif name == "Audit History":
    audit_history()
