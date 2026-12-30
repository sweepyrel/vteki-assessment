
import sys
import hmac
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))

from governance import discover
from database import (
    save_scan,
    get_findings,
    get_policy_issues,
    review_finding,
    get_audit_logs,
)


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Sentinel | Data Governance",
    page_icon="◈",
    layout="wide",
)


# ============================================================
# AUTHENTICATION
# ============================================================

def verify_password(password, stored_password):
    return hmac.compare_digest(password, stored_password)


def login_screen():
    st.title("◈ Sentinel")
    st.subheader("Reviewer Authentication")
    st.caption(
        "Sign in using an authorized reviewer account "
        "to access the governance workspace."
    )

    reviewers = st.secrets.get("reviewers", {})

    if not reviewers:
        st.error(
            "No reviewer accounts are configured. "
            "Please configure reviewer credentials."
        )
        st.stop()

    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        submitted = st.form_submit_button(
            "Sign In",
            type="primary",
            use_container_width=True,
        )

    if submitted:
        account = reviewers.get(username.strip())

        if account and verify_password(
            password,
            account.get("password", ""),
        ):
            st.session_state["authenticated"] = True
            st.session_state["reviewer_id"] = username.strip()
            st.session_state["reviewer_name"] = account.get(
                "name",
                username.strip(),
            )
            st.rerun()
        else:
            st.error("Invalid username or password.")


if not st.session_state.get("authenticated", False):
    login_screen()
    st.stop()


# ============================================================
# CUSTOM STYLING
# ============================================================

st.markdown("""
<style>
[data-testid="stAppViewContainer"] {background:#0b1120;}
[data-testid="stSidebar"] {
    background:#111b2e;
    border-right:1px solid #26344d;
}
.block-container {
    padding-top:2rem;
    padding-bottom:3rem;
    max-width:1500px;
}
h1,h2,h3 {color:#edf3ff;}
p,label,.stMarkdown {color:#aab8ce;}
.metric-card {
    background:linear-gradient(145deg,#17243a,#111c30);
    border:1px solid #2a3c58;
    border-radius:14px;
    padding:18px 20px;
    min-height:115px;
}
.metric-label {
    font-size:12px;
    color:#91a4c1;
    text-transform:uppercase;
    letter-spacing:1px;
}
.metric-value {
    font-size:30px;
    font-weight:700;
    color:#f3f7ff;
    margin-top:8px;
}
.metric-note {
    font-size:12px;
    color:#7f94b3;
    margin-top:3px;
}
.section-tag {
    color:#65d6c4;
    font-size:12px;
    font-weight:700;
    letter-spacing:1.5px;
}
div[data-testid="stMetric"] {
    background:#17243a;
    border:1px solid #2a3c58;
    padding:15px;
    border-radius:12px;
}
div.stButton > button {
    border-radius:9px;
    border:1px solid #3b6387;
    background:#1d4662;
    color:white;
    font-weight:600;
}
div.stButton > button:hover {
    border-color:#65d6c4;
    color:#65d6c4;
}
</style>
""", unsafe_allow_html=True)


# ============================================================
# DATA LOADING
# ============================================================

def load_data():
    return (
        get_findings(),
        get_policy_issues(),
        get_audit_logs(),
    )


findings, issues, logs = load_data()

pending = [
    finding for finding in findings
    if finding["status"] == "pending"
]


# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.markdown("## ◈ SENTINEL")
st.sidebar.caption("DATA GOVERNANCE INTELLIGENCE")
st.sidebar.divider()

st.sidebar.caption(
    f"Signed in as: {st.session_state['reviewer_name']}"
)
st.sidebar.caption(
    f"Reviewer ID: {st.session_state['reviewer_id']}"
)

if st.sidebar.button("Log out", use_container_width=True):
    st.session_state.clear()
    st.rerun()

st.sidebar.divider()

page = st.sidebar.radio(
    "WORKSPACE",
    [
        "Overview",
        "Discovery",
        "Policy Monitoring",
        "Classification Review",
        "Audit Trail",
    ],
)

st.sidebar.divider()
st.sidebar.metric("Total findings", len(findings))
st.sidebar.metric("Pending review", len(pending))
st.sidebar.metric("Policy issues", len(issues))

if st.sidebar.button(
    "↻ Run Discovery Scan",
    use_container_width=True,
):
    try:
        with st.spinner("Scanning registered data sources..."):
            save_scan(discover())

        st.success("Discovery scan completed.")
        st.rerun()

    except Exception as exc:
        st.error(f"Scan failed: {exc}")


# ============================================================
# MAIN HEADER
# ============================================================

st.title("Data Governance Intelligence")
st.caption(
    "Discover sensitive data. Evaluate exposure. "
    "Review classifications. Track remediation."
)
st.divider()


# ============================================================
# OVERVIEW
# ============================================================

if page == "Overview":

    st.markdown(
        '<p class="section-tag">EXECUTIVE OVERVIEW</p>',
        unsafe_allow_html=True,
    )
    st.subheader("Governance at a glance")

    sources = discover()

    total_columns = sum(
        len(source["profiles"])
        for source in sources
    )

    confirmed = sum(
        finding["status"] == "confirmed"
        for finding in findings
    )

    false_positive = sum(
        finding["status"] == "false_positive"
        for finding in findings
    )

    investigation = sum(
        finding["status"] == "needs_investigation"
        for finding in findings
    )

    metrics = [
        ("DATA SOURCES", len(sources), "Registered sources"),
        ("PROFILED COLUMNS", total_columns, "Columns inspected"),
        ("PII FINDINGS", len(findings), "Detected candidates"),
        ("POLICY ISSUES", len(issues), "Exposure rule violations"),
    ]

    cols = st.columns(4)

    for col, (label, value, note) in zip(cols, metrics):
        with col:
            st.markdown(
                f'<div class="metric-card">'
                f'<div class="metric-label">{label}</div>'
                f'<div class="metric-value">{value}</div>'
                f'<div class="metric-note">{note}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

    st.write("")
    left, right = st.columns([1.4, 1])

    with left:
        st.subheader("Source inventory")

        st.dataframe(
            [{
                "Source": source["source"]["name"],
                "Access": source["source"]["access_level"].upper(),
                "Columns": len(source["profiles"]),
                "PII findings": sum(
                    len(profile["findings"])
                    for profile in source["profiles"]
                ),
                "Missing metadata": (
                    ", ".join(source["metadata_missing"]) or "None"
                ),
            } for source in sources],
            use_container_width=True,
            hide_index=True,
        )

    with right:
        st.subheader("Review status")
        st.metric("Pending", len(pending))
        st.metric("Confirmed", confirmed)
        st.metric("False positives", false_positive)
        st.metric("Needs investigation", investigation)

    st.info(
        "Automated findings are candidates, not confirmed data "
        "classifications. Human review is required."
    )


# ============================================================
# DISCOVERY
# ============================================================

elif page == "Discovery":

    st.markdown(
        '<p class="section-tag">DATA DISCOVERY</p>',
        unsafe_allow_html=True,
    )
    st.subheader("Sensitive data findings")

    st.caption(
        "Column-level profiling. Raw sensitive values are never displayed."
    )

    source_names = sorted(
        set(finding["source_name"] for finding in findings)
    )

    selected_source = st.selectbox(
        "Source",
        ["All sources"] + source_names,
    )

    confidence_filter = st.multiselect(
        "Confidence",
        ["high", "medium", "low"],
        default=["high", "medium", "low"],
    )

    filtered = [
        finding for finding in findings
        if (
            selected_source == "All sources"
            or finding["source_name"] == selected_source
        )
        and finding["confidence"] in confidence_filter
    ]

    st.metric("Matching findings", len(filtered))

    if filtered:
        st.dataframe(
            [{
                "Source": finding["source_name"],
                "Column": finding["column_name"],
                "PII Type": finding["pii_type"].replace(
                    "_", " "
                ).title(),
                "Confidence": finding["confidence"].upper(),
                "Sensitivity": finding["sensitivity"].upper(),
                "Evidence": finding["evidence_count"],
                "Status": finding["status"].replace(
                    "_", " "
                ).title(),
            } for finding in filtered],
            use_container_width=True,
            hide_index=True,
        )

        for finding in filtered:
            with st.expander(
                f'{finding["source_name"]} / '
                f'{finding["column_name"]} — Finding details'
            ):
                st.write(finding["reason"])
                st.caption(
                    f'Finding ID: {finding["finding_id"]}'
                )

    else:
        st.info("No findings match the selected filters.")


# ============================================================
# POLICY MONITORING
# ============================================================

elif page == "Policy Monitoring":

    st.markdown(
        '<p class="section-tag">POLICY ENGINE</p>',
        unsafe_allow_html=True,
    )
    st.subheader("Data exposure monitoring")

    if issues:
        st.error(f"{len(issues)} policy issue(s) detected.")

        for issue in issues:
            st.warning(
                f'**{issue["source_name"]} / '
                f'{issue["column_name"]}**\n\n'
                f'{issue["issue"]}\n\n'
                f'Recommended action: '
                f'{issue["recommended_action"]}'
            )

    else:
        st.success(
            "No policy violations detected in the current scan."
        )
        st.caption(
            "Current rule: restricted data must not reside "
            "in a publicly accessible source."
        )


# ============================================================
# CLASSIFICATION REVIEW
# ============================================================

elif page == "Classification Review":

    st.markdown(
        '<p class="section-tag">HUMAN-IN-THE-LOOP</p>',
        unsafe_allow_html=True,
    )
    st.subheader("Classification Review Queue")

    findings, _, _ = load_data()

    pending = [
        finding for finding in findings
        if finding["status"] == "pending"
    ]

    completed_statuses = {
        "confirmed",
        "false_positive",
        "needs_investigation",
    }

    completed = [
        finding for finding in findings
        if finding["status"] in completed_statuses
    ]

    c1, c2 = st.columns(2)
    c1.metric("Pending review", len(pending))
    c2.metric("Reviewed decisions", len(completed))

    st.divider()

    if pending:

        selected = st.selectbox(
            "Select finding",
            pending,
            format_func=lambda finding: (
                f'#{finding["finding_id"]} | '
                f'{finding["source_name"]} | '
                f'{finding["column_name"]} | '
                f'{finding["pii_type"]}'
            ),
            key="pending_finding_selection",
        )

        st.markdown("#### Finding details")

        a, b, c = st.columns(3)

        a.metric("Confidence", selected["confidence"].upper())
        b.metric("Sensitivity", selected["sensitivity"].upper())
        c.metric("Evidence count", selected["evidence_count"])

        st.write("**Source:**", selected["source_name"])
        st.write("**Column:**", selected["column_name"])
        st.write("**PII type:**", selected["pii_type"])
        st.write(
            "**Detection rationale:**",
            selected["reason"],
        )

        st.divider()
        st.markdown("#### Reviewer decision")

        reviewer = st.session_state["reviewer_id"]

        st.caption(f"Authenticated reviewer: {reviewer}")

        decision_labels = {
            "confirmed": "Confirm classification",
            "false_positive": "Mark as false positive",
            "needs_investigation": "Request further investigation",
        }

        decision = st.radio(
            "Decision",
            list(decision_labels.keys()),
            format_func=lambda value: decision_labels[value],
            key="review_decision",
        )

        review_notes = st.text_area(
            "Review notes",
            placeholder="Explain the evidence behind your decision.",
            key="review_notes",
        )

        action = ""

        if decision == "confirmed":
            action = st.selectbox(
                "Remediation action",
                [
                    "Restrict access",
                    "Mask sensitive data",
                    "Request data owner review",
                    "Review data retention",
                ],
                key="confirmed_action",
            )

        elif decision == "needs_investigation":
            action = st.selectbox(
                "Follow-up action",
                [
                    "Request data owner clarification",
                    "Collect additional metadata",
                    "Perform manual data inspection",
                ],
                key="investigation_action",
            )

        if st.button(
            "Submit Review Decision",
            type="primary",
            key="submit_review",
        ):

            if not review_notes.strip():
                st.error("Review notes are required.")

            else:
                try:
                    review_finding(
                        selected["finding_id"],
                        decision,
                        review_notes,
                        action,
                        reviewer,
                    )

                    st.success(
                        "Review decision recorded in the audit trail."
                    )

                    st.rerun()

                except Exception as exc:
                    st.error(f"Review failed: {exc}")

    else:
        st.success("No findings currently require review.")

    # --------------------------------------------------------
    # COMPLETED REVIEWS
    # --------------------------------------------------------

    st.divider()
    st.markdown("#### Completed Reviews")

    st.caption(
        "Review decisions recorded by authorized reviewers. "
        "Investigation follow-up actions are recorded for tracking."
    )

    if completed:

        decision_display = {
            "confirmed": "Confirmed",
            "false_positive": "False Positive",
            "needs_investigation": "Needs Investigation",
        }

        st.dataframe(
            [{
                "ID": finding["finding_id"],
                "Source": finding["source_name"],
                "Column": finding["column_name"],
                "Decision": decision_display[finding["status"]],
                "Remediation / Follow-up": (
                    finding["remediation_action"] or "—"
                ),
            } for finding in completed],
            use_container_width=True,
            hide_index=True,
        )

    else:
        st.info("No review decisions have been recorded yet.")


# ============================================================
# AUDIT TRAIL
# ============================================================

elif page == "Audit Trail":

    st.markdown(
        '<p class="section-tag">ACCOUNTABILITY</p>',
        unsafe_allow_html=True,
    )
    st.subheader("Review activity log")

    st.caption(
        "Recorded reviewer decisions and remediation actions."
    )

    logs = get_audit_logs()

    if logs:
        st.dataframe(
            logs,
            use_container_width=True,
            hide_index=True,
        )

    else:
        st.info("No review activity has been recorded.")
