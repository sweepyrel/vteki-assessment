
import json
import sqlite3

import pandas as pd
import streamlit as st

from database import create_tables, get_connection
from intake import load_employees
from workflow import (
    process_request,
    approve_request,
    reject_request,
    execute_approved_request,
    review_classification,
    resolve_reviewer_role,
    REVIEWER_ROLES,
)
from policy import evaluate_policy


# --------------------------------------------------
# Configuration
# --------------------------------------------------

st.set_page_config(
    page_title="WorkforceOS | Operations",
    page_icon="W",
    layout="wide",
    initial_sidebar_state="expanded",
)

create_tables()
employees = load_employees()

ROLE_LABELS = {
    "staff": "Staff",
    "manager": "Manager",
    "senior_manager": "Senior Manager",
    "finance_approver": "Finance Approver",
    "finance_supervisor": "Finance Supervisor",
    "it_admin": "IT Administrator",
    "it_supervisor": "IT Supervisor",
}

STATUS_LABELS = {
    "received": "Received",
    "pending_classification_review": "Pending Classification Review",
    "pending_approval": "Pending Approval",
    "needs_clarification": "Needs Clarification",
    "approved": "Approved",
    "rejected": "Rejected",
    "execution_failed": "Execution Failed",
    "completed": "Completed",
}


# --------------------------------------------------
# Styling
# --------------------------------------------------

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    .stApp {
        background: #F5F7F6;
    }

    [data-testid="stSidebar"] {
        background: #172A27;
        border-right: 1px solid #263C37;
    }

    [data-testid="stSidebar"] * {
        color: #EDF3F0;
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #B7C9C1;
    }

    .brand {
        font-size: 23px;
        font-weight: 700;
        letter-spacing: -0.8px;
        color: #FFFFFF;
        margin-bottom: 2px;
    }

    .brand-subtitle {
        font-size: 11px;
        color: #A8BDB4;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        margin-bottom: 28px;
    }

    .page-eyebrow {
        color: #648078;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        margin-bottom: 5px;
    }

    .page-title {
        color: #1C302B;
        font-size: 30px;
        font-weight: 700;
        letter-spacing: -1px;
        margin-bottom: 4px;
    }

    .page-description {
        color: #71817B;
        font-size: 14px;
        margin-bottom: 24px;
    }

    .section-heading {
        color: #263B34;
        font-size: 17px;
        font-weight: 700;
        margin-top: 15px;
        margin-bottom: 10px;
    }

    div[data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #E5EBE7;
        border-radius: 12px;
        padding: 17px 18px;
        box-shadow: 0 2px 8px rgba(26, 51, 42, 0.025);
    }

    div[data-testid="stMetricLabel"] {
        color: #71817B;
        font-size: 12px;
    }

    div[data-testid="stMetricValue"] {
        color: #213B31;
        font-weight: 700;
    }

    div[data-testid="stForm"] {
        background: #FFFFFF;
        border: 1px solid #E4EAE6;
        border-radius: 12px;
        padding: 20px;
    }

    .info-panel {
        background: #EAF1ED;
        border: 1px solid #D8E5DD;
        border-radius: 10px;
        padding: 14px 16px;
        color: #365447;
        font-size: 13px;
        margin: 12px 0;
    }

    .small-muted {
        color: #82918A;
        font-size: 12px;
    }

    div.stButton > button[kind="primary"],
    div[data-testid="stFormSubmitButton"] button {
        background: #315F4C;
        border: 1px solid #315F4C;
        color: white;
        border-radius: 8px;
        font-weight: 600;
    }

    div.stButton > button[kind="primary"]:hover,
    div[data-testid="stFormSubmitButton"] button:hover {
        background: #254B3A;
        border-color: #254B3A;
        color: white;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid #E5EBE7;
        border-radius: 10px;
        overflow: hidden;
    }

    hr {
        border-color: #E3EAE5;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# Helper functions
# --------------------------------------------------

def get_requests():
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT request_id, employee_id, request_text,
                   category, extracted_data, status, created_at
            FROM requests
            ORDER BY created_at DESC
            """
        ).fetchall()

    return [dict(row) for row in rows]


def get_audit_logs():
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT request_id, actor_id, event, details, created_at
            FROM audit_logs
            ORDER BY created_at DESC
            """
        ).fetchall()

    return [dict(row) for row in rows]


def get_actions():
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT request_id, action_type, result, executed_at
            FROM actions
            ORDER BY executed_at DESC
            """
        ).fetchall()

    return [dict(row) for row in rows]


def employee_name(employee_id):
    employee = next(
        (
            item for item in employees
            if item["employee_id"] == employee_id
        ),
        None,
    )
    return employee["name"] if employee else employee_id


def display_status(status):
    return STATUS_LABELS.get(
        status,
        status.replace("_", " ").title()
    )


def display_role(role):
    if role is None:
        return "Not assigned"

    return ROLE_LABELS.get(
        role,
        role.replace("_", " ").title()
    )


def display_category(category):
    if not category:
        return "Unclassified"

    return category.replace("_", " ").title()


def parse_extracted_data(raw_data):
    try:
        result = json.loads(raw_data or "{}")
        return result if isinstance(result, dict) else {}
    except (json.JSONDecodeError, TypeError):
        return {}


def display_extracted_data(raw_data):
    extracted = parse_extracted_data(raw_data)

    if not extracted:
        st.info("No structured extraction available.")
        return

    display_data = [
        {
            "Field": key.replace("_", " ").title(),
            "Value": str(value) if value is not None else "Not available",
        }
        for key, value in extracted.items()
    ]

    st.dataframe(
        pd.DataFrame(display_data),
        use_container_width=True,
        hide_index=True,
    )


def request_table(rows):
    if not rows:
        st.info("No requests found.")
        return

    display_rows = []

    for item in rows:
        display_rows.append({
            "Request ID": item["request_id"],
            "Requester": employee_name(item["employee_id"]),
            "Category": display_category(item["category"]),
            "Status": display_status(item["status"]),
            "Submitted": item["created_at"][:19].replace("T", " "),
        })

    st.dataframe(
        pd.DataFrame(display_rows),
        use_container_width=True,
        hide_index=True,
    )


def reviewer_options_for(category, requester_id):
    required_role = resolve_reviewer_role(category, requester_id)

    if required_role is None:
        return []

    return [
        item for item in employees
        if item["role"] == required_role
        and item["employee_id"] != requester_id
    ]


def all_reviewer_options(requester_id):
    allowed_roles = set()

    for role_config in REVIEWER_ROLES.values():
        allowed_roles.add(role_config["primary"])
        fallback_role = role_config.get("fallback")

        if fallback_role:
            allowed_roles.add(fallback_role)

    return [
        item for item in employees
        if item["role"] in allowed_roles
        and item["employee_id"] != requester_id
    ]


def employee_select_options(items):
    return {
        (
            f'{item["name"]} · {item["employee_id"]} · '
            f'{display_role(item["role"])}'
        ): item["employee_id"]
        for item in items
    }


# --------------------------------------------------
# Sidebar
# --------------------------------------------------

with st.sidebar:
    st.markdown(
        """
        <div class="brand">WorkforceOS</div>
        <div class="brand-subtitle">Operations Workspace</div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("WORKSPACE")

    page = st.radio(
        "Navigation",
        [
            "Overview",
            "Request Intake",
            "Workflow Monitor",
            "Classification Review",
            "Approval Center",
            "Execution Center",
            "Audit Trail",
        ],
        label_visibility="collapsed",
    )

    st.divider()

    st.markdown("**Environment**")
    st.caption("Demo workspace · Synthetic data")
    st.caption("Workflow engine · SQLite")

    st.divider()
    st.caption("WorkforceOS | Assessment Prototype")


# --------------------------------------------------
# Load current data
# --------------------------------------------------

requests = get_requests()
audit_logs = get_audit_logs()
actions = get_actions()

total_requests = len(requests)

pending_count = sum(
    item["status"] == "pending_approval"
    for item in requests
)

completed_count = sum(
    item["status"] == "completed"
    for item in requests
)

failed_count = sum(
    item["status"] == "execution_failed"
    for item in requests
)

rejected_count = sum(
    item["status"] == "rejected"
    for item in requests
)


# --------------------------------------------------
# Page: Overview
# --------------------------------------------------

if page == "Overview":
    st.markdown(
        """
        <div class="page-eyebrow">Operations overview</div>
        <div class="page-title">Workflow Dashboard</div>
        <div class="page-description">
            Monitor incoming requests, approval progress, and operational execution.
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric("Total Requests", total_requests)
    col2.metric("Pending Approval", pending_count)
    col3.metric("Completed", completed_count)
    col4.metric("Execution Failed", failed_count)
    col5.metric("Rejected", rejected_count)

    st.markdown(
        '<div class="section-heading">Request Overview</div>',
        unsafe_allow_html=True,
    )

    left, right = st.columns([1.1, 1])

    with left:
        st.markdown("**Requests by status**")

        if requests:
            status_counts = {}

            for item in requests:
                label = display_status(item["status"])
                status_counts[label] = (
                    status_counts.get(label, 0) + 1
                )

            status_df = pd.DataFrame(
                list(status_counts.items()),
                columns=["Status", "Requests"],
            ).set_index("Status")

            st.bar_chart(status_df)
        else:
            st.info("No request data available yet.")

    with right:
        st.markdown("**Requests by category**")

        category_counts = {}

        for item in requests:
            label = display_category(item["category"])

            category_counts[label] = (
                category_counts.get(label, 0) + 1
            )

        if category_counts:
            category_df = pd.DataFrame(
                list(category_counts.items()),
                columns=["Category", "Requests"],
            ).set_index("Category")

            st.bar_chart(category_df)
        else:
            st.info("No category data available yet.")

    st.markdown(
        '<div class="section-heading">Recent Requests</div>',
        unsafe_allow_html=True,
    )

    request_table(requests[:8])

    st.caption(
        f"{len(audit_logs)} audit events recorded · "
        f"{len(actions)} mock actions executed"
    )


# --------------------------------------------------
# Page: Request Intake
# --------------------------------------------------

elif page == "Request Intake":
    st.markdown(
        """
        <div class="page-eyebrow">Request management</div>
        <div class="page-title">Submit a Request</div>
        <div class="page-description">
            Register an employee request for automated classification and policy routing.
        </div>
        """,
        unsafe_allow_html=True,
    )

    employee_options = {
        f'{item["name"]} · {item["employee_id"]}': item["employee_id"]
        for item in employees
    }

    with st.form("request_intake_form", clear_on_submit=True):
        employee_label = st.selectbox(
            "Submitted by",
            list(employee_options.keys()),
        )

        request_text = st.text_area(
            "Request description",
            placeholder=(
                "Describe the request, relevant amount, dates, "
                "or supporting details..."
            ),
            height=150,
        )

        submitted = st.form_submit_button(
            "Submit Request",
            type="primary",
            use_container_width=True,
        )

    if submitted:
        request_payload = {
            "employee_id": employee_options[employee_label],
            "text": request_text,
        }

        try:
            result = process_request(request_payload)

            st.success("Request submitted successfully.")

            st.markdown("**Submission summary**")

            summary_col1, summary_col2 = st.columns(2)

            summary_col1.metric(
                "Generated Request ID",
                result["request_id"],
            )

            summary_col2.metric(
                "Category",
                display_category(result["category"]),
            )

            st.write(
                f'**Current status:** {display_status(result["status"])}'
            )

            if result["status"] == "pending_classification_review":
                st.info(
                    "The request needs human classification review "
                    "before entering the approval workflow."
                )
            elif result["status"] == "pending_approval":
                st.info(
                    "The request has been classified and is waiting "
                    "for an authorized approver."
                )
            elif result["status"] == "needs_clarification":
                st.warning(
                    "Additional information or authorization is required."
                )

        except (ValueError, sqlite3.Error) as error:
            st.error(str(error))

    st.markdown(
        '<div class="section-heading">Intake Guidelines</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="info-panel">
        Request IDs are generated automatically using the category,
        submission month and year, and a sequential number.
        Requests are classified using deterministic keyword rules.
        Approval requirements are evaluated by the backend policy layer.
        Text inside a request cannot override approval policy.
        </div>
        """,
        unsafe_allow_html=True,
    )


# --------------------------------------------------
# Page: Workflow Monitor
# --------------------------------------------------

elif page == "Workflow Monitor":
    st.markdown(
        """
        <div class="page-eyebrow">Operational visibility</div>
        <div class="page-title">Workflow Monitor</div>
        <div class="page-description">
            Review request status, classification, and processing details.
        </div>
        """,
        unsafe_allow_html=True,
    )

    status_options = ["All"] + sorted({
        item["status"] for item in requests
    })

    category_options = ["All"] + sorted({
        item["category"]
        for item in requests
        if item["category"]
    })

    filter_col1, filter_col2, filter_col3 = st.columns(
        [1, 1, 1.5]
    )

    with filter_col1:
        selected_status = st.selectbox(
            "Status",
            status_options,
            format_func=lambda value: (
                "All statuses"
                if value == "All"
                else display_status(value)
            ),
        )

    with filter_col2:
        selected_category = st.selectbox(
            "Category",
            category_options,
            format_func=lambda value: (
                "All categories"
                if value == "All"
                else display_category(value)
            ),
        )

    with filter_col3:
        search_term = st.text_input(
            "Search request",
            placeholder="Request ID or employee ID",
        )

    filtered = requests

    if selected_status != "All":
        filtered = [
            item for item in filtered
            if item["status"] == selected_status
        ]

    if selected_category != "All":
        filtered = [
            item for item in filtered
            if item["category"] == selected_category
        ]

    if search_term.strip():
        query = search_term.strip().lower()

        filtered = [
            item for item in filtered
            if query in item["request_id"].lower()
            or query in item["employee_id"].lower()
            or query in item["request_text"].lower()
        ]

    request_table(filtered)

    st.markdown(
        '<div class="section-heading">Request Details</div>',
        unsafe_allow_html=True,
    )

    if requests:
        selected_id = st.selectbox(
            "Select request",
            [item["request_id"] for item in requests],
        )

        selected = next(
            item for item in requests
            if item["request_id"] == selected_id
        )

        st.markdown(f"**{selected['request_id']}**")
        st.write(selected["request_text"])

        detail_col1, detail_col2, detail_col3 = st.columns(3)

        detail_col1.metric(
            "Category",
            display_category(selected["category"]),
        )

        detail_col2.metric(
            "Status",
            display_status(selected["status"]),
        )

        detail_col3.metric(
            "Requester",
            employee_name(selected["employee_id"]),
        )

        st.markdown("**Extracted data**")
        display_extracted_data(selected["extracted_data"])

    else:
        st.info("Submit a request to begin monitoring.")


# --------------------------------------------------
# Page: Classification Review
# --------------------------------------------------

elif page == "Classification Review":
    st.markdown(
        """
        <div class="page-eyebrow">Human-in-the-loop control</div>
        <div class="page-title">Classification Review</div>
        <div class="page-description">
            Review ambiguous requests before they enter the approval workflow.
        </div>
        """,
        unsafe_allow_html=True,
    )

    review_requests = [
        item for item in requests
        if item["status"] == "pending_classification_review"
    ]

    st.metric(
        "Awaiting Classification Review",
        len(review_requests),
    )

    st.markdown(
        """
        <div class="info-panel">
        Human reviewers verify or correct ambiguous request classifications.
        Classification review does not replace the required approval process.
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not review_requests:
        st.success(
            "There are no requests waiting for classification review."
        )

    else:
        selected_id = st.selectbox(
            "Select request for review",
            [item["request_id"] for item in review_requests],
        )

        selected = next(
            item for item in review_requests
            if item["request_id"] == selected_id
        )

        st.markdown("**Request information**")
        st.write(selected["request_text"])

        st.caption(
            f"Requester: {employee_name(selected['employee_id'])} "
            f"({selected['employee_id']})"
        )

        st.divider()

        st.markdown("**Review decision**")

        decision_options = {
            "Confirm or assign category": "classify",
            "Request additional clarification": "clarification",
        }

        selected_decision = st.selectbox(
            "Decision",
            list(decision_options.keys()),
        )

        category = None
        eligible_reviewers = []

        if decision_options[selected_decision] == "classify":
            category_options = {
                "Invoice": "invoice",
                "System Access": "system_access",
                "Leave": "leave",
                "Equipment": "equipment",
            }

            selected_category = st.selectbox(
                "Correct request category",
                list(category_options.keys()),
            )

            category = category_options[selected_category]

            eligible_reviewers = reviewer_options_for(
                category,
                selected["employee_id"],
            )

            required_reviewer_role = resolve_reviewer_role(
                category,
                selected["employee_id"],
            )

            if required_reviewer_role:
                st.caption(
                    f"Required reviewer role: "
                    f"{display_role(required_reviewer_role)}"
                )
            else:
                st.warning(
                    "No eligible reviewer role is available for this category."
                )

        else:
            eligible_reviewers = all_reviewer_options(
                selected["employee_id"]
            )

            st.caption(
                "An authorized reviewer can request additional information."
            )

        if not eligible_reviewers:
            st.warning(
                "No eligible reviewer is available for this request."
            )

        else:
            reviewer_options = employee_select_options(
                eligible_reviewers
            )

            selected_reviewer = st.selectbox(
                "Reviewer",
                list(reviewer_options.keys()),
            )

            review_notes = st.text_area(
                "Review notes",
                placeholder=(
                    "Explain the classification decision "
                    "or missing information..."
                ),
            )

            if st.button("Submit Review", type="primary"):
                if not review_notes.strip():
                    st.error(
                        "Review notes are required. "
                        "Please provide a reason before submitting."
                    )
                else:
                    reviewer_id = reviewer_options[selected_reviewer]

                    try:
                        if decision_options[selected_decision] == "clarification":
                            result = review_classification(
                                request_id=selected_id,
                                reviewer_id=reviewer_id,
                                notes=review_notes.strip(),
                                request_clarification=True,
                            )
                        else:
                            result = review_classification(
                                request_id=selected_id,
                                reviewer_id=reviewer_id,
                                category=category,
                                notes=review_notes.strip(),
                            )

                        st.success("Classification review recorded.")

                        st.write(
                            f'**Request ID:** {selected_id}'
                        )
                        st.write(
                            f'**New status:** '
                            f'{display_status(result["status"])}'
                        )

                        if result.get("category"):
                            st.write(
                                f'**Confirmed category:** '
                                f'{display_category(result["category"])}'
                            )

                    except (ValueError, sqlite3.Error) as error:
                        st.error(str(error))


# --------------------------------------------------
# Page: Approval Center
# --------------------------------------------------

elif page == "Approval Center":
    st.markdown(
        """
        <div class="page-eyebrow">Human-in-the-loop control</div>
        <div class="page-title">Approval Center</div>
        <div class="page-description">
            Review requests and approve or reject them using the required employee role.
        </div>
        """,
        unsafe_allow_html=True,
    )

    pending_requests = [
        item for item in requests
        if item["status"] == "pending_approval"
    ]

    st.metric("Awaiting Approval", len(pending_requests))

    if not pending_requests:
        st.success(
            "There are no requests waiting for approval."
        )

    else:
        selected_id = st.selectbox(
            "Select pending request",
            [item["request_id"] for item in pending_requests],
        )

        selected = next(
            item for item in pending_requests
            if item["request_id"] == selected_id
        )

        extracted = parse_extracted_data(
            selected["extracted_data"]
        )

        decision = evaluate_policy(
            selected["category"],
            extracted,
            requester_id=selected["employee_id"],
        )

        required_role = decision["approver_role"]

        st.markdown("**Request information**")
        st.write(selected["request_text"])

        info_col1, info_col2, info_col3 = st.columns(3)

        info_col1.metric(
            "Requester",
            employee_name(selected["employee_id"]),
        )

        info_col2.metric(
            "Category",
            display_category(selected["category"]),
        )

        info_col3.metric(
            "Required role",
            display_role(required_role),
        )

        st.markdown(
            f"""
            <div class="info-panel">
            <strong>Policy decision</strong><br>
            {decision["reason"]}
            </div>
            """,
            unsafe_allow_html=True,
        )

        if decision["status"] != "pending_approval":
            st.warning(
                "This request does not have an eligible approver. "
                "Additional authorization is required."
            )

        else:
            eligible_approvers = [
                item for item in employees
                if item["role"] == required_role
                and item["employee_id"] != selected["employee_id"]
            ]

            if not eligible_approvers:
                st.warning(
                    "No eligible approver is available for this request."
                )

            else:
                approver_options = employee_select_options(
                    eligible_approvers
                )

                selected_approver = st.selectbox(
                    "Approving employee",
                    list(approver_options.keys()),
                )

                approval_reason = st.text_area(
                    "Decision reason",
                    placeholder=(
                        "Enter the reason for approving or rejecting "
                        "this request..."
                    ),
                    key=f"approval_reason_{selected_id}",
                )

                approve_col, reject_col = st.columns(2)

                with approve_col:
                    approve_clicked = st.button(
                        "Approve Request",
                        type="primary",
                        use_container_width=True,
                    )

                with reject_col:
                    reject_clicked = st.button(
                        "Reject Request",
                        use_container_width=True,
                    )

                if approve_clicked or reject_clicked:
                    approver_id = approver_options[selected_approver]

                    if not approval_reason.strip():
                        st.error(
                            "A decision reason is required before approval or rejection."
                        )

                    else:
                        try:
                            if approve_clicked:
                                result = approve_request(
                                    selected_id,
                                    approver_id,
                                    reason=approval_reason.strip(),
                                )

                                st.success("Request approved.")

                            else:
                                result = reject_request(
                                    selected_id,
                                    approver_id,
                                    reason=approval_reason.strip(),
                                )

                                st.warning("Request rejected.")

                            st.write(
                                f'**Request ID:** {selected_id}'
                            )
                            st.write(
                                f'**Decision:** {display_status(result["status"])}'
                            )
                            st.write(
                                f'**Decided by:** {employee_name(approver_id)}'
                            )
                            st.write(
                                f'**Reason:** {result["reason"]}'
                            )

                        except (ValueError, sqlite3.Error) as error:
                            st.error(str(error))


# --------------------------------------------------
# Page: Execution Center
# --------------------------------------------------

elif page == "Execution Center":
    st.markdown(
        """
        <div class="page-eyebrow">Action management</div>
        <div class="page-title">Execution Center</div>
        <div class="page-description">
            Execute approved requests through simulated internal integrations.
        </div>
        """,
        unsafe_allow_html=True,
    )

    executable_requests = [
        item for item in requests
        if item["status"] in {"approved", "execution_failed"}
    ]

    st.markdown(
        """
        <div class="info-panel">
        All integrations in this prototype are simulated.
        No real payment, account permission, leave record, or equipment order is created.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.metric(
        "Ready for Execution or Retry",
        len(executable_requests),
    )

    if not executable_requests:
        st.info(
            "No approved requests are currently available for execution."
        )

    else:
        selected_id = st.selectbox(
            "Select request",
            [item["request_id"] for item in executable_requests],
        )

        selected = next(
            item for item in executable_requests
            if item["request_id"] == selected_id
        )

        st.write(selected["request_text"])

        st.caption(
            f"Current status: {display_status(selected['status'])}"
        )

        simulate_failure = st.checkbox(
            "Simulate integration failure",
            help="Use this to test failure handling and retry behavior.",
        )

        if st.button("Execute Request", type="primary"):
            try:
                result = execute_approved_request(
                    selected_id,
                    simulate_failure=simulate_failure,
                )

                if result["status"] == "execution_failed":
                    st.error(
                        "Simulated execution failure recorded."
                    )

                elif result["status"] == "already_executed":
                    st.warning(
                        "This request has already been executed."
                    )

                else:
                    st.success(
                        "Mock action executed successfully."
                    )

                st.write(
                    f'**Request ID:** {selected_id}'
                )
                st.write(
                    f'**Execution status:** '
                    f'{display_status(result["status"])}'
                )

                if result.get("message"):
                    st.write(
                        f'**Details:** {result["message"]}'
                    )

            except (ValueError, sqlite3.Error) as error:
                st.error(str(error))

    st.markdown(
        '<div class="section-heading">Execution History</div>',
        unsafe_allow_html=True,
    )

    if actions:
        history = []

        for action in actions:
            history.append({
                "Request ID": action["request_id"],
                "Action": action["action_type"],
                "Executed At": action["executed_at"],
            })

        st.dataframe(
            pd.DataFrame(history),
            use_container_width=True,
            hide_index=True,
        )

    else:
        st.info("No actions have been executed yet.")


# --------------------------------------------------
# Page: Audit Trail
# --------------------------------------------------

elif page == "Audit Trail":
    st.markdown(
        """
        <div class="page-eyebrow">Traceability and accountability</div>
        <div class="page-title">Audit Trail</div>
        <div class="page-description">
            Review recorded workflow events and the actors responsible for them.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.metric("Recorded Events", len(audit_logs))

    if audit_logs:
        audit_df = pd.DataFrame([
            {
                "Request ID": item["request_id"],
                "Actor": (
                    employee_name(item["actor_id"])
                    if item["actor_id"] != "SYSTEM"
                    else "SYSTEM"
                ),
                "Event": item["event"].replace("_", " ").title(),
                "Details": item["details"],
                "Timestamp": (
                    item["created_at"][:19].replace("T", " ")
                ),
            }
            for item in audit_logs
        ])

        st.dataframe(
            audit_df,
            use_container_width=True,
            hide_index=True,
        )

        st.download_button(
            "Export Audit Log (CSV)",
            data=audit_df.to_csv(index=False).encode("utf-8"),
            file_name="workforceos_audit_log.csv",
            mime="text/csv",
        )

    else:
        st.info("No audit events have been recorded yet.")

    st.caption(
        "Audit records are stored in the local SQLite database."
    )
