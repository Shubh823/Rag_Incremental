"""Northstar KnowledgeHub. Start FastAPI, then streamlit run src/frontend/app.py."""

import html
from datetime import date, datetime

import requests
import pandas as pd
import streamlit as st


# ==================================================
# Application Configuration
# ==================================================

API = "http://127.0.0.1:8000"

OFFICER = "user_01"
REVIEWER = "reviewer_01"

st.set_page_config(
    page_title="Northstar KnowledgeHub",
    page_icon="🛡️",
    layout="wide"
)


# ==================================================
# Custom CSS
# ==================================================

st.markdown("""
<style>

:root {
    --ink: #172b48;
    --muted: #64748b;
    --line: #e3eaf3;
    --accent: #2563eb;
}

.stApp {
    background: #f6f8fc;
    color: var(--ink);
}

.block-container {
    max-width: 1320px;
    padding-top: 1.6rem;
    padding-bottom: 3rem;
}

h1, h2, h3 {
    color: #183253 !important;
    letter-spacing: -.025em;
}

/* Sidebar */

section[data-testid="stSidebar"] {
    background: #142743;
}

section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
    color: #e6effc;
}

section[data-testid="stSidebar"] hr {
    border-color: #39516d;
}

section[data-testid="stSidebar"] [role="radiogroup"] label {
    border-radius: 8px;
    padding: 3px 6px;
}

section[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: #284364;
}

/* Metrics */

[data-testid="stMetric"] {
    background: white;
    border: 1px solid var(--line);
    padding: 17px;
    border-radius: 14px;
}

[data-testid="stMetricValue"] {
    color: #193b64;
    font-weight: 750;
}

/* Containers */

[data-testid="stVerticalBlockBorderWrapper"] > div {
    border-radius: 14px !important;
    border-color: var(--line) !important;
}

/* Buttons */

.stButton button,
.stFormSubmitButton button {
    border-radius: 9px;
    font-weight: 650;
    min-height: 40px;

    transition:
        background-color .2s ease,
        box-shadow .2s ease,
        transform .2s ease;
}

.stButton button:hover,
.stFormSubmitButton button:hover {
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(37, 99, 235, .12);
}

.stButton button[kind="primary"],
.stFormSubmitButton button[kind="primary"] {
    background: #2563eb;
    color: white;
    border: 1px solid #2563eb;
}

/* Chat */

[data-testid="stChatMessage"] {
    background: white;
    border: 1px solid var(--line);
    border-radius: 12px;
}

[data-testid="stChatMessage"][aria-label*="assistant"] {
    background: #edf4ff;
}

/* Forms */

[data-testid="stForm"] {
    background: #fff;
    border: 1px solid var(--line);
    border-radius: 14px;
    padding: 18px;
}

/* Hero */

.hero {
    background: linear-gradient(110deg, #172f51, #245da3);
    padding: 25px 30px;
    border-radius: 16px;
    color: white;
    margin-bottom: 23px;
}

.hero h1 {
    color: white !important;
    margin: 6px 0;
    font-size: 1.85rem;
}

.hero p {
    color: #e0edff;
    margin: 0;
}

.hero small {
    color: #b6d8ff;
    text-transform: uppercase;
    letter-spacing: .1em;
    font-weight: 750;
}

/* Branding */

.brand {
    font-size: 23px;
    font-weight: 800;
    color: #fff;
}

.brand-sub {
    color: #b8c9e1;
    font-size: 12px;
}

/* Status badges */

.pill {
    display: inline-block;
    padding: 5px 10px;
    border-radius: 999px;
    font-weight: 750;
    font-size: 12px;
    border: 1px solid transparent;
}

.green {
    background: #def8eb;
    color: #08774c;
    border-color: #b6e9ce;
}

.amber {
    background: #fff0c9;
    color: #946000;
    border-color: #f3d68b;
}

.red {
    background: #ffe5e9;
    color: #b32539;
    border-color: #f5bec7;
}

.blue {
    background: #e6f0ff;
    color: #2259aa;
    border-color: #cbdcf9;
}

.gray {
    background: #eef1f5;
    color: #596b7d;
    border-color: #dce2ea;
}

/* Information cards */

.info-card {
    background: white;
    border: 1px solid var(--line);
    border-radius: 12px;
    padding: 14px 16px;
    margin: 5px 0 12px;
    min-height: 88px;
}

.info-card .caption {
    font-size: 12px;
    color: #687a92;
    font-weight: 700;
}

.info-card .value {
    font-size: 17px;
    font-weight: 750;
    margin-top: 8px;
    color: #19375c;
    overflow-wrap: anywhere;
}

/* Specialist headings */

.specialist-heading {
    padding: 12px 16px;
    background: #eaf2ff;
    border-left: 4px solid #2563eb;
    border-radius: 8px;
    margin: 12px 0;
    color: #183253;
    font-weight: 750;
}

/* Responsive layout */

@media(max-width:640px) {

    .hero {
        padding: 19px;
    }

    .hero h1 {
        font-size: 1.45rem;
    }

    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }
}

@media(prefers-reduced-motion: reduce) {

    .stButton button,
    .stFormSubmitButton button {
        transition: none;
        transform: none;
    }
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# Helper Functions
# ==================================================

def display_datetime(value):

    if not value:
        return "N/A"

    if isinstance(value, datetime):
        dt = value

    else:
        try:
            dt = datetime.fromisoformat(
                str(value).replace("Z", "+00:00")
            )

        except (ValueError, TypeError):
            return str(value).split(".")[0]

    return dt.strftime("%d %b %Y, %I:%M %p")


def escape(value):

    return html.escape(
        str(value if value is not None else "")
    )


def api(method, path, *, body=None, params=None, user_header=None, role=None):

    headers = {}

    if user_header:
        headers["user-id"] = user_header

    if role:
        headers["role"] = role

    try:

        response = requests.request(
            method,
            API + path,
            json=body,
            params=params,
            headers=headers,
            timeout=120
        )

        try:
            data = response.json()

        except ValueError:
            st.error(
                f"Unexpected API response ({response.status_code})"
            )
            return None

        if not response.ok:

            detail = (
                data.get("detail", data)
                if isinstance(data, dict)
                else data
            )

            st.error(
                f"API {response.status_code}: {detail}"
            )

            return None

        return data

    except requests.RequestException as exc:

        st.error(f"FastAPI unavailable: {exc}")

        return None


# ==================================================
# Status Labels
# ==================================================

LABELS = {

    "not_submitted": "Not submitted",
    "pending_human_review": "Pending review",

    "approved_for_next_step": "Approved",
    "approve": "Approved",
    "approved": "Approved",

    "needs_information": "Needs information",
    "needs_more_information": "Needs information",
    "request_more_information": "Needs information",

    "recommendation_overridden": "Overridden",
    "needs_review": "Needs review",

    "registered": "Registered",
    "closed": "Closed",
    "covered": "Covered",

    "not_covered": "Not covered",
    "rejected": "Rejected"
}


def badge(value):

    return LABELS.get(
        value,
        str(value or "Not available").replace("_", " ").title()
    )


def pill(value):

    if value in {
        "approve",
        "approved",
        "approved_for_next_step",
        "covered",
        "closed"
    }:
        color = "green"

    elif value in {
        "pending_human_review",
        "needs_review",
        "registered",
        "pending"
    }:
        color = "amber"

    elif value in {
        "needs_information",
        "needs_more_information",
        "request_more_information",
        "not_covered",
        "rejected"
    }:
        color = "red"

    elif value in {
        "not_submitted",
        "recommendation_overridden"
    }:
        color = "blue"

    else:
        color = "gray"

    return (
        f'<span class="pill {color}">'
        f'{escape(badge(value))}'
        f'</span>'
    )


def info_card(label, value, status=False):

    shown = pill(value) if status else escape(value)

    st.markdown(
        f"""
        <div class="info-card">
            <div class="caption">{escape(label)}</div>
            <div class="value">{shown}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def money(value):

    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return f"₹{value:,.2f}"

    return "Unavailable"


def evidence_list(items):

    if not items:
        st.caption("None recorded")
        return

    for item in items:

        st.markdown(
            f"- {str(item).replace('_', ' ')}"
        )


# ==================================================
# AI Specialist Findings
# ==================================================

def render_specialist_findings(report):

    policy = report.get("policy_specialist")
    evidence = report.get("evidence_specialist")

    if not policy and not evidence:
        return

    st.markdown("### 🤖 AI Specialist Analysis")

    st.caption(
        "Policy and Evidence Specialists independently analyze "
        "retrieved documents. Their findings support human review."
    )

    # ----------------------------------------------
    # Policy Specialist
    # ----------------------------------------------

    with st.expander(
        "📘 Policy Specialist Analysis",
        expanded=True
    ):

        if not isinstance(policy, dict):

            st.info(
                "Policy specialist findings are not available."
            )

        else:

            st.markdown("#### Policy Summary")

            st.info(
                policy.get("summary")
                or "No summary available."
            )

            st.markdown("#### Applicable Policy Clauses")

            evidence_list(
                policy.get("applicable_clauses")
            )

            st.markdown("#### Policy Exclusions")

            evidence_list(
                policy.get("exclusions")
            )

            st.markdown("#### Conflicts and Uncertainties")

            evidence_list(
                policy.get("conflicts")
            )

            st.markdown("#### Supporting Citations")

            evidence_list(
                policy.get("citations")
            )

    # ----------------------------------------------
    # Evidence Specialist
    # ----------------------------------------------

    with st.expander(
        "📋 Evidence Specialist Analysis",
        expanded=True
    ):

        if not isinstance(evidence, dict):

            st.info(
                "Evidence specialist findings are not available."
            )

        else:

            st.markdown("#### Required Evidence")

            evidence_list(
                evidence.get("required_evidence")
            )

            col1, col2 = st.columns(2)

            with col1:

                st.markdown("#### Evidence Present")

                evidence_list(
                    evidence.get("present_evidence")
                )

            with col2:

                st.markdown("#### Missing Evidence")

                evidence_list(
                    evidence.get("missing_evidence")
                )

            st.markdown("#### Conditional Evidence")

            evidence_list(
                evidence.get("conditional_evidence")
            )

            st.markdown("#### Recommended Next Step")

            st.info(
                evidence.get("next_step")
                or "No recommendation available."
            )

            st.markdown("#### Supporting Citations")

            evidence_list(
                evidence.get("citations")
            )

    st.caption(
        "AI specialist findings are advisory. "
        "Final claim decisions require human review."
    )


# ==================================================
# Preliminary Assessment Report
# ==================================================


def render_report(report):

    if not report:
        st.info("No preliminary assessment is available for this claim yet.")
        return

    st.subheader("Preliminary assessment")

    # ----------------------------------------------
    # Assessment summary
    # ----------------------------------------------

    a, b, c = st.columns(3)

    with a:
        info_card("Claim", report.get("claim_id") or "N/A")

    with b:
        info_card("Coverage", report.get("coverage_result"), status=True)

    estimate = report.get("estimate") or {}

    with c:
        info_card("Indicative repair cost", money(estimate.get("total_estimate")))

    st.markdown("**Incident summary**")
    st.write(report.get("summary") or "Not available")

    st.markdown("**Policy explanation**")
    st.write(report.get("policy_reason") or "Not available")

    # ----------------------------------------------
    # New Policy Details
    # ----------------------------------------------

    st.divider()
    st.markdown("### Policy Details")

    a, b = st.columns(2)

    with a:

        active = report.get("policy_active_on_date")

        if active is True:
            active_status = "Active"
        elif active is False:
            active_status = "Inactive"
        else:
            active_status = "Not available"

        info_card("Policy active on incident date", active_status)

    with b:
        info_card("Policy number", report.get("policy_number") or "N/A")

    with st.expander("📄 Policy rules and supporting documents"):

        st.markdown("**Applicable Rule IDs**")
        evidence_list(report.get("rule_ids"))

        st.markdown("**Source Document IDs**")
        evidence_list(report.get("source_document_ids"))

        st.markdown("**Rule Categories Checked**")
        evidence_list(report.get("exclusions_checked"))

    # ----------------------------------------------
    # Repair estimate
    # ----------------------------------------------

    st.divider()

    if estimate:

        with st.expander("💰 Repair estimate breakdown"):

            fields = [
                ("Parts", "parts_cost"),
                ("Labour", "labour_cost"),
                ("Subtotal", "subtotal"),
                ("Tax", "tax_amount"),
                ("Total", "total_estimate"),
            ]

            for title, key in fields:

                if isinstance(estimate.get(key), (int, float)):
                    st.write(f"**{title}:** {money(estimate[key])}")

            st.caption(
                estimate.get("calculation_note")
                or "Indicative estimate only, not a settlement."
            )

    # ----------------------------------------------
    # Recorded evidence
    # ----------------------------------------------

    st.markdown("### Evidence Overview")

    a, b = st.columns(2)

    with a:
        st.markdown("**Missing evidence recorded in claim**")
        evidence_list(report.get("missing_information"))

    with b:
        st.markdown("**Conditional evidence**")
        evidence_list(report.get("conditional_evidence"))

    # ----------------------------------------------
    # Multi-agent specialist analysis
    # ----------------------------------------------

    if report.get("policy_specialist") or report.get("evidence_specialist"):

        st.divider()
        render_specialist_findings(report)

    # ----------------------------------------------
    # Retrieved supporting documents
    # ----------------------------------------------

    passages = report.get("retrieved_evidence") or []

    if passages:

        st.divider()

        with st.expander(f"📚 Supporting evidence ({len(passages)} passages)"):

            for index, item in enumerate(passages, 1):

                if not isinstance(item, dict):
                    continue

                page = item.get("page")

                location = f" · Page {page + 1}" if isinstance(page, int) else ""

                document_id = item.get("document_id") or "Document"

                st.markdown(f"**{index}. {document_id}{location}**")

                st.caption(item.get("content") or "")

    # ----------------------------------------------
    # Human decision
    # ----------------------------------------------

    human = report.get("human_decision")

    if isinstance(human, dict):

        st.divider()
        st.markdown("### Human Review Decision")

        st.markdown(
            f"**Decision:** {pill(human.get('decision'))}", unsafe_allow_html=True
        )

        st.write("**Reason:**", human.get("reason") or "Not provided")

    st.divider()

    st.caption(
        "This is a preliminary assessment. "
        "AI specialist findings are advisory and do not represent "
        "final insurance claim approval, payout, or settlement."
    )


# ==================================================
# Assessment Panel
# ==================================================

def assessment_panel(claim_id, role, saved_report=None):

    key = f"assessment_{role}_{claim_id}"

    st.markdown("#### Preliminary claim assessment")

    st.caption(
        "Runs a fresh assessment using policy checks, "
        "evidence retrieval, and parallel AI specialists. "
        "It does not submit the claim for human review."
    )

    if st.button(
        "Run assessment",
        type="primary",
        key=f"assess_{role}_{claim_id}"
    ):

        with st.spinner(
            "Analyzing policy coverage and evidence with AI specialists..."
        ):

            result = api(
                "POST",
                f"/claims/{claim_id}/preliminary-assessment",
                role=role
            )

            if result is not None:

                if result.get("preliminary_report"):

                    st.session_state[key] = result[
                        "preliminary_report"
                    ]

                    st.success(
                        "Assessment generated successfully."
                    )

                else:

                    st.session_state.pop(key, None)

                    st.warning(
                        f"Workflow returned "
                        f"'{result.get('status', 'unknown')}' "
                        "without a preliminary report."
                    )

    report = st.session_state.get(key) or saved_report

    render_report(report)


# ==================================================
# Claim Details
# ==================================================

def render_claim_details(claim, *, officer=False):

    claim_id = claim["claim_id"]

    st.subheader(f"Claim {claim_id}")

    a, b, c = st.columns(3)

    with a:
        info_card(
            "Claim status",
            claim.get("claim_status"),
            status=True
        )

    with b:
        info_card(
            "Review status",
            claim.get("review_status"),
            status=True
        )

    with c:
        info_card(
            "Policy",
            claim.get("policy_number") or "N/A"
        )

    incident, assessment, review = st.tabs([
        "📋 Incident",
        "🧾 Assessment",
        "✅ Human review"
    ])

    # ----------------------------------------------
    # Incident tab
    # ----------------------------------------------

    with incident:

        st.write(
            "**Description:**",
            claim.get("reported_description") or "Not available"
        )

        st.write(
            "**Date:**",
            claim.get("incident_date") or "N/A"
        )

        st.write(
            "**Vehicle:**",
            claim.get("vehicle_type") or "N/A"
        )

        st.write(
            "**Damage:**",
            str(claim.get("damage_type") or "N/A").replace("_", " ")
        )

        st.write(
            "**Severity:**",
            claim.get("severity") or "N/A"
        )

        st.write(
            "**Reported amount:**",
            money(claim.get("estimated_damage_amount"))
        )

        a, b = st.columns(2)

        with a:

            st.markdown("**Evidence present**")

            evidence_list(
                claim.get("evidence_present")
            )

        with b:

            st.markdown("**Evidence missing**")

            evidence_list(
                claim.get("evidence_missing")
            )

    # ----------------------------------------------
    # Assessment tab
    # ----------------------------------------------

    with assessment:

        assessment_panel(
            claim_id,
            "claims_officer" if officer else "claims_reviewer",
            claim.get("preliminary_report")
        )

    # ----------------------------------------------
    # Human review tab
    # ----------------------------------------------

    with review:

        st.write(
            "**Review ID:**",
            claim.get("review_id") or "Not assigned"
        )

        if claim.get("reviewer_decision"):

            st.markdown(
                f"**Decision:** "
                f"{pill(claim.get('reviewer_decision'))}",
                unsafe_allow_html=True
            )

            st.write(
                "**Reason:**",
                claim.get("reviewer_reason") or "Not provided"
            )

        elif claim.get("review_status") == "pending_human_review":

            st.info(
                "Awaiting a human reviewer decision."
            )

        else:

            st.info(
                "No reviewer decision recorded yet."
            )

        if officer and claim.get("review_status") == "not_submitted":

            st.caption(
                "Submitting for human review starts a separate "
                "workflow and creates a reviewer task."
            )

            if st.button(
                "Submit for human review",
                type="primary",
                key=f"submit_{claim_id}"
            ):

                result = api(
                    "POST",
                    f"/claims/{claim_id}/submit-for-review",
                    user_header="officer_01"
                )

                if result:

                    st.toast(
                        f"Review submitted: {result.get('review_id')}",
                        icon="✅"
                    )

                    st.rerun()


# ==================================================
# Claims Dashboard
# ==================================================

def claim_list(admin=False):

    user_id = REVIEWER if admin else OFFICER

    claims = api(
        "GET",
        "/claims",
        params={"user_id": user_id}
    )

    if claims is None:
        return

    pending = sum(
        c.get("review_status") in {
            "pending_human_review",
            "needs_review"
        }
        for c in claims
    )

    approved = sum(
        c.get("reviewer_decision") == "approve"
        for c in claims
    )

    needs_info = sum(
        c.get("reviewer_decision") == "request_more_information"
        for c in claims
    )

    labels = [
        "Total claims",
        "Pending review",
        "Approved",
        "Needs information"
    ]

    values = [
        len(claims),
        pending,
        approved,
        needs_info
    ]

    for col, label, value in zip(
        st.columns(4),
        labels,
        values
    ):

        with col:
            st.metric(label, value)

    if not claims:

        st.info("No claims found.")
        return

    st.subheader("Claim explorer")

    a, b = st.columns([2, 1])

    with a:

        search = st.text_input(
            "Search claims",
            placeholder="Claim ID, policy or damage",
            key=f"search_{admin}"
        ).strip().lower()

    with b:

        options = ["All"] + sorted({
            c.get("review_status") or "not_submitted"
            for c in claims
        })

        selected = st.selectbox(
            "Review status",
            options,
            format_func=lambda s: (
                "All" if s == "All" else badge(s)
            ),
            key=f"filter_{admin}"
        )

    visible = [
        c for c in claims
        if (
            selected == "All"
            or c.get("review_status") == selected
        )
        and (
            not search
            or any(
                search in str(c.get(k) or "").lower()
                for k in (
                    "claim_id",
                    "policy_number",
                    "damage_type"
                )
            )
        )
    ]

    st.caption(
        f"Showing {len(visible)} of {len(claims)} claims"
    )

    if not visible:

        st.info(
            "No claims match your search or filters."
        )
        return

    rows = [
        {
            "Claim ID": c.get("claim_id"),
            "Policy": c.get("policy_number") or "N/A",
            "Damage": str(
                c.get("damage_type") or "N/A"
            ).replace("_", " ").title(),
            "Claim status": badge(c.get("claim_status")),
            "Review status": badge(c.get("review_status"))
        }
        for c in visible
    ]

    frame = pd.DataFrame(rows)

    def highlight_status(column):

        colors = {
            "Approved": "background-color:#def8eb;color:#08774c",
            "Pending Review": "background-color:#fff0c9;color:#946000",
            "Needs Review": "background-color:#fff0c9;color:#946000",
            "Registered": "background-color:#fff0c9;color:#946000",
            "Needs Information": "background-color:#ffe5e9;color:#b32539",
            "Not Submitted": "background-color:#e6f0ff;color:#2259aa"
        }

        return [
            colors.get(str(v), "")
            for v in column
        ]

    styled = frame.style.apply(
        highlight_status,
        subset=[
            "Claim status",
            "Review status"
        ]
    )

    st.dataframe(
        styled,
        hide_index=True,
        width="stretch",
        height=min(470, 48 + 36 * len(rows))
    )

    st.caption(
        "Select a claim below to view its incident, "
        "assessment and review details."
    )

    ids = [
        c["claim_id"]
        for c in visible
    ]

    selection_key = f"selected_{admin}"

    options = [None] + ids

    current_selection = st.session_state.get(
        selection_key
    )

    index = (
        options.index(current_selection)
        if current_selection in ids
        else 0
    )

    chosen = st.selectbox(
        "Open claim details",
        options,
        index=index,
        format_func=lambda x: (
            "Choose a claim..." if x is None else x
        ),
        key=f"claim_table_select_{admin}"
    )

    st.session_state[selection_key] = chosen

    if chosen:

        st.divider()

        detail = api(
            "GET",
            f"/claims/{chosen}",
            params={"user_id": user_id}
        )

        if detail:

            with st.container(border=True):

                render_claim_details(
                    detail,
                    officer=not admin
                )


# ==================================================
# Claim Registration
# ==================================================

def create_claim():

    st.subheader("Register a new claim")

    st.caption(
        "Claim registration and assessment are separate steps."
    )

    if st.session_state.get("claim_created_notice"):

        st.success(
            f"Claim "
            f"{st.session_state.pop('claim_created_notice')} "
            "created. Open My Claims to generate an "
            "assessment or submit for review."
        )

    form_version = st.session_state.get(
        "claim_form_version",
        0
    )

    with st.form(
        f"create_claim_form_{form_version}",
        clear_on_submit=False
    ):

        st.markdown("#### 01 · Policy & incident")

        a, b, c = st.columns(3)

        with a:

            claim_id = st.text_input(
                "Claim ID *",
                placeholder="CLM-2002"
            )

        with b:

            policy = st.selectbox(
                "Policy",
                [
                    f"POLICY-{n}"
                    for n in range(5001, 5011)
                ]
            )

        with c:

            incident_date = st.date_input(
                "Incident date",
                max_value=date.today()
            )

        st.caption(
            "Choose a policy number that exists "
            "in your policies.json dataset."
        )

        st.markdown("#### 02 · Damage")

        a, b, c = st.columns(3)

        with a:

            vehicle = st.selectbox(
                "Vehicle type",
                ["hatchback", "sedan", "SUV"]
            )

        with b:

            damage = st.selectbox(
                "Damage type",
                [
                    "front_bumper",
                    "rear_bumper",
                    "windscreen",
                    "rear_door",
                    "side_mirror",
                    "front_fender",
                    "engine_failure",
                    "theft",
                    "fire_damage"
                ],
                format_func=lambda x: (
                    x.replace("_", " ").title()
                )
            )

        with c:

            severity = st.selectbox(
                "Severity",
                [
                    "minor",
                    "moderate",
                    "major"
                ]
            )

        amount = st.number_input(
            "Reported damage amount (₹)",
            min_value=0,
            step=1000
        )

        description = st.text_area(
            "Incident description *"
        )

        st.markdown("#### 03 · Evidence")

        a, b = st.columns(2)

        with a:

            present = st.text_input(
                "Evidence present (comma-separated)"
            )

        with b:

            missing = st.text_input(
                "Evidence missing (comma-separated)"
            )

        if st.form_submit_button(
            "Create claim",
            type="primary"
        ):

            if not claim_id.strip() or not description.strip():

                st.warning(
                    "Claim ID and description are required."
                )

            else:

                body = {
                    "claim_id": claim_id.strip().upper(),
                    "user_id": OFFICER,
                    "policy_number": policy,
                    "incident_date": incident_date.isoformat(),
                    "vehicle_type": vehicle,
                    "damage_type": damage,
                    "severity": severity,
                    "reported_description": description.strip(),
                    "estimated_damage_amount": int(amount),
                    "evidence_present": [
                        x.strip()
                        for x in present.split(",")
                        if x.strip()
                    ],
                    "evidence_missing": [
                        x.strip()
                        for x in missing.split(",")
                        if x.strip()
                    ]
                }

                result = api(
                    "POST",
                    "/claims",
                    body=body
                )

                if result:

                    st.session_state[
                        "claim_created_notice"
                    ] = result.get(
                        "claim_id",
                        body["claim_id"]
                    )

                    st.session_state[
                        "claim_form_version"
                    ] = form_version + 1

                    st.rerun()


# ==================================================
# Gemini AI Assistant
# ==================================================

def chat_screen():

    user_id = (
        OFFICER
        if st.session_state.role == "Claims Officer"
        else REVIEWER
    )

    st.subheader("Gemini AI Assistant")

    st.caption(
        "Ask about policies, procedures and claim information."
    )

    chats = api(
        "GET",
        f"/users/{user_id}/chats"
    )

    if chats is None:
        return

    with st.expander(
        "➕ New conversation",
        expanded=not bool(chats)
    ):

        with st.form(
            "new_chat",
            clear_on_submit=True
        ):

            title = st.text_input(
                "Title",
                placeholder="Motor insurance questions"
            )

            if st.form_submit_button(
                "Create conversation",
                type="primary"
            ):

                created = api(
                    "POST",
                    "/chats",
                    body={
                        "user_id": user_id,
                        "title": title.strip() or "New chat"
                    }
                )

                if created:

                    st.session_state[
                        f"active_chat_{user_id}"
                    ] = created["chat_id"]

                    st.rerun()

    if not chats:

        st.info(
            "Create a conversation to begin."
        )
        return

    ids = [
        c["chat_id"]
        for c in chats
    ]

    key = f"active_chat_{user_id}"

    if st.session_state.get(key) not in ids:
        st.session_state[key] = ids[-1]

    chosen = st.selectbox(
        "Conversation",
        ids,
        index=ids.index(st.session_state[key]),
        format_func=lambda i: next(
            (
                c.get("title") or str(i)
                for c in chats
                if c["chat_id"] == i
            ),
            str(i)
        ),
        key=f"chat_select_{user_id}"
    )

    st.session_state[key] = chosen

    history = api(
        "GET",
        f"/chats/{chosen}",
        params={"user_id": user_id}
    )

    if history is None:
        return

    for msg in history.get("messages", []):

        with st.chat_message(
            "user"
            if msg.get("role") == "user"
            else "assistant"
        ):

            st.markdown(
                msg.get("content", "")
            )

    question = st.chat_input(
        "Ask KnowledgeHub...",
        key=f"input_{user_id}"
    )

    if question and question.strip():

        with st.spinner("Preparing answer..."):

            role = (
                "claims_officer"
                if st.session_state.role == "Claims Officer"
                else "claims_reviewer"
            )

            result = api(
                "POST",
                "/assistant/query",
                body={
                    "question": question.strip(),
                    "user_id": user_id,
                    "chat_id": chosen,
                    "role": role
                }
            )

            if result:
                st.rerun()


# ==================================================
# Pending Human Reviews
# ==================================================

def pending_reviews():

    st.subheader("Human review queue")

    reviews = api(
        "GET",
        "/reviews/pending",
        user_header=REVIEWER
    )

    if reviews is None:
        return

    st.metric(
        "Awaiting reviewer decision",
        len(reviews)
    )

    if not reviews:

        st.success("No pending reviews.")
        return

    rows = [
        {
            "Review ID": r.get("review_id"),
            "Claim ID": r.get("claim_id"),
            "Created": display_datetime(
                r.get("created_at")
            ),
            "Status": "Pending review"
        }
        for r in reviews
    ]

    st.dataframe(
        pd.DataFrame(rows),
        hide_index=True,
        width="stretch"
    )

    st.caption(
        "Choose a review to inspect the assessment "
        "and record a decision."
    )

    review_id = st.selectbox(
        "Select review",
        [r["review_id"] for r in reviews],
        format_func=lambda i: (
            f"{next((r['claim_id'] for r in reviews if r['review_id'] == i), '')} · {i}"
        )
    )

    detail = api(
        "GET",
        f"/reviews/{review_id}",
        user_header=REVIEWER
    )

    if not detail:
        return

    st.write(
        "**Claim:**",
        detail.get("claim_id")
    )

    # Existing LangGraph checkpoint assessment
    if detail.get("preliminary_report"):

        render_report(
            detail["preliminary_report"]
        )

    else:

        st.warning(
            "This review checkpoint has no preliminary report."
        )

    with st.form(
        f"review_form_{review_id}"
    ):

        decision = st.radio(
            "Decision",
            [
                "approve",
                "request_more_information"
            ],
            format_func=lambda x: (
                "✅ Approve"
                if x == "approve"
                else "📩 Request more information"
            ),
            horizontal=True
        )

        reason = st.text_area(
            "Reason"
        )

        if st.form_submit_button(
            "Submit decision",
            type="primary"
        ):

            result = api(
                "POST",
                f"/reviews/{review_id}/decision",
                user_header=REVIEWER,
                body={
                    "decision": decision,
                    "reason": reason.strip(),
                    "new_recommendation": None
                }
            )

            if result:

                st.toast(
                    f"Review updated: "
                    f"{badge(result.get('status'))}",
                    icon="✅"
                )

                st.rerun()


# ==================================================
# Audit History
# ==================================================

def audit_history():

    st.subheader("Review audit history")

    claims = api(
        "GET",
        "/claims",
        params={"user_id": REVIEWER}
    )

    if claims is None:
        return

    records = []

    for claim in claims:

        if claim.get("review_id"):

            entries = api(
                "GET",
                f"/cases/{claim['claim_id']}/audit",
                user_header=REVIEWER
            )

            if isinstance(entries, list):
                records.extend(entries)

    st.metric(
        "Audit entries",
        len(records)
    )

    if not records:

        st.info(
            "No completed decisions recorded."
        )
        return

    selected = st.selectbox(
        "Filter by claim",
        ["All"] + sorted({
            str(r.get("claim_id"))
            for r in records
        })
    )

    visible = [
        r for r in records
        if (
            selected == "All"
            or str(r.get("claim_id")) == selected
        )
    ]

    visible.sort(
        key=lambda r: str(
            r.get("created_at") or ""
        ),
        reverse=True
    )

    if not visible:

        st.info(
            "No audit entries match this filter."
        )
        return

    audit_rows = [
        {
            "Claim ID": r.get("claim_id"),
            "Decision": badge(
                r.get("decision")
            ),
            "Previous status": badge(
                r.get("old_status")
            ),
            "New status": badge(
                r.get("new_status")
            ),
            "Reviewer": r.get("reviewer_id") or "N/A",
            "Date / time": display_datetime(
                r.get("created_at")
            )
        }
        for r in visible
    ]

    st.dataframe(
        pd.DataFrame(audit_rows),
        hide_index=True,
        width="stretch"
    )

    st.caption(
        "Select an entry to see the recorded reason."
    )

    options = list(
        range(len(visible))
    )

    selected_entry = st.selectbox(
        "Audit entry",
        options,
        format_func=lambda i: (
            f"{visible[i].get('claim_id')} · "
            f"{badge(visible[i].get('decision'))} · "
            f"{display_datetime(visible[i].get('created_at'))}"
        )
    )

    record = visible[selected_entry]

    with st.container(border=True):

        st.markdown(
            f"**Claim:** {escape(record.get('claim_id'))}"
        )

        st.markdown(
            f"**Decision:** {pill(record.get('decision'))}",
            unsafe_allow_html=True
        )

        st.write(
            f"**Status change:** "
            f"{badge(record.get('old_status'))} → "
            f"{badge(record.get('new_status'))}"
        )

        st.write(
            "**Reviewer:**",
            record.get("reviewer_id") or "N/A"
        )

        st.write(
            "**Reason:**",
            record.get("reason") or "Not provided"
        )


# ==================================================
# Sidebar Navigation
# ==================================================

with st.sidebar:

    st.markdown(
        """
        <div class="brand">🛡️ Northstar</div>
        <div class="brand-sub">
            KNOWLEDGEHUB · MOTOR CLAIMS
        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    role = st.radio(
        "Workspace",
        [
            "Claims Officer",
            "Claims Reviewer"
        ],
        key="role"
    )

    st.divider()

    if role == "Claims Officer":

        screens = [
            "📊 My Claims",
            "➕ Create Claim",
            "🤖 AI Assistant"
        ]

    else:

        screens = [
            "📊 All Claims",
            "🕒 Pending Reviews",
            "📜 Audit History",
            "🤖 AI Assistant"
        ]

    screen = st.radio(
        "Navigate",
        screens,
        label_visibility="collapsed"
    )

    st.divider()

    st.caption(
        f"Demo user: "
        f"{OFFICER if role == 'Claims Officer' else REVIEWER}"
    )

    st.caption(
        "Demo role switch only; "
        "no verified authentication or authorization."
    )


# ==================================================
# Main Page
# ==================================================

name = screen.split(" ", 1)[1]

subtitle = {

    "My Claims":
        "Track your claims and generate assessments",

    "All Claims":
        "Review claim activity across the workspace",

    "Create Claim":
        "Register a motor incident",

    "Pending Reviews":
        "Make and record human decisions",

    "Audit History":
        "Trace review decisions",

    "AI Assistant":
        "Your policy and claims knowledge companion"

}[name]


st.markdown(
    f"""
    <div class="hero">
        <small>{escape(role)} workspace</small>
        <h1>{escape(name)}</h1>
        <p>{escape(subtitle)}</p>
    </div>
    """,
    unsafe_allow_html=True
)


# ==================================================
# Page Routing
# ==================================================

if name in {
    "My Claims",
    "All Claims"
}:

    claim_list(
        admin=name == "All Claims"
    )

elif name == "Create Claim":

    create_claim()

elif name == "AI Assistant":

    chat_screen()

elif name == "Pending Reviews":

    pending_reviews()

elif name == "Audit History":

    audit_history()
