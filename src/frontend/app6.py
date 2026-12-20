"""
Northstar KnowledgeHub
Motor Insurance Claims Management Platform

Start FastAPI first, then run:
streamlit run src/frontend/app.py
"""

import html
from datetime import date, datetime

import pandas as pd
import requests
import streamlit as st

# ==================================================
# APPLICATION CONFIGURATION
# ==================================================

API = "http://127.0.0.1:8000"

OFFICER = "user_01"
REVIEWER = "reviewer_01"

st.set_page_config(
    page_title="Northstar KnowledgeHub",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ==================================================
# CUSTOM CSS
# ==================================================

st.markdown(
    """
<style>

/* ================================================
   GLOBAL THEME
================================================ */

:root {
    --primary: #2563eb;
    --primary-dark: #1d4ed8;
    --navy: #101e35;
    --navy-light: #1b3050;
    --background: #f4f7fc;
    --surface: #ffffff;
    --text: #172b4d;
    --muted: #64748b;
    --border: #e2e8f0;
    --success: #059669;
    --warning: #d97706;
    --danger: #dc2626;
}

.stApp {
    background: var(--background);
    color: var(--text);
}

.block-container {
    max-width: 1450px;
    padding-top: 1.5rem;
    padding-bottom: 4rem;
}

h1, h2, h3 {
    color: var(--text) !important;
    letter-spacing: -0.025em;
}

h2 {
    font-weight: 750 !important;
}

h3 {
    font-weight: 700 !important;
}

[data-testid="stCaptionContainer"] {
    color: var(--muted);
}

/* ================================================
   SIDEBAR
================================================ */

section[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #101e35 0%,
        #172b49 100%
    );
}

section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
    color: #dbe7f8;
}

section[data-testid="stSidebar"] hr {
    border-color: #354963;
}

section[data-testid="stSidebar"] [role="radiogroup"] label {
    border-radius: 10px;
    padding: 9px 12px;
    margin-bottom: 4px;
    transition: background 0.2s;
}

section[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: #263d5c;
}

section[data-testid="stSidebar"] [role="radiogroup"]
label:has(input:checked) {
    background: #294b78;
}

section[data-testid="stSidebar"] [role="radiogroup"] label p {
    color: #f1f5ff;
    font-weight: 550;
}

.brand {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 7px;
}

.brand-icon {
    width: 44px;
    height: 44px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #2563eb;
    border-radius: 13px;
    font-size: 23px;
}

.brand-name {
    font-size: 24px;
    font-weight: 800;
    color: white;
    letter-spacing: -0.5px;
}

.brand-subtitle {
    color: #9fb4d0;
    font-size: 11px;
    letter-spacing: 1.5px;
    margin-top: 4px;
}

.sidebar-section {
    color: #93a9c5;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1.4px;
    margin: 18px 0 10px;
}

.sidebar-user {
    background: #213958;
    border: 1px solid #344d6e;
    padding: 14px;
    border-radius: 12px;
    margin-top: 12px;
}

.sidebar-user-title {
    color: #f8fafc;
    font-size: 13px;
    font-weight: 700;
}

.sidebar-user-sub {
    color: #a9bed8;
    font-size: 12px;
    margin-top: 5px;
}

/* ================================================
   HERO SECTION
================================================ */

.hero {
    background: linear-gradient(
        115deg,
        #142743 0%,
        #1c467a 55%,
        #2563a8 100%
    );
    border-radius: 20px;
    padding: 30px 34px;
    margin-bottom: 28px;
    color: white;
    position: relative;
    overflow: hidden;
    box-shadow: 0 12px 28px rgba(21, 47, 85, 0.12);
}

.hero::after {
    content: "";
    position: absolute;
    width: 230px;
    height: 230px;
    right: -70px;
    top: -110px;
    border: 45px solid rgba(255,255,255,0.045);
    border-radius: 50%;
    pointer-events: none;
}

.hero-label {
    color: #a9d1ff;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1.8px;
    text-transform: uppercase;
}

.hero h1 {
    color: white !important;
    font-size: 32px;
    font-weight: 800;
    margin: 10px 0;
}

.hero p {
    color: #d5e6fa;
    font-size: 14px;
    margin: 0;
    max-width: 650px;
}

/* ================================================
   SECTION HEADINGS
================================================ */

.section-header {
    margin-top: 20px;
    margin-bottom: 18px;
}

.section-title {
    font-size: 21px;
    font-weight: 800;
    color: #193456;
}

.section-subtitle {
    color: #718096;
    font-size: 13px;
    margin-top: 5px;
}

.section-divider {
    height: 1px;
    background: #e2e8f0;
    margin: 24px 0;
}

/* ================================================
   METRIC CARDS
================================================ */

[data-testid="stMetric"] {
    background: white;
    border: 1px solid #e2e8f0;
    border-radius: 16px;
    padding: 20px;
    box-shadow: 0 4px 16px rgba(30, 58, 95, 0.035);
}

[data-testid="stMetricLabel"] {
    color: #64748b;
    font-weight: 650;
}

[data-testid="stMetricValue"] {
    color: #183b68;
    font-weight: 800;
    font-size: 29px;
}

/* ================================================
   BUTTONS
================================================ */

.stButton button,
.stFormSubmitButton button {
    border-radius: 10px;
    font-weight: 650;
    min-height: 42px;
    transition: all 0.2s ease;
}

.stButton button:hover,
.stFormSubmitButton button:hover {
    transform: translateY(-1px);
    box-shadow: 0 5px 15px rgba(37,99,235,0.12);
}

.stButton button[kind="primary"],
.stFormSubmitButton button[kind="primary"] {
    background: #2563eb;
    border: 1px solid #2563eb;
    color: white;
}

.stButton button[kind="primary"]:hover,
.stFormSubmitButton button[kind="primary"]:hover {
    background: #1d4ed8;
}

/* ================================================
   INPUTS AND FORMS
================================================ */

[data-testid="stForm"] {
    background: white;
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 24px;
}

[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stNumberInput"] input {
    border-radius: 9px;
}

[data-testid="stVerticalBlockBorderWrapper"] > div {
    border-radius: 16px !important;
    border-color: var(--border) !important;
}

/* ================================================
   STATUS BADGES
================================================ */

.pill {
    display: inline-block;
    padding: 6px 12px;
    border-radius: 30px;
    font-size: 12px;
    font-weight: 750;
    border: 1px solid transparent;
}

.green {
    background: #dcfce7;
    color: #166534;
    border-color: #bbf7d0;
}

.amber {
    background: #fef3c7;
    color: #92400e;
    border-color: #fde68a;
}

.red {
    background: #fee2e2;
    color: #991b1b;
    border-color: #fecaca;
}

.blue {
    background: #dbeafe;
    color: #1d4ed8;
    border-color: #bfdbfe;
}

.gray {
    background: #f1f5f9;
    color: #475569;
    border-color: #e2e8f0;
}

/* ================================================
   INFORMATION CARDS
================================================ */

.info-card {
    background: white;
    border: 1px solid #e2e8f0;
    border-radius: 14px;
    padding: 18px 20px;
    margin-bottom: 14px;
    min-height: 100px;
    box-shadow: 0 3px 12px rgba(30,58,95,0.025);
}

.info-card .caption {
    font-size: 12px;
    color: #718096;
    font-weight: 650;
}

.info-card .value {
    font-size: 17px;
    font-weight: 800;
    color: #193b64;
    margin-top: 10px;
    overflow-wrap: anywhere;
}

/* ================================================
   ASSESSMENT CARDS
================================================ */

.assessment-banner {
    background: #eff6ff;
    border: 1px solid #bfdbfe;
    border-left: 5px solid #2563eb;
    padding: 18px;
    border-radius: 12px;
    margin: 16px 0;
}

.assessment-banner-title {
    color: #1e40af;
    font-size: 14px;
    font-weight: 800;
    margin-bottom: 5px;
}

.assessment-banner-text {
    color: #475569;
    font-size: 13px;
}

.specialist-card {
    background: #f8fbff;
    border: 1px solid #dbeafe;
    padding: 16px;
    border-radius: 12px;
    margin-bottom: 15px;
}

/* ================================================
   CHAT INTERFACE
================================================ */

[data-testid="stChatMessage"] {
    border-radius: 14px;
    border: 1px solid #e2e8f0;
    background: white;
    padding: 12px;
    margin-bottom: 10px;
}

[data-testid="stChatMessage"][aria-label*="assistant"] {
    background: #eef5ff;
    border-color: #d6e7ff;
}

[data-testid="stChatInput"] {
    border-radius: 12px;
}

.chat-welcome {
    text-align: center;
    background: white;
    border: 1px solid #e2e8f0;
    border-radius: 18px;
    padding: 35px 20px;
    margin: 20px 0;
}

.chat-welcome-icon {
    font-size: 42px;
    margin-bottom: 12px;
}

.chat-welcome-title {
    font-size: 23px;
    font-weight: 800;
    color: #193b64;
}

.chat-welcome-text {
    color: #64748b;
    font-size: 14px;
    margin-top: 8px;
}

/* ================================================
   TABLES AND TABS
================================================ */

[data-testid="stDataFrame"] {
    border-radius: 12px;
    overflow: hidden;
}

button[data-baseweb="tab"] {
    font-weight: 650;
}

button[data-baseweb="tab"][aria-selected="true"] {
    color: #2563eb;
}

/* ================================================
   FOOTER
================================================ */

.app-footer {
    text-align: center;
    color: #94a3b8;
    font-size: 12px;
    padding-top: 35px;
    padding-bottom: 10px;
}

/* ================================================
   RESPONSIVE DESIGN
================================================ */

@media (max-width: 768px) {
    .hero {
        padding: 22px;
    }

    .hero h1 {
        font-size: 25px;
    }

    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }

    .info-card {
        min-height: auto;
    }
}

@media (prefers-reduced-motion: reduce) {
    .stButton button,
    .stFormSubmitButton button {
        transition: none;
    }

    .stButton button:hover,
    .stFormSubmitButton button:hover {
        transform: none;
    }
}

</style>
""",
    unsafe_allow_html=True,
)


# ==================================================
# HELPER FUNCTIONS
# ==================================================


def escape(value):
    return html.escape(str(value if value is not None else ""))


def display_datetime(value):
    if not value:
        return "N/A"

    if isinstance(value, datetime):
        dt = value
    else:
        try:
            dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        except (ValueError, TypeError):
            return str(value).split(".")[0]

    return dt.strftime("%d %b %Y, %I:%M %p")


def money(value):
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return f"₹{value:,.2f}"

    return "Unavailable"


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
            timeout=120,
        )

        try:
            data = response.json()
        except ValueError:
            st.error(f"Unexpected API response ({response.status_code})")
            return None

        if not response.ok:
            detail = data.get("detail", data) if isinstance(data, dict) else data

            st.error(f"API {response.status_code}: {detail}")
            return None

        return data

    except requests.RequestException as exc:
        st.error(f"FastAPI unavailable: {exc}")
        return None


# ==================================================
# STATUS MANAGEMENT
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
    "rejected": "Rejected",
}


def badge(value):
    return LABELS.get(
        value,
        str(value or "Not available").replace("_", " ").title(),
    )


def pill(value):
    if value in {
        "approve",
        "approved",
        "approved_for_next_step",
        "covered",
        "closed",
    }:
        color = "green"

    elif value in {
        "pending_human_review",
        "needs_review",
        "registered",
        "pending",
    }:
        color = "amber"

    elif value in {
        "needs_information",
        "needs_more_information",
        "request_more_information",
        "not_covered",
        "rejected",
    }:
        color = "red"

    elif value in {
        "not_submitted",
        "recommendation_overridden",
    }:
        color = "blue"

    else:
        color = "gray"

    return f'<span class="pill {color}">' f"{escape(badge(value))}" f"</span>"


def info_card(label, value, status=False):
    shown = pill(value) if status else escape(value)

    st.markdown(
        f"""
        <div class="info-card">
            <div class="caption">{escape(label)}</div>
            <div class="value">{shown}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section_header(title, subtitle=None):
    subtitle_html = ""

    if subtitle:
        subtitle_html = (
            f'<div class="section-subtitle">' f"{escape(subtitle)}" f"</div>"
        )

    st.markdown(
        f"""
        <div class="section-header">
            <div class="section-title">{escape(title)}</div>
            {subtitle_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def evidence_list(items):
    if not items:
        st.caption("None recorded")
        return

    if isinstance(items, str):
        items = [items]

    for item in items:
        st.markdown(f"- {str(item).replace('_', ' ')}")


# ==================================================
# AI SPECIALIST FINDINGS
# ==================================================


def render_specialist_findings(report):
    policy = report.get("policy_specialist")
    evidence = report.get("evidence_specialist")

    if not policy and not evidence:
        return

    section_header(
        "🤖 AI Specialist Analysis",
        "Independent policy and evidence analysis supporting human review.",
    )

    policy_tab, evidence_tab = st.tabs(
        [
            "📘 Policy Specialist",
            "📋 Evidence Specialist",
        ]
    )

    # ----------------------------------------------
    # Policy Specialist
    # ----------------------------------------------

    with policy_tab:
        if not isinstance(policy, dict):
            st.info("Policy specialist findings are not available.")

        else:
            st.markdown("#### Policy Summary")
            st.info(policy.get("summary") or "No summary available.")

            a, b = st.columns(2)

            with a:
                st.markdown("##### Applicable Policy Clauses")
                evidence_list(policy.get("applicable_clauses"))

            with b:
                st.markdown("##### Policy Exclusions")
                evidence_list(policy.get("exclusions"))

            st.divider()

            st.markdown("##### Conflicts and Uncertainties")
            evidence_list(policy.get("conflicts"))

            with st.expander("📚 Supporting Citations"):
                evidence_list(policy.get("citations"))

    # ----------------------------------------------
    # Evidence Specialist
    # ----------------------------------------------

    with evidence_tab:
        if not isinstance(evidence, dict):
            st.info("Evidence specialist findings are not available.")

        else:
            st.markdown("#### Required Evidence")
            evidence_list(evidence.get("required_evidence"))

            a, b = st.columns(2)

            with a:
                st.markdown("##### ✅ Evidence Present")
                evidence_list(evidence.get("present_evidence"))

            with b:
                st.markdown("##### ⚠️ Missing Evidence")
                evidence_list(evidence.get("missing_evidence"))

            st.divider()

            st.markdown("##### Conditional Evidence")
            evidence_list(evidence.get("conditional_evidence"))

            st.markdown("##### Recommended Next Step")
            st.info(evidence.get("next_step") or "No recommendation available.")

            with st.expander("📚 Supporting Citations"):
                evidence_list(evidence.get("citations"))

    st.caption(
        "AI specialist findings are advisory. "
        "Final claim decisions require human review."
    )


# ==================================================
# PRELIMINARY ASSESSMENT REPORT
# ==================================================


def render_report(report):
    if not report:
        st.info("No preliminary assessment is available " "for this claim yet.")
        return

    section_header(
        "🧾 Preliminary Assessment",
        "AI-generated analysis of policy coverage, damage and evidence.",
    )

    estimate = report.get("estimate") or {}

    a, b, c = st.columns(3)

    with a:
        info_card(
            "Claim Reference",
            report.get("claim_id") or "N/A",
        )

    with b:
        info_card(
            "Coverage Assessment",
            report.get("coverage_result"),
            status=True,
        )

    with c:
        info_card(
            "Indicative Repair Cost",
            money(estimate.get("total_estimate")),
        )

    st.markdown("### Assessment Overview")

    with st.container(border=True):
        st.markdown("**Incident Summary**")
        st.write(report.get("summary") or "Not available")

        st.divider()

        st.markdown("**Policy Explanation**")
        st.write(report.get("policy_reason") or "Not available")

    # ----------------------------------------------
    # Policy Details
    # ----------------------------------------------

    section_header(
        "📘 Policy Verification",
        "Policy status and rules used during assessment.",
    )

    active = report.get("policy_active_on_date")

    if active is True:
        active_status = "Active"
    elif active is False:
        active_status = "Inactive"
    else:
        active_status = "Not available"

    a, b = st.columns(2)

    with a:
        info_card(
            "Policy Active on Incident Date",
            active_status,
        )

    with b:
        info_card(
            "Policy Number",
            report.get("policy_number") or "N/A",
        )

    with st.expander("📄 Policy Rules and Supporting Documents"):
        st.markdown("**Applicable Rule IDs**")
        evidence_list(report.get("rule_ids"))

        st.markdown("**Source Document IDs**")
        evidence_list(report.get("source_document_ids"))

        st.markdown("**Rule Categories Checked**")
        evidence_list(report.get("exclusions_checked"))

    # ----------------------------------------------
    # Repair Estimate
    # ----------------------------------------------

    if estimate:
        section_header(
            "💰 Repair Cost Estimate",
            "Indicative estimate generated during preliminary assessment.",
        )

        fields = [
            ("Parts", "parts_cost"),
            ("Labour", "labour_cost"),
            ("Subtotal", "subtotal"),
            ("Tax", "tax_amount"),
            ("Total", "total_estimate"),
        ]

        with st.container(border=True):
            for title, key in fields:
                value = estimate.get(key)

                if isinstance(value, (int, float)) and not isinstance(value, bool):
                    a, b = st.columns([3, 1])

                    with a:
                        st.write(title)

                    with b:
                        st.markdown(f"**{money(value)}**")

            st.divider()

            st.caption(
                estimate.get("calculation_note")
                or "Indicative estimate only, not a settlement."
            )

    # ----------------------------------------------
    # Evidence Overview
    # ----------------------------------------------

    section_header(
        "📋 Evidence Overview",
        "Evidence requirements identified during assessment.",
    )

    a, b = st.columns(2)

    with a:
        with st.container(border=True):
            st.markdown("#### ⚠️ Missing Evidence")
            evidence_list(report.get("missing_information"))

    with b:
        with st.container(border=True):
            st.markdown("#### 📌 Conditional Evidence")
            evidence_list(report.get("conditional_evidence"))

    # ----------------------------------------------
    # AI Specialist Analysis
    # ----------------------------------------------

    if report.get("policy_specialist") or report.get("evidence_specialist"):
        st.divider()
        render_specialist_findings(report)

    # ----------------------------------------------
    # Retrieved Supporting Evidence
    # ----------------------------------------------

    passages = report.get("retrieved_evidence") or []

    if passages:
        st.divider()

        section_header(
            "📚 Supporting Documents",
            f"{len(passages)} retrieved evidence passages.",
        )

        with st.expander(f"View Retrieved Evidence ({len(passages)})"):
            for index, item in enumerate(passages, 1):
                if not isinstance(item, dict):
                    continue

                page = item.get("page")

                location = f" · Page {page + 1}" if isinstance(page, int) else ""

                document_id = item.get("document_id") or "Document"

                with st.container(border=True):
                    st.markdown(
                        f"**{index}. {escape(document_id)}" f"{escape(location)}**"
                    )

                    st.write(item.get("content") or "")

    # ----------------------------------------------
    # Human Decision
    # ----------------------------------------------

    human = report.get("human_decision")

    if isinstance(human, dict):
        st.divider()

        section_header("✅ Human Review Decision")

        with st.container(border=True):
            st.markdown(
                f"**Decision:** " f"{pill(human.get('decision'))}",
                unsafe_allow_html=True,
            )

            st.write(
                "**Reason:**",
                human.get("reason") or "Not provided",
            )

    st.divider()

    st.caption(
        "This is a preliminary assessment. "
        "AI specialist findings are advisory and do not represent "
        "final insurance claim approval, payout or settlement."
    )


# ==================================================
# ASSESSMENT PANEL
# ==================================================


def assessment_panel(claim_id, role, saved_report=None):
    key = f"assessment_{role}_{claim_id}"

    st.markdown(
        """
        <div class="assessment-banner">
            <div class="assessment-banner-title">
                AI-Powered Preliminary Assessment
            </div>
            <div class="assessment-banner-text">
                Analyze policy coverage, retrieve supporting evidence,
                and generate specialist findings.
                Assessment and human review are separate workflows.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.button(
        "🤖 Run AI Assessment",
        type="primary",
        key=f"assess_{role}_{claim_id}",
    ):
        with st.spinner("Analyzing policy coverage and evidence..."):
            result = api(
                "POST",
                f"/claims/{claim_id}/preliminary-assessment",
                role=role,
            )

            if result is not None:
                if result.get("preliminary_report"):
                    st.session_state[key] = result["preliminary_report"]

                    st.success("Assessment generated successfully.")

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
# CLAIM DETAILS
# ==================================================


def render_claim_details(claim, *, officer=False):
    claim_id = claim["claim_id"]

    section_header(
        f"Claim {claim_id}",
        "Complete incident, assessment and review information.",
    )

    a, b, c = st.columns(3)

    with a:
        info_card(
            "Claim Status",
            claim.get("claim_status"),
            status=True,
        )

    with b:
        info_card(
            "Review Status",
            claim.get("review_status"),
            status=True,
        )

    with c:
        info_card(
            "Policy Number",
            claim.get("policy_number") or "N/A",
        )

    incident, assessment, review = st.tabs(
        [
            "📋 Incident Details",
            "🧾 AI Assessment",
            "✅ Human Review",
        ]
    )

    # ----------------------------------------------
    # Incident Details
    # ----------------------------------------------

    with incident:
        section_header("Incident Information")

        with st.container(border=True):
            st.markdown("**Incident Description**")

            st.write(claim.get("reported_description") or "Not available")

        a, b, c = st.columns(3)

        with a:
            info_card(
                "Incident Date",
                claim.get("incident_date") or "N/A",
            )

        with b:
            info_card(
                "Vehicle Type",
                str(claim.get("vehicle_type") or "N/A").title(),
            )

        with c:
            info_card(
                "Severity",
                str(claim.get("severity") or "N/A").title(),
            )

        a, b = st.columns(2)

        with a:
            info_card(
                "Damage Type",
                str(claim.get("damage_type") or "N/A").replace("_", " ").title(),
            )

        with b:
            info_card(
                "Reported Damage Amount",
                money(claim.get("estimated_damage_amount")),
            )

        section_header("Evidence Information")

        a, b = st.columns(2)

        with a:
            with st.container(border=True):
                st.markdown("#### ✅ Evidence Present")
                evidence_list(claim.get("evidence_present"))

        with b:
            with st.container(border=True):
                st.markdown("#### ⚠️ Evidence Missing")
                evidence_list(claim.get("evidence_missing"))

    # ----------------------------------------------
    # AI Assessment
    # ----------------------------------------------

    with assessment:
        assessment_panel(
            claim_id,
            "claims_officer" if officer else "claims_reviewer",
            claim.get("preliminary_report"),
        )

    # ----------------------------------------------
    # Human Review
    # ----------------------------------------------

    with review:
        section_header(
            "Human Review",
            "Review status and decisions recorded by a reviewer.",
        )

        with st.container(border=True):
            st.write(
                "**Review ID:**",
                claim.get("review_id") or "Not assigned",
            )

            st.markdown(
                f"**Review Status:** " f"{pill(claim.get('review_status'))}",
                unsafe_allow_html=True,
            )

            if claim.get("reviewer_decision"):
                st.markdown(
                    f"**Decision:** " f"{pill(claim.get('reviewer_decision'))}",
                    unsafe_allow_html=True,
                )

                st.write(
                    "**Reason:**",
                    claim.get("reviewer_reason") or "Not provided",
                )

            elif claim.get("review_status") == "pending_human_review":
                st.info("Awaiting a human reviewer decision.")

            else:
                st.info("No reviewer decision recorded yet.")

        if officer and claim.get("review_status") == "not_submitted":
            st.markdown("### Submit for Review")

            st.caption(
                "Submitting this claim starts the separate "
                "human review workflow and creates a reviewer task."
            )

            if st.button(
                "📨 Submit for Human Review",
                type="primary",
                key=f"submit_{claim_id}",
            ):
                result = api(
                    "POST",
                    f"/claims/{claim_id}/submit-for-review",
                    user_header="officer_01",
                )

                if result:
                    st.toast(
                        f"Review submitted: " f"{result.get('review_id')}",
                        icon="✅",
                    )

                    st.rerun()


# ==================================================
# CLAIMS DASHBOARD
# ==================================================


def claim_list(admin=False):
    user_id = REVIEWER if admin else OFFICER

    claims = api(
        "GET",
        "/claims",
        params={"user_id": user_id},
    )

    if claims is None:
        return

    pending = sum(
        c.get("review_status") in {"pending_human_review", "needs_review"}
        for c in claims
    )

    approved = sum(c.get("reviewer_decision") == "approve" for c in claims)

    needs_info = sum(
        c.get("reviewer_decision") == "request_more_information" for c in claims
    )

    section_header(
        "📊 Claims Overview",
        "A quick snapshot of claim activity and review progress.",
    )

    labels = [
        "Total Claims",
        "Pending Review",
        "Approved",
        "Needs Information",
    ]

    values = [
        len(claims),
        pending,
        approved,
        needs_info,
    ]

    for col, label, value in zip(
        st.columns(4),
        labels,
        values,
    ):
        with col:
            st.metric(label, value)

    if not claims:
        st.info("No claims found.")
        return

    st.divider()

    section_header(
        "🔎 Claim Explorer",
        "Search, filter and inspect motor insurance claims.",
    )

    a, b = st.columns([2, 1])

    with a:
        search = (
            st.text_input(
                "Search Claims",
                placeholder="Search by claim ID, policy or damage type...",
                key=f"search_{admin}",
            )
            .strip()
            .lower()
        )

    with b:
        options = ["All"] + sorted(
            {c.get("review_status") or "not_submitted" for c in claims}
        )

        selected = st.selectbox(
            "Review Status",
            options,
            format_func=lambda s: ("All Statuses" if s == "All" else badge(s)),
            key=f"filter_{admin}",
        )

    visible = [
        c
        for c in claims
        if (selected == "All" or c.get("review_status") == selected)
        and (
            not search
            or any(
                search in str(c.get(k) or "").lower()
                for k in (
                    "claim_id",
                    "policy_number",
                    "damage_type",
                )
            )
        )
    ]

    st.caption(f"Showing {len(visible)} of {len(claims)} claims")

    if not visible:
        st.info("No claims match your search or filters.")
        return

    rows = [
        {
            "Claim ID": c.get("claim_id"),
            "Policy": c.get("policy_number") or "N/A",
            "Damage Type": str(c.get("damage_type") or "N/A").replace("_", " ").title(),
            "Claim Status": badge(c.get("claim_status")),
            "Review Status": badge(c.get("review_status")),
        }
        for c in visible
    ]

    frame = pd.DataFrame(rows)

    def highlight_status(column):
        colors = {
            "Approved": "background-color:#dcfce7;color:#166534",
            "Pending review": "background-color:#fef3c7;color:#92400e",
            "Needs review": "background-color:#fef3c7;color:#92400e",
            "Registered": "background-color:#fef3c7;color:#92400e",
            "Needs information": "background-color:#fee2e2;color:#991b1b",
            "Not submitted": "background-color:#dbeafe;color:#1d4ed8",
        }

        return [colors.get(str(v), "") for v in column]

    styled = frame.style.apply(
        highlight_status,
        subset=[
            "Claim Status",
            "Review Status",
        ],
    )

    st.dataframe(
        styled,
        hide_index=True,
        width="stretch",
        height=min(
            470,
            48 + 36 * len(rows),
        ),
    )

    st.divider()

    section_header(
        "📂 Open Claim",
        "Select a claim to view its complete details.",
    )

    ids = [c["claim_id"] for c in visible]

    selection_key = f"selected_{admin}"

    options = [None] + ids

    current_selection = st.session_state.get(selection_key)

    index = options.index(current_selection) if current_selection in ids else 0

    chosen = st.selectbox(
        "Select Claim",
        options,
        index=index,
        format_func=lambda x: ("Choose a claim..." if x is None else x),
        key=f"claim_table_select_{admin}",
    )

    st.session_state[selection_key] = chosen

    if chosen:
        st.divider()

        detail = api(
            "GET",
            f"/claims/{chosen}",
            params={"user_id": user_id},
        )

        if detail:
            with st.container(border=True):
                render_claim_details(
                    detail,
                    officer=not admin,
                )


# ==================================================
# CLAIM REGISTRATION
# ==================================================


def create_claim():
    section_header(
        "➕ Register New Claim",
        "Create a motor insurance claim using incident and policy details.",
    )

    st.info(
        "Claim registration and preliminary assessment "
        "are separate steps. After registration, "
        "open My Claims to generate an assessment."
    )

    if st.session_state.get("claim_created_notice"):
        created_id = st.session_state.pop("claim_created_notice")

        st.success(
            f"Claim {created_id} created successfully. " "Open My Claims to continue."
        )

    form_version = st.session_state.get(
        "claim_form_version",
        0,
    )

    with st.form(
        f"create_claim_form_{form_version}",
        clear_on_submit=False,
    ):
        st.markdown("### 01 · Policy & Incident")

        a, b, c = st.columns(3)

        with a:
            claim_id = st.text_input(
                "Claim ID *",
                placeholder="CLM-2002",
            )

        with b:
            policy = st.selectbox(
                "Policy Number",
                [f"POLICY-{n}" for n in range(5001, 5011)],
            )

        with c:
            incident_date = st.date_input(
                "Incident Date",
                max_value=date.today(),
            )

        st.caption(
            "Choose a policy number that exists " "in your policies.json dataset."
        )

        st.divider()

        st.markdown("### 02 · Vehicle & Damage")

        a, b, c = st.columns(3)

        with a:
            vehicle = st.selectbox(
                "Vehicle Type",
                [
                    "hatchback",
                    "sedan",
                    "SUV",
                ],
            )

        with b:
            damage = st.selectbox(
                "Damage Type",
                [
                    "front_bumper",
                    "rear_bumper",
                    "windscreen",
                    "rear_door",
                    "side_mirror",
                    "front_fender",
                    "engine_failure",
                    "theft",
                    "fire_damage",
                ],
                format_func=lambda x: (x.replace("_", " ").title()),
            )

        with c:
            severity = st.selectbox(
                "Damage Severity",
                [
                    "minor",
                    "moderate",
                    "major",
                ],
            )

        amount = st.number_input(
            "Reported Damage Amount (₹)",
            min_value=0,
            step=1000,
        )

        description = st.text_area(
            "Incident Description *",
            placeholder=(
                "Describe what happened, "
                "where the incident occurred, "
                "and the damage sustained..."
            ),
            height=120,
        )

        st.divider()

        st.markdown("### 03 · Evidence Information")

        a, b = st.columns(2)

        with a:
            present = st.text_input(
                "Evidence Present",
                placeholder="photos, repair estimate, FIR",
            )

        with b:
            missing = st.text_input(
                "Evidence Missing",
                placeholder="police report, invoice",
            )

        st.caption("Enter multiple evidence items separated by commas.")

        st.divider()

        submitted = st.form_submit_button(
            "✅ Create Claim",
            type="primary",
            use_container_width=True,
        )

        if submitted:
            if not claim_id.strip() or not description.strip():
                st.warning("Claim ID and incident description are required.")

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
                        x.strip() for x in present.split(",") if x.strip()
                    ],
                    "evidence_missing": [
                        x.strip() for x in missing.split(",") if x.strip()
                    ],
                }

                result = api(
                    "POST",
                    "/claims",
                    body=body,
                )

                if result:
                    st.session_state["claim_created_notice"] = result.get(
                        "claim_id",
                        body["claim_id"],
                    )

                    st.session_state["claim_form_version"] = form_version + 1

                    st.rerun()


# ==================================================
# GEMINI AI ASSISTANT
# ==================================================


def chat_screen():
    user_id = OFFICER if st.session_state.role == "Claims Officer" else REVIEWER

    section_header(
        "🤖 Gemini AI Assistant",
        "Ask questions about insurance policies, procedures and claims.",
    )

    chats = api(
        "GET",
        f"/users/{user_id}/chats",
    )

    if chats is None:
        return

    # ----------------------------------------------
    # New Conversation
    # ----------------------------------------------

    with st.expander(
        "➕ Start New Conversation",
        expanded=not bool(chats),
    ):
        with st.form(
            "new_chat",
            clear_on_submit=True,
        ):
            title = st.text_input(
                "Conversation Title",
                placeholder="Motor insurance policy questions",
            )

            submitted = st.form_submit_button(
                "Create Conversation",
                type="primary",
            )

            if submitted:
                created = api(
                    "POST",
                    "/chats",
                    body={
                        "user_id": user_id,
                        "title": (title.strip() or "New chat"),
                    },
                )

                if created:
                    st.session_state[f"active_chat_{user_id}"] = created["chat_id"]

                    st.rerun()

    if not chats:
        st.markdown(
            """
            <div class="chat-welcome">
                <div class="chat-welcome-icon">🤖</div>
                <div class="chat-welcome-title">
                    Welcome to KnowledgeHub AI
                </div>
                <div class="chat-welcome-text">
                    Create a conversation to start asking
                    questions about policies, claims and procedures.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        return

    # ----------------------------------------------
    # Conversation Selection
    # ----------------------------------------------

    ids = [c["chat_id"] for c in chats]

    key = f"active_chat_{user_id}"

    if st.session_state.get(key) not in ids:
        st.session_state[key] = ids[-1]

    chosen = st.selectbox(
        "💬 Conversations",
        ids,
        index=ids.index(st.session_state[key]),
        format_func=lambda i: next(
            (c.get("title") or str(i) for c in chats if c["chat_id"] == i),
            str(i),
        ),
        key=f"chat_select_{user_id}",
    )

    st.session_state[key] = chosen

    st.divider()

    # ----------------------------------------------
    # Chat History
    # ----------------------------------------------

    history = api(
        "GET",
        f"/chats/{chosen}",
        params={
            "user_id": user_id,
        },
    )

    if history is None:
        return

    messages = history.get(
        "messages",
        [],
    )

    if not messages:
        st.markdown(
            """
            <div class="chat-welcome">
                <div class="chat-welcome-icon">✨</div>
                <div class="chat-welcome-title">
                    How can I help you today?
                </div>
                <div class="chat-welcome-text">
                    Ask about policy coverage, claim requirements,
                    insurance procedures or supporting documents.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    for msg in messages:
        message_role = "user" if msg.get("role") == "user" else "assistant"

        with st.chat_message(message_role):
            st.markdown(msg.get("content", ""))

    # ----------------------------------------------
    # Send Message
    # ----------------------------------------------

    question = st.chat_input(
        "Ask KnowledgeHub AI...",
        key=f"input_{user_id}",
    )

    if question and question.strip():
        with st.chat_message("user"):
            st.markdown(question.strip())

        with st.chat_message("assistant"):
            with st.spinner("KnowledgeHub AI is preparing an answer..."):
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
                        "role": role,
                    },
                )

                if result:
                    st.rerun()


# ==================================================
# PENDING HUMAN REVIEWS
# ==================================================


def pending_reviews():
    section_header(
        "🕒 Human Review Queue",
        "Inspect submitted claims and record human decisions.",
    )

    reviews = api(
        "GET",
        "/reviews/pending",
        user_header=REVIEWER,
    )

    if reviews is None:
        return

    st.metric(
        "Awaiting Reviewer Decision",
        len(reviews),
    )

    if not reviews:
        st.success("All caught up! No pending reviews.")
        return

    section_header("Pending Review Cases")

    rows = [
        {
            "Review ID": r.get("review_id"),
            "Claim ID": r.get("claim_id"),
            "Created": display_datetime(r.get("created_at")),
            "Status": "Pending review",
        }
        for r in reviews
    ]

    st.dataframe(
        pd.DataFrame(rows),
        hide_index=True,
        width="stretch",
    )

    st.divider()

    section_header(
        "🔍 Review Details",
        "Choose a case to inspect the assessment and record a decision.",
    )

    review_id = st.selectbox(
        "Select Review",
        [r["review_id"] for r in reviews],
        format_func=lambda i: (
            f"{next((r['claim_id'] for r in reviews if r['review_id'] == i), '')}"
            f" · {i}"
        ),
    )

    detail = api(
        "GET",
        f"/reviews/{review_id}",
        user_header=REVIEWER,
    )

    if not detail:
        return

    a, b = st.columns(2)

    with a:
        info_card(
            "Claim ID",
            detail.get("claim_id") or "N/A",
        )

    with b:
        info_card(
            "Review ID",
            review_id,
        )

    # ----------------------------------------------
    # Saved Preliminary Assessment
    # ----------------------------------------------

    claim_detail = api(
        "GET",
        f"/claims/{detail['claim_id']}",
        params={
            "user_id": REVIEWER,
        },
    )

    saved_report = claim_detail.get("preliminary_report") if claim_detail else None

    report = saved_report or detail.get("preliminary_report")

    if report:
        with st.expander(
            "🧾 View Preliminary Assessment Report",
            expanded=True,
        ):
            render_report(report)

    else:
        st.warning("No preliminary assessment report is available.")

    # ----------------------------------------------
    # Reviewer Decision
    # ----------------------------------------------

    st.divider()

    section_header(
        "✅ Record Human Decision",
        "Your decision will be saved in the review and audit history.",
    )

    with st.form(f"review_form_{review_id}"):
        decision = st.radio(
            "Review Decision",
            [
                "approve",
                "request_more_information",
            ],
            format_func=lambda x: (
                "✅ Approve" if x == "approve" else "📩 Request More Information"
            ),
            horizontal=True,
        )

        reason = st.text_area(
            "Decision Reason",
            placeholder=("Explain the reason for this decision..."),
            height=120,
        )

        submitted = st.form_submit_button(
            "Submit Review Decision",
            type="primary",
            use_container_width=True,
        )

        if submitted:
            result = api(
                "POST",
                f"/reviews/{review_id}/decision",
                user_header=REVIEWER,
                body={
                    "decision": decision,
                    "reason": reason.strip(),
                    "new_recommendation": None,
                },
            )

            if result:
                st.toast(
                    f"Review updated: " f"{badge(result.get('status'))}",
                    icon="✅",
                )

                st.rerun()


# ==================================================
# AUDIT HISTORY
# ==================================================


def audit_history():
    section_header(
        "📜 Review Audit History",
        "Track recorded reviewer decisions and claim status changes.",
    )

    claims = api(
        "GET",
        "/claims",
        params={
            "user_id": REVIEWER,
        },
    )

    if claims is None:
        return

    records = []

    for claim in claims:
        if claim.get("review_id"):
            entries = api(
                "GET",
                f"/cases/{claim['claim_id']}/audit",
                user_header=REVIEWER,
            )

            if isinstance(entries, list):
                records.extend(entries)

    st.metric(
        "Total Audit Entries",
        len(records),
    )

    if not records:
        st.info("No completed decisions recorded.")
        return

    st.divider()

    section_header(
        "Audit Records",
        "Browse the history of human review decisions.",
    )

    selected = st.selectbox(
        "Filter by Claim",
        ["All"] + sorted({str(r.get("claim_id")) for r in records}),
    )

    visible = [
        r for r in records if (selected == "All" or str(r.get("claim_id")) == selected)
    ]

    visible.sort(
        key=lambda r: str(r.get("created_at") or ""),
        reverse=True,
    )

    if not visible:
        st.info("No audit entries match this filter.")
        return

    audit_rows = [
        {
            "Claim ID": r.get("claim_id"),
            "Decision": badge(r.get("decision")),
            "Previous Status": badge(r.get("old_status")),
            "New Status": badge(r.get("new_status")),
            "Reviewer": (r.get("reviewer_id") or "N/A"),
            "Date / Time": display_datetime(r.get("created_at")),
        }
        for r in visible
    ]

    st.dataframe(
        pd.DataFrame(audit_rows),
        hide_index=True,
        width="stretch",
    )

    st.divider()

    section_header(
        "🔍 Audit Entry Details",
        "Inspect the recorded decision and reviewer explanation.",
    )

    options = list(range(len(visible)))

    selected_entry = st.selectbox(
        "Select Audit Entry",
        options,
        format_func=lambda i: (
            f"{visible[i].get('claim_id')} · "
            f"{badge(visible[i].get('decision'))} · "
            f"{display_datetime(visible[i].get('created_at'))}"
        ),
    )

    record = visible[selected_entry]

    with st.container(border=True):
        a, b = st.columns(2)

        with a:
            info_card(
                "Claim ID",
                record.get("claim_id"),
            )

        with b:
            info_card(
                "Decision",
                record.get("decision"),
                status=True,
            )

        st.markdown("#### Status Transition")

        st.write(
            f"{badge(record.get('old_status'))}"
            " → "
            f"{badge(record.get('new_status'))}"
        )

        st.divider()

        st.write(
            "**Reviewer:**",
            record.get("reviewer_id") or "N/A",
        )

        st.write(
            "**Date / Time:**",
            display_datetime(record.get("created_at")),
        )

        st.write(
            "**Decision Reason:**",
            record.get("reason") or "Not provided",
        )


# ==================================================
# SIDEBAR NAVIGATION
# ==================================================

with st.sidebar:
    st.markdown(
        """
        <div class="brand">
            <div class="brand-icon">🛡️</div>
            <div>
                <div class="brand-name">Northstar</div>
                <div class="brand-subtitle">
                    KNOWLEDGEHUB
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()

    st.markdown(
        '<div class="sidebar-section">WORKSPACE</div>',
        unsafe_allow_html=True,
    )

    role = st.radio(
        "Select Workspace",
        [
            "Claims Officer",
            "Claims Reviewer",
        ],
        key="role",
        label_visibility="collapsed",
    )

    st.divider()

    st.markdown(
        '<div class="sidebar-section">NAVIGATION</div>',
        unsafe_allow_html=True,
    )

    if role == "Claims Officer":
        screens = [
            "📊 My Claims",
            "➕ Create Claim",
            "🤖 AI Assistant",
        ]

    else:
        screens = [
            "📊 All Claims",
            "🕒 Pending Reviews",
            "📜 Audit History",
            "🤖 AI Assistant",
        ]

    screen = st.radio(
        "Navigate",
        screens,
        label_visibility="collapsed",
    )

    st.divider()

    st.markdown(
        '<div class="sidebar-section">ACTIVE SESSION</div>',
        unsafe_allow_html=True,
    )

    current_user = OFFICER if role == "Claims Officer" else REVIEWER

    st.markdown(
        f"""
        <div class="sidebar-user">
            <div class="sidebar-user-title">
                👤 {escape(role)}
            </div>
            <div class="sidebar-user-sub">
                User ID: {escape(current_user)}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.caption(
        "Demo workspace only. " "Authentication and authorization are not verified."
    )


# ==================================================
# MAIN PAGE HEADER
# ==================================================

name = screen.split(" ", 1)[1]

subtitle = {
    "My Claims": (
        "Track your claims, monitor progress " "and generate AI-powered assessments."
    ),
    "All Claims": (
        "Monitor claim activity and inspect "
        "insurance assessments across the workspace."
    ),
    "Create Claim": (
        "Register a new motor insurance incident " "and capture supporting evidence."
    ),
    "Pending Reviews": ("Review submitted claims and record " "human decisions."),
    "Audit History": ("Explore the complete history " "of claim review decisions."),
    "AI Assistant": (
        "Your intelligent companion for " "insurance policies and claim knowledge."
    ),
}[name]

st.markdown(
    f"""
    <div class="hero">
        <div class="hero-label">
            {escape(role)} Workspace
        </div>
        <h1>{escape(name)}</h1>
        <p>{escape(subtitle)}</p>
    </div>
    """,
    unsafe_allow_html=True,
)


# ==================================================
# PAGE ROUTING
# ==================================================

if name in {
    "My Claims",
    "All Claims",
}:
    claim_list(admin=name == "All Claims")

elif name == "Create Claim":
    create_claim()

elif name == "AI Assistant":
    chat_screen()

elif name == "Pending Reviews":
    pending_reviews()

elif name == "Audit History":
    audit_history()


# ==================================================
# FOOTER
# ==================================================

st.markdown(
    """
    <div class="app-footer">
        Northstar KnowledgeHub · Motor Insurance Claims Platform
        <br>
        AI-Assisted Assessment · Human Review · Audit Tracking
    </div>
    """,
    unsafe_allow_html=True,
)
