
from html import escape
from urllib.parse import quote

import altair as alt
import pandas as pd
import requests
import streamlit as st


# =====================================================
# CONFIGURATION
# =====================================================

API_URL = "http://127.0.0.1:8000"
API_KEY = st.secrets.get("VTEKI_API_KEY", "")

st.set_page_config(
    page_title="Risk Intelligence Dashboard",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# DESIGN SYSTEM
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');

:root {
    --navy: #071C2B;
    --navy-light: #163B51;
    --blue: #376C91;
    --paper: #F4F6F7;
    --ink: #102D40;
    --muted: #718391;
    --line: #DCE4E9;
}

.stApp {
    background: var(--paper);
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stHeader"] {
    background: transparent;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background: var(--navy);
    border-right: 1px solid #203A4B;
    color: #EAF1F5;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
    color: #EAF1F5;
}

[data-testid="stSidebar"] input {
    background-color: #FFFFFF !important;
    color: #102D40 !important;
    -webkit-text-fill-color: #102D40 !important;
    border: 1px solid #DCE4E9 !important;
}

[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    border: 1px solid #DCE4E9 !important;
}

[data-testid="stSidebar"] [data-baseweb="select"] input,
[data-testid="stSidebar"] [data-baseweb="select"] span {
    color: #102D40 !important;
    -webkit-text-fill-color: #102D40 !important;
}

[data-baseweb="popover"] [role="listbox"],
[data-baseweb="popover"] [role="option"] {
    background-color: #FFFFFF !important;
    color: #102D40 !important;
}

[data-baseweb="popover"] [role="option"] * {
    color: #102D40 !important;
}

[data-testid="stSidebar"] .stButton button {
    background-color: #FFFFFF !important;
    color: #102D40 !important;
    border: 1px solid #DCE4E9 !important;
}

[data-testid="stSidebar"] .stButton button p {
    color: #102D40 !important;
}

[data-testid="stSidebar"] label,
[data-testid="stSidebar"] label p {
    color: #FFFFFF !important;
}

[data-testid="stSidebar"] [role="radiogroup"] label,
[data-testid="stSidebar"] [role="radiogroup"] label p {
    color: #FFFFFF !important;
}

[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
    color: #FFFFFF !important;
}

/* SIDEBAR COLLAPSE / EXPAND BUTTON */

[data-testid="stSidebarCollapsedControl"] button {
    color: #071C2B !important;
    background-color: transparent !important;
}

[data-testid="stSidebarCollapsedControl"] button svg {
    color: #071C2B !important;
    fill: #071C2B !important;
    stroke: #071C2B !important;
}

[data-testid="stSidebarCollapseButton"] button {
    color: #FFFFFF !important;
    background-color: transparent !important;
}

[data-testid="stSidebarCollapseButton"] button svg {
    color: #FFFFFF !important;
    fill: #FFFFFF !important;
    stroke: #FFFFFF !important;
}

/* TOP-RIGHT TOOLBAR */

[data-testid="stToolbar"] {
    background: transparent !important;
}

[data-testid="stToolbar"] button,
[data-testid="stToolbar"] button *,
[data-testid="stDeployButton"],
[data-testid="stDeployButton"] *,
[data-testid="stMainMenu"] button,
[data-testid="stMainMenu"] button * {
    color: #071C2B !important;
    fill: #071C2B !important;
    stroke: #071C2B !important;
}

/* MAIN LAYOUT */

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

.brand {
    font-size: 19px;
    font-weight: 700;
    letter-spacing: 1.5px;
    color: #FFFFFF;
}

.brand-sub {
    font-size: 9px;
    letter-spacing: 2px;
    color: #A9BBC6;
    margin-top: 5px;
}

/* HERO */

.hero {
    background:
        radial-gradient(ellipse at 90% 15%, #1D4860 0%, transparent 42%),
        linear-gradient(120deg, #071C2B 0%, #102D40 70%, #163B51 100%);
    color: #B8C8D1;
    border-radius: 18px;
    padding: 40px 42px;
    margin-bottom: 30px;
}

.hero-eyebrow {
    font-size: 10px;
    letter-spacing: 3px;
    color: #A8C2D0;
    font-weight: 600;
    margin-bottom: 18px;
}

.hero-title {
    font-family: 'Playfair Display', Georgia, serif;
    color: #FFFFFF;
    font-size: clamp(30px, 4vw, 46px);
    line-height: 1.15;
    margin-bottom: 14px;
}

.hero-title em {
    color: #B7D2DF;
}

.hero-description {
    color: #B8C8D1;
    font-size: 13px;
    line-height: 1.8;
    max-width: 620px;
}

.hero-meta {
    color: #A8C2D0;
    font-size: 10px;
    letter-spacing: 1.5px;
    margin-top: 25px;
}

/* SECTION HEADINGS */

.section-eyebrow {
    font-size: 10px;
    color: #648095;
    letter-spacing: 2px;
    font-weight: 700;
    margin-bottom: 5px;
}

.heading {
    font-family: 'Playfair Display', Georgia, serif;
    color: var(--ink);
    font-size: 26px;
    font-weight: 600;
    margin: 12px 0;
}

/* OVERVIEW CARDS */

.card {
    background: #FFFFFF;
    border: 1px solid var(--line);
    border-radius: 12px;
    padding: 19px;
    color: #657987;
    font-size: 11px;
    min-height: 120px;
}

.card b {
    display: block;
    color: var(--ink);
    font-size: 31px;
    margin: 7px 0;
}

/* CUSTOMER INVESTIGATION CARD */

.customer {
    background: linear-gradient(120deg, #0B2538, #183F56);
    color: #B8C9D2;
    border-radius: 14px;
    padding: 26px;
    margin: 15px 0 20px 0;
}

.customer-id {
    color: #A9C2D0;
    font-size: 11px;
    letter-spacing: 2px;
}

.score {
    font-family: 'Playfair Display', Georgia, serif;
    color: #FFFFFF;
    font-size: 46px;
    margin-top: 8px;
}

.customer-caption {
    color: #B8C9D2;
    font-size: 11px;
}

/* PRIORITY TAGS */

.tag {
    display: inline-block;
    padding: 6px 12px;
    border-radius: 20px;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1px;
}

.High {
    color: #B94343;
    background: #FCE9E7;
}

.Medium {
    color: #8F5B12;
    background: #FFF2DB;
}

.Low {
    color: #26734B;
    background: #E5F4EA;
}

/* ACTIVITY SUMMARY METRICS */

div[data-testid="stMetric"] {
    background-color: #FFFFFF !important;
    border: 1px solid #DCE4E9 !important;
    border-radius: 12px !important;
    padding: 16px !important;
}

div[data-testid="stMetric"] label,
div[data-testid="stMetric"] label p,
div[data-testid="stMetricLabel"],
div[data-testid="stMetricLabel"] p {
    color: #102D40 !important;
}

div[data-testid="stMetricValue"],
div[data-testid="stMetricValue"] div {
    color: #102D40 !important;
    -webkit-text-fill-color: #102D40 !important;
}

div[data-testid="stMetricDelta"],
div[data-testid="stMetricDelta"] * {
    color: #536B7A !important;
}

/* MAIN CONTENT INFORMATION TEXT */

[data-testid="stMain"] [data-testid="stCaptionContainer"],
[data-testid="stMain"] [data-testid="stCaptionContainer"] p,
[data-testid="stMain"] [data-testid="stMarkdownContainer"] p,
[data-testid="stMain"] .stCaption,
[data-testid="stMain"] small {
    color: #071C2B !important;
}

[data-testid="stMain"] label,
[data-testid="stMain"] label p {
    color: #102D40;
}

/* BUTTONS AND TABLES */

.stButton button {
    border-radius: 8px;
    font-weight: 600;
    min-height: 40px;
}

div[data-testid="stDataFrame"] {
    border: 1px solid var(--line);
    border-radius: 10px;
    overflow: hidden;
}

/* FOOTER */

footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# HELPER FUNCTIONS
# =====================================================

def get_priority(score):
    if score >= 60:
        return "High"
    elif score >= 40:
        return "Medium"
    return "Low"


def api_get(path, **params):
    if not API_KEY:
        raise RuntimeError(
            "API key is not configured in Streamlit secrets."
        )

    response = requests.get(
        f"{API_URL}{path}",
        params=params,
        headers={"X-API-Key": API_KEY},
        timeout=60
    )

    response.raise_for_status()
    return response.json()


def heading(text):
    st.markdown(
        f'<div class="heading">{escape(text)}</div>',
        unsafe_allow_html=True
    )


def section_title(eyebrow, title):
    st.markdown(
        f"""
        <div class="section-eyebrow">{escape(eyebrow)}</div>
        <div class="heading">{escape(title)}</div>
        """,
        unsafe_allow_html=True
    )


def hero(title, description):
    st.markdown(
        f"""
        <div class="hero">
            <div class="hero-eyebrow">
                FRAUD & RISK MONITORING
            </div>
            <div class="hero-title">{title}</div>
            <div class="hero-description">{description}</div>
            <div class="hero-meta">
                CUSTOMER MONITORING / INVESTIGATION WORKSPACE
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def show_records(title, records, empty_message):
    heading(title)

    if records:
        st.dataframe(
            pd.DataFrame(records),
            width="stretch",
            hide_index=True
        )
    else:
        st.caption(empty_message)


# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:

    st.markdown(
        """
        <div class="brand">RISK INTELLIGENCE</div>
        <div class="brand-sub">CUSTOMER MONITORING</div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("---")

    st.caption("WORKSPACE")

    page = st.radio(
        "Navigation",
        ["Overview", "Investigation"],
        label_visibility="collapsed"
    )

    st.markdown("---")

    st.caption("ASSESSMENT SETTINGS")

    as_of = st.text_input(
        "Assessment timestamp",
        value="2026-11-15T00:00:00"
    )

    limit = st.selectbox(
        "Review queue size",
        [10, 20, 50, 100, 200],
        index=4
    )

    refresh = st.button(
        "↻ Refresh data",
        width="stretch",
        key="refresh_data"
    )

    st.markdown("---")

    st.markdown(
        """
        <div style="font-size:10px;color:#91A9B8;line-height:2;">
        HUMAN-IN-THE-LOOP REVIEW<br>
        DECISION SUPPORT SYSTEM<br><br>
        VERSION 1.0.0
        </div>
        """,
        unsafe_allow_html=True
    )


# =====================================================
# LOAD REVIEW QUEUE
# =====================================================

settings_changed = (
    st.session_state.get("loaded_as_of") != as_of
    or st.session_state.get("loaded_limit") != limit
)

should_load = (
    refresh
    or "review_queue" not in st.session_state
    or settings_changed
)

if should_load:

    try:
        with st.spinner("Retrieving risk intelligence data..."):

            result = api_get(
                "/review-queue",
                as_of=as_of,
                limit=limit
            )

        st.session_state["review_queue"] = result["review_queue"]
        st.session_state["loaded_as_of"] = as_of
        st.session_state["loaded_limit"] = limit

        st.session_state.pop("customer_detail", None)

        if refresh:
            st.success("Review queue refreshed successfully.")

    except RuntimeError as error:
        st.error(str(error))

    except (
        requests.exceptions.RequestException,
        KeyError,
        ValueError
    ):
        st.error(
            "Could not load review queue. "
            "Check the API connection and authentication configuration."
        )


queue = st.session_state.get("review_queue", [])
loaded_as_of = st.session_state.get("loaded_as_of", as_of)


# =====================================================
# OVERVIEW PAGE
# =====================================================

if page == "Overview":

    hero(
        "See the signals.<br><em>Prioritize what matters.</em>",
        "Identify unusual activity patterns and prioritize customer "
        "investigations through transparent risk indicators and supporting evidence."
    )

    if not queue:

        st.warning(
            "No review queue data available. "
            "Check the API connection and refresh."
        )

    else:

        priorities = [
            get_priority(item["risk_score"])
            for item in queue
        ]

        counts = {
            level: priorities.count(level)
            for level in ["High", "Medium", "Low"]
        }

        anomalies = sum(
            bool(item["is_anomaly"])
            for item in queue
        )

        section_title(
            "PORTFOLIO OVERVIEW",
            "Risk at a glance"
        )

        st.caption(
            f"Assessment timestamp: {loaded_as_of}"
        )

        cards = [
            (
                "CUSTOMERS IN QUEUE",
                len(queue),
                "Ranked by rule-based risk score"
            ),
            (
                "HIGH PRIORITY",
                counts["High"],
                "Risk score 60 and above"
            ),
            (
                "MEDIUM PRIORITY",
                counts["Medium"],
                "Risk score 40 to below 60"
            ),
            (
                "ANOMALIES DETECTED",
                anomalies,
                "Isolation Forest indicators"
            )
        ]

        for column, (label, number, note) in zip(
            st.columns(4), cards
        ):

            column.markdown(
                f"""
                <div class="card">
                    {label}
                    <b>{number}</b>
                    {note}
                </div>
                """,
                unsafe_allow_html=True
            )

        st.write("")

        # PRIORITY DISTRIBUTION

        section_title(
            "RISK ANALYTICS",
            "Priority distribution"
        )

        chart_data = pd.DataFrame({
            "Priority": ["High", "Medium", "Low"],
            "Customers": [
                counts["High"],
                counts["Medium"],
                counts["Low"]
            ]
        })

        chart = alt.Chart(chart_data).mark_bar(
            color="#376C91",
            cornerRadiusTopLeft=5,
            cornerRadiusTopRight=5
        ).encode(
            x=alt.X(
                "Priority:N",
                sort=["High", "Medium", "Low"],
                title=None
            ),
            y=alt.Y(
                "Customers:Q",
                title="Number of customers"
            ),
            tooltip=["Priority", "Customers"]
        ).properties(
            height=260
        )

        st.altair_chart(
            chart,
            width="stretch"
        )

        st.caption(
            "Distribution is based on the customers currently displayed "
            "in the review queue."
        )

        st.write("")

        # REVIEW QUEUE

        section_title(
            "INVESTIGATION WORKSPACE",
            "Customer review queue"
        )

        st.caption(
            "Customers are ranked by rule-based risk score. "
            "Priority thresholds are heuristic, not validated fraud classifications."
        )

        table = pd.DataFrame([
            {
                "Rank": rank,
                "Customer ID": item["customer_id"],
                "Risk Score": item["risk_score"],
                "Priority": get_priority(item["risk_score"]),
                "Anomaly": (
                    "Detected"
                    if item["is_anomaly"]
                    else "Not detected"
                ),
                "Risk Reasons": ", ".join(
                    item["risk_reasons"]
                )
            }
            for rank, item in enumerate(queue, start=1)
        ])

        st.dataframe(
            table,
            width="stretch",
            hide_index=True,
            column_config={
                "Risk Score": st.column_config.ProgressColumn(
                    "Risk Score",
                    min_value=0,
                    max_value=100,
                    format="%d/100"
                )
            }
        )

        st.caption(
            "Anomaly indicators identify unusual patterns, "
            "not confirmed fraudulent activity."
        )


# =====================================================
# INVESTIGATION PAGE
# =====================================================

elif page == "Investigation":

    hero(
        "Understand the evidence.<br><em>Review the activity.</em>",
        "Examine customer risk indicators and supporting login "
        "and transaction records before making an investigation decision."
    )

    if not queue:

        st.warning(
            "Review queue is empty. Return to Overview and refresh data."
        )

    else:

        section_title(
            "CUSTOMER LOOKUP",
            "Select a customer"
        )

        customer_ids = [
            item["customer_id"]
            for item in queue
        ]

        selected = st.selectbox(
            "Customer ID",
            customer_ids
        )

        if st.button(
            "Retrieve investigation details",
            type="primary"
        ):

            st.session_state.pop("customer_detail", None)

            try:
                with st.spinner("Retrieving customer evidence..."):

                    detail = api_get(
                        f"/customers/{quote(str(selected), safe='')}",
                        as_of=loaded_as_of
                    )

                st.session_state["customer_detail"] = detail

            except RuntimeError as error:
                st.error(str(error))

            except (
                requests.exceptions.RequestException,
                KeyError,
                ValueError
            ):
                st.error(
                    "Unable to retrieve customer details. "
                    "Check the API connection and authentication configuration."
                )

        detail = st.session_state.get("customer_detail")

        if (
            detail
            and str(detail["customer_id"]) == str(selected)
        ):

            risk = detail["risk_assessment"]
            features = detail["features"]

            priority = get_priority(
                risk["risk_score"]
            )

            st.divider()

            st.markdown(
                f"""
                <div class="customer">
                    <div class="customer-id">
                        CUSTOMER INVESTIGATION / {escape(str(detail['customer_id']))}
                    </div>
                    <div class="score">
                        {escape(str(risk['risk_score']))}
                        <span style="font-size:17px;color:#B8C9D2;">/ 100</span>
                    </div>
                    <div class="customer-caption">
                        Rule-based assessment · {escape(str(risk['method_version']))}
                    </div>
                    <br>
                    <span class="tag {priority}">
                        {priority.upper()} PRIORITY
                    </span>
                </div>
                """,
                unsafe_allow_html=True
            )

            section_title(
                "CUSTOMER PROFILE",
                "Activity summary"
            )

            metrics = [
                (
                    "Account age",
                    f"{features['account_age_days']} days"
                ),
                (
                    "Failed logins",
                    features["failed_login_count"]
                ),
                (
                    "Unique devices",
                    features["unique_device_count"]
                ),
                (
                    "Transactions",
                    features["transaction_count"]
                )
            ]

            for column, (label, value) in zip(
                st.columns(4), metrics
            ):

                column.metric(label, value)

            st.metric(
                "Total transaction amount",
                f"Rp {features['total_transaction_amount']:,.2f}"
            )

            st.write("")

            section_title(
                "RISK ASSESSMENT",
                "Observed indicators"
            )

            if risk["risk_reasons"]:

                for reason in risk["risk_reasons"]:
                    st.markdown(f"- `{escape(str(reason))}`")

            else:

                st.success(
                    "No configured rule-based risk indicators."
                )

            st.write("")

            show_records(
                "Login activity",
                detail["login_evidence"],
                "No login records before the assessment cutoff."
            )

            st.write("")

            show_records(
                "Transaction history",
                detail["transaction_evidence"],
                "No transaction records before the assessment cutoff."
            )

            st.write("")

            st.info(
                "Risk scores and anomaly indicators support investigation "
                "prioritization only. They do not establish that a customer "
                "has committed fraud. Final decisions require human review."
            )


# =====================================================
# FOOTER
# =====================================================

st.markdown("---")

st.markdown(
    """
    <div style="
        text-align:center;
        color:#82939E;
        font-size:10px;
        letter-spacing:1px;
        padding:8px 0 15px 0;
    ">
        RISK INTELLIGENCE DASHBOARD
        <br><br>
        DECISION SUPPORT SYSTEM · HUMAN REVIEW REQUIRED
    </div>
    """,
    unsafe_allow_html=True
)
