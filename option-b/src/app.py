
import time
import html
import streamlit as st

from database import get_connection
from retrieval import get_document
from qa import answer_question


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Document Intelligence Workspace",
    page_icon="📑",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ==================================================
# CUSTOM THEME
# ==================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background-color: #FAF9F7;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background-color: #F0E9E2;
    border-right: 1px solid #E5DCD5;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #806A96 !important;
}

/* HEADINGS */

h1, h2, h3,
.section-heading,
.doc-title,
[data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3,
[data-testid="stMarkdownContainer"] h4,
[data-testid="stMarkdownContainer"] h5 {
    color: #806A96 !important;
}

/* MAIN HEADER */

.workspace-header {
    background: linear-gradient(120deg, #E9DFF2, #F0E9E2);
    padding: 24px 28px;
    border: 1px solid #E3D8E9;
    border-radius: 16px;
    margin-bottom: 22px;
}

.workspace-header h1 {
    color: #806A96 !important;
    font-size: 27px;
    font-weight: 800;
    margin: 0;
}

.workspace-header p {
    color: #655A6D;
    font-size: 13px;
    margin: 7px 0 0 0;
}

/* SECTION HEADINGS */

.section-heading {
    font-size: 22px;
    font-weight: 700;
    margin-bottom: 5px;
}

.section-description {
    color: #928697;
    font-size: 13px;
    margin-bottom: 18px;
}

/* DOCUMENT CARDS */

.document-card {
    background: #FFFFFF;
    border: 1px solid #E9E1E8;
    border-radius: 13px;
    padding: 14px;
    margin-bottom: 10px;
}

.document-card-selected {
    background: #F1EAF6;
    border: 1px solid #BBA9CE;
    border-radius: 13px;
    padding: 14px;
    margin-bottom: 10px;
}

.doc-title {
    font-size: 14px;
    font-weight: 700;
}

.doc-meta {
    color: #928697;
    font-size: 11px;
    margin-top: 5px;
}

/* DOCUMENT PREVIEW */

.preview-panel {
    background: #FFFFFF;
    border: 1px solid #E9E1E8;
    border-radius: 15px;
    padding: 20px;
}

.preview-label {
    color: #928697;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.7px;
}

.source-label {
    color: #806A96;
    background: #F0EAF5;
    padding: 5px 9px;
    border-radius: 7px;
    font-size: 11px;
    display: inline-block;
    margin: 3px;
}

/* BUTTONS */

.stButton > button {
    border-radius: 9px;
    border-color: #DCCFE7;
}

.stButton > button[kind="primary"] {
    background-color: #806A96;
    color: #FFFFFF;
    border-color: #806A96;
}

.stButton > button[kind="primary"]:hover {
    background-color: #6D587F;
    border-color: #6D587F;
    color: #FFFFFF;
}

/* CHAT INTRO */

.chat-intro {
    background: linear-gradient(120deg, #EEE7F4, #F5EFE8);
    border: 1px solid #E2D7EC;
    border-radius: 16px;
    padding: 18px;
    color: #51415F;
    margin-bottom: 18px;
}

/* CHAT ROWS */

div.chat-user-row,
div.chat-assistant-row {
    display: flex !important;
    width: 100% !important;
    align-items: flex-start !important;
    margin: 8px 0 !important;
    padding: 0 !important;
    box-sizing: border-box !important;
}

div.chat-user-row {
    justify-content: flex-end !important;
}

div.chat-assistant-row {
    justify-content: flex-start !important;
}

/* USER BUBBLE */

div.chat-user-bubble {
    display: flex !important;
    flex-direction: column !important;
    align-items: flex-end !important;
    flex: 0 1 auto !important;
    width: fit-content !important;
    max-width: min(55%, 420px) !important;
    min-width: 0 !important;
    height: auto !important;
    min-height: 0 !important;
    margin: 0 !important;
    box-sizing: border-box !important;

    background: #806A96;
    color: #FFFFFF !important;

    padding: 9px 13px !important;
    border-radius: 17px 17px 4px 17px;

    font-size: 13px;
    line-height: 1.45;
    text-align: left !important;
    overflow-wrap: anywhere;
    white-space: pre-wrap;
}

/* ASSISTANT BUBBLE */

div.chat-assistant-bubble {
    display: block !important;
    flex: 0 1 auto !important;
    width: fit-content !important;
    max-width: min(45%, 360px) !important;
    min-width: 0 !important;
    height: auto !important;
    min-height: 0 !important;
    margin: 0 !important;
    box-sizing: border-box !important;

    background: #FFFFFF;
    color: #403747 !important;
    border: 1px solid #E6DDEB;

    padding: 10px 13px !important;
    border-radius: 17px 17px 17px 4px;

    font-size: 13px;
    line-height: 1.5;
    text-align: left !important;
    overflow-wrap: anywhere;
    white-space: pre-wrap;
}

div.chat-assistant-bubble b {
    color: #806A96 !important;
}

/* INSUFFICIENT EVIDENCE */

div.no-evidence {
    display: block !important;
    width: fit-content !important;
    max-width: min(75%, 620px) !important;
    box-sizing: border-box !important;

    background: #F8F1E9;
    color: #65513F !important;
    border: 1px solid #EDE0D1;
    border-radius: 14px 14px 14px 4px;

    padding: 14px 17px;
    line-height: 1.65;
    text-align: left !important;
}

/* CITATIONS */

.chat-citation {
    display: inline-block;
    background: #F0EAF5;
    color: #705681 !important;
    border: 1px solid #E3D8EC;

    padding: 6px 10px;
    border-radius: 8px;

    font-size: 11px;
    font-weight: 600;
    margin: 3px 4px 3px 0;
}

/* TYPING INDICATOR */

.typing-bubble {
    background: #FFFFFF;
    border: 1px solid #E9E1E8;
    border-radius: 14px 14px 14px 4px;

    padding: 11px 15px;

    display: inline-flex;
    align-items: center;
    gap: 6px;

    color: #806A96;
    font-size: 13px;
}

.typing-dot {
    width: 7px;
    height: 7px;
    background: #806A96;
    border-radius: 50%;
    animation: typing 1.2s infinite ease-in-out;
}

.typing-dot:nth-child(2) {
    animation-delay: 0.2s;
}

.typing-dot:nth-child(3) {
    animation-delay: 0.4s;
}

@keyframes typing {
    0%, 60%, 100% {
        transform: translateY(0);
        opacity: 0.4;
    }
    30% {
        transform: translateY(-5px);
        opacity: 1;
    }
}

/* DOCUMENT CONTENT READABILITY */

[data-testid="stTextArea"] textarea {
    background-color: #FFFFFF !important;
    color: #40364A !important;
    border: 1px solid #D8CBE3 !important;
    border-radius: 12px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 14px !important;
    line-height: 1.8 !important;
    -webkit-text-fill-color: #40364A !important;
    opacity: 1 !important;
}

/* FOOTER */

.workspace-footer {
    color: #93869A;
    text-align: center;
    font-size: 11px;
    padding: 15px 0;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# ROLE ACCESS
# ==================================================

ROLE_ACCESS = {
    "viewer": ["public"],
    "analyst": ["public", "internal"],
    "compliance_officer": [
        "public",
        "internal",
        "restricted",
    ],
}


# ==================================================
# SUGGESTED QUESTIONS
# ==================================================

SUGGESTED_QUESTIONS = {
    "viewer": [
        {
            "question": "Are employees entitled to annual leave?",
            "query": "annual leave",
        },
        {
            "question": "When should employees submit leave requests?",
            "query": "three working days",
        },
        {
            "question": "Who approves leave requests?",
            "query": "reviewing and approving leave requests",
        },
        {
            "question": "Can employees request emergency leave?",
            "query": "emergency leave requests",
        },
        {
            "question": "Why should employees coordinate planned leave?",
            "query": "minimize operational disruption",
        },
    ],
    "analyst": [
        {
            "question": "What security method must employees use?",
            "query": "multi-factor authentication",
        },
        {
            "question": "When must security incidents be reported?",
            "query": "within 24 hours",
        },
        {
            "question": "How should employees protect personal data?",
            "query": "unauthorized parties",
        },
        {
            "question": "How long should customer records be retained?",
            "query": "applicable regulations and business needs",
        },
        {
            "question": "What must vendors complete before accessing company systems?",
            "query": "security assessment",
        },
    ],
    "compliance_officer": [
        {
            "question": "What approval is required for high-value expenses?",
            "query": "IDR 50,000,000",
        },
        {
            "question": "Who maintains financial approval records?",
            "query": "maintaining approval records",
        },
        {
            "question": "What must compliance officers document during reviews?",
            "query": "document all findings",
        },
        {
            "question": "Who handles escalated policy violations?",
            "query": "Compliance Manager",
        },
        {
            "question": "What authorization do vendors need before accessing company systems?",
            "query": "documented authorization",
        },
    ],
}


# ==================================================
# DATABASE FUNCTIONS
# ==================================================

def get_accessible_documents(selected_role):

    allowed_levels = ROLE_ACCESS[selected_role]
    placeholders = ", ".join("?" for _ in allowed_levels)

    connection = get_connection()

    try:
        rows = connection.execute(
            f"""
            SELECT
                doc_id,
                title,
                access_level,
                effective_date,
                version
            FROM documents
            WHERE access_level IN ({placeholders})
            ORDER BY doc_id
            """,
            allowed_levels,
        ).fetchall()

        return rows

    finally:
        connection.close()


def get_accessible_obligations(selected_role):

    allowed_levels = ROLE_ACCESS[selected_role]
    placeholders = ", ".join("?" for _ in allowed_levels)

    connection = get_connection()

    try:
        rows = connection.execute(
            f"""
            SELECT
                d.doc_id,
                d.title,
                d.access_level,
                c.section_ref,
                o.obligation_type,
                o.obligation_text,
                o.responsible_party,
                o.action,
                o.deadline,
                o.confidence
            FROM obligations o
            JOIN clauses c ON c.clause_id = o.clause_id
            JOIN documents d ON d.doc_id = c.doc_id
            WHERE d.access_level IN ({placeholders})
            ORDER BY d.doc_id, c.section_ref
            """,
            allowed_levels,
        ).fetchall()

        return rows

    finally:
        connection.close()


# ==================================================
# INITIALIZE SESSION STATE
# ==================================================

if "workspace_page" not in st.session_state:
    st.session_state.workspace_page = "Documents"

if "selected_document_id" not in st.session_state:
    st.session_state.selected_document_id = None

if "selected_obligation" not in st.session_state:
    st.session_state.selected_obligation = None

if "workspace_messages" not in st.session_state:
    st.session_state.workspace_messages = []

if "workspace_role" not in st.session_state:
    st.session_state.workspace_role = "viewer"

if "pending_question" not in st.session_state:
    st.session_state.pending_question = None


# ==================================================
# SIDEBAR
# ==================================================

st.sidebar.markdown(
    """
    <div style="padding: 12px 0 20px 0;">
        <div style="
            color:#806A96;
            font-size:23px;
            font-weight:800;
        ">
             DOCUMENT WORKSPACE
        </div>
        <div style="
            color:#877B8D;
            font-size:10px;
            letter-spacing:1px;
        ">
            REGULATORY INTELLIGENCE
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.sidebar.markdown("### Workspace")

page = st.sidebar.radio(
    "Navigation",
    [
        "Documents",
        "Obligation Explorer",
        "Ask a Question",
    ],
    index=[
        "Documents",
        "Obligation Explorer",
        "Ask a Question",
    ].index(st.session_state.workspace_page),
    label_visibility="collapsed",
)

st.session_state.workspace_page = page

st.sidebar.markdown("---")

st.sidebar.markdown("### Access Role")

role = st.sidebar.selectbox(
    "Choose your role",
    [
        "viewer",
        "analyst",
        "compliance_officer",
    ],
    format_func=lambda value: value.replace(
        "_", " "
    ).title(),
)

# Clear chat and selections when role changes.

if st.session_state.workspace_role != role:

    st.session_state.workspace_messages = []
    st.session_state.selected_document_id = None
    st.session_state.selected_obligation = None
    st.session_state.pending_question = None
    st.session_state.workspace_role = role

st.sidebar.markdown("---")

st.sidebar.markdown("### Available Permissions")

for level in ROLE_ACCESS[role]:
    st.sidebar.markdown(
        f"✓ {level.title()} documents"
    )

st.sidebar.markdown("---")

st.sidebar.caption(
    "Document Intelligence Workspace"
)


# ==================================================
# LOAD ACCESSIBLE DATA
# ==================================================

documents = get_accessible_documents(role)
obligations = get_accessible_obligations(role)

# Ensure selected document is still accessible.

accessible_ids = [doc[0] for doc in documents]

if st.session_state.selected_document_id not in accessible_ids:
    st.session_state.selected_document_id = (
        accessible_ids[0] if accessible_ids else None
    )


# ==================================================
# WORKSPACE HEADER
# ==================================================

st.markdown(
    """
    <div class="workspace-header">
        <h1>Document Intelligence Workspace</h1>
        <p>
            Explore policy documents, identify obligations,
            and retrieve traceable information.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)


# ==================================================
# DOCUMENT LIBRARY
# ==================================================

if page == "Documents":

    st.markdown(
        '<div class="section-heading">Documents</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="section-description">'
        'Browse and preview documents available to your role.'
        '</div>',
        unsafe_allow_html=True,
    )

    if not documents:

        st.info("No accessible documents found.")

    else:

        document_list, document_preview = st.columns(
            [0.85, 1.5],
            gap="large",
        )

        # CENTER PANEL: DOCUMENT LIST

        with document_list:

            st.markdown("#### Document Library")

            st.caption(
                f"{len(documents)} accessible documents"
            )

            for doc in documents:

                doc_id = doc[0]
                title = doc[1]
                access_level = doc[2]

                selected = (
                    st.session_state.selected_document_id
                    == doc_id
                )

                if selected:
                    st.markdown(
                        f"""
                        <div class="document-card-selected">
                            <div class="doc-title">
                                📄 {html.escape(title)}
                            </div>
                            <div class="doc-meta">
                                {html.escape(doc_id)} ·
                                {html.escape(access_level.title())}
                                · Selected
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                else:
                    st.markdown(
                        f"""
                        <div class="document-card">
                            <div class="doc-title">
                                📄 {html.escape(title)}
                            </div>
                            <div class="doc-meta">
                                {html.escape(doc_id)} ·
                                {html.escape(access_level.title())}
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                if st.button(
                    "Open document",
                    key=f"open_{doc_id}",
                    use_container_width=True,
                    type=(
                        "primary"
                        if selected
                        else "secondary"
                    ),
                ):

                    st.session_state.selected_document_id = doc_id
                    st.rerun()

        # RIGHT PANEL: DOCUMENT PREVIEW

        with document_preview:

            selected_id = st.session_state.selected_document_id

            document_metadata = next(
                (
                    doc for doc in documents
                    if doc[0] == selected_id
                ),
                None,
            )

            if document_metadata:

                document = get_document(
                    selected_id,
                    role,
                )

                if document:

                    st.markdown("#### Document Preview")

                    st.markdown(
                        f"""
                        <div class="preview-panel">
                            <div class="preview-label">
                                DOCUMENT TITLE
                            </div>
                            <div class="doc-title"
                                style="font-size:19px; margin-top:7px;">
                                {html.escape(document_metadata[1])}
                            </div>
                            <br>
                            <span class="source-label">
                                {html.escape(document_metadata[0])}
                            </span>
                            <span class="source-label">
                                {html.escape(document_metadata[2].title())}
                            </span>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                    st.markdown("##### Document Information")

                    info_col1, info_col2 = st.columns(2)

                    with info_col1:
                        st.caption("Effective Date")
                        st.write(document_metadata[3])

                    with info_col2:
                        st.caption("Version")
                        st.write(document_metadata[4])

                    st.markdown("##### Original Document Content")

                    st.text_area(
                        "Document content",
                        value=document["content"],
                        height=390,
                        disabled=True,
                        label_visibility="collapsed",
                    )

                else:
                    st.error("Document access denied.")

            else:
                st.info("Select a document to preview.")


# ==================================================
# OBLIGATION EXPLORER
# ==================================================

elif page == "Obligation Explorer":

    st.markdown(
        '<div class="section-heading">Obligation Explorer</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="section-description">'
        'Explore extracted obligations and trace each item to its source.'
        '</div>',
        unsafe_allow_html=True,
    )

    if not obligations:

        st.info("No obligations available for this role.")

    else:

        filter_col, count_col = st.columns([1, 2])

        with filter_col:

            selected_type = st.selectbox(
                "Obligation type",
                [
                    "All",
                    "obligation",
                    "prohibition",
                    "permission",
                    "guidance",
                ],
            )

        filtered = [
            item
            for item in obligations
            if selected_type == "All"
            or item[4] == selected_type
        ]

        with count_col:
            st.markdown(
                f"**{len(filtered)} obligations available**"
            )

        obligation_list, obligation_preview = st.columns(
            [0.85, 1.5],
            gap="large",
        )

        with obligation_list:

            st.markdown("#### Extracted Items")

            for index, item in enumerate(filtered):

                doc_id = item[0]
                section = item[3]
                obligation_type = item[4]

                selected = (
                    st.session_state.selected_obligation == index
                )

                st.markdown(
                    f"""
                    <div class="document-card{'-selected' if selected else ''}">
                        <div class="doc-title">
                            {html.escape(doc_id)} ·
                            Section {html.escape(section)}
                        </div>
                        <div class="doc-meta">
                            {html.escape(obligation_type.title())}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                if st.button(
                    "View obligation",
                    key=f"obligation_{index}",
                    use_container_width=True,
                ):
                    st.session_state.selected_obligation = index
                    st.rerun()

        with obligation_preview:

            selected_index = st.session_state.selected_obligation

            if (
                selected_index is not None
                and selected_index < len(filtered)
            ):

                item = filtered[selected_index]

                st.markdown("#### Obligation Details")

                st.markdown("**Original source wording**")
                st.write(item[5])

                st.divider()

                st.caption("DOCUMENT")
                st.write(item[1])

                st.caption("OBLIGATION TYPE")
                st.write(item[4].title())

                detail_col1, detail_col2 = st.columns(2)

                with detail_col1:
                    st.caption("RESPONSIBLE PARTY")
                    st.write(item[6] or "Not identified")

                with detail_col2:
                    st.caption("DEADLINE")
                    st.write(item[8] or "Not specified")

                st.caption("EXTRACTED ACTION")
                st.write(item[7])

                st.caption("EXTRACTION CONFIDENCE")
                st.progress(float(item[9]))
                st.caption(f"{float(item[9]):.0%}")

                st.markdown(
                    f"""
                    <span class="source-label">
                        {html.escape(item[0])} ·
                        Section {html.escape(item[3])}
                    </span>
                    """,
                    unsafe_allow_html=True,
                )

            else:

                st.info(
                    "Select an obligation to view its details."
                )


# ==================================================
# ASK A QUESTION
# ==================================================

elif page == "Ask a Question":

    st.markdown(
        '<div class="section-heading">Ask a Question</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="chat-intro">
            <b>✦ Document Assistant</b><br><br>
            Ask questions about policy documents and compliance
            requirements available to your current role.
            <br><br>
            <small>
                Answers are based on retrieved source clauses
                and include citations when evidence is available.
            </small>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ------------------------------------------
    # SUGGESTED QUESTIONS
    # ------------------------------------------

    st.markdown("#### Suggested Questions")

    st.caption(
        "Choose a question to explore the documents available to your role."
    )

    suggested_questions = SUGGESTED_QUESTIONS[role]
    question_columns = st.columns(2)

    for index, item in enumerate(suggested_questions):

        with question_columns[index % 2]:

            if st.button(
                item["question"],
                key=f"suggested_{role}_{index}",
                use_container_width=True,
            ):

                st.session_state.pending_question = item
                st.rerun()

    # ------------------------------------------
    # DISPLAY CONVERSATION HISTORY
    # ------------------------------------------

    for message in st.session_state.workspace_messages:

        if message["role"] == "user":

            safe_content = html.escape(message["content"])

            st.markdown(
                f"""
                <div class="chat-user-row">
                    <div class="chat-user-bubble">
                        {safe_content}
                        <div class="chat-user-meta">
                            You
                        </div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        else:

            if message.get("insufficient"):

                st.markdown(
                    """
                    <div class="chat-assistant-row">
                        <div class="no-evidence">
                            <b>Document Assistant</b>
                            <br><br>
                            <b>Sorry, I couldn't find enough information.</b>
                            <br><br>
                            I couldn't find relevant evidence in the
                            documents available to your current role.
                            Please try a more specific question.
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            else:

                safe_content = html.escape(message["content"])

                st.markdown(
                    f"""
                    <div class="chat-assistant-row">
                        <div class="chat-assistant-bubble">
                            <b>Document Assistant</b>
                            <br>
                            {safe_content}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                if message.get("citations"):

                    st.markdown("**Source citations**")

                    for citation in message["citations"]:

                        safe_citation = html.escape(citation)

                        st.markdown(
                            f"""
                            <span class="chat-citation">
                                📄 {safe_citation}
                            </span>
                            """,
                            unsafe_allow_html=True,
                        )

                if message.get("evidence"):

                    with st.expander("View source evidence"):

                        for evidence in message["evidence"]:

                            safe_doc_id = html.escape(
                                evidence["doc_id"]
                            )

                            safe_section = html.escape(
                                evidence["section_ref"]
                            )

                            st.markdown(
                                f"**{safe_doc_id} · Section {safe_section}**"
                            )

                            st.write(evidence["source_text"])

    # ------------------------------------------
    # CHAT INPUT
    # ------------------------------------------

    typed_question = st.chat_input(
        "Ask about policies or obligations..."
    )

    selected_question = st.session_state.pending_question

    if selected_question is not None:

        question = selected_question["question"]
        search_query = selected_question["query"]

        st.session_state.pending_question = None

    else:

        question = typed_question
        search_query = typed_question

    if question:

        safe_question = html.escape(question)

        # USER QUESTION

        st.markdown(
            f"""
            <div class="chat-user-row">
                <div class="chat-user-bubble">
                    {safe_question}
                    <div class="chat-user-meta">
                        You
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # ASSISTANT TYPING INDICATOR

        typing_placeholder = st.empty()

        typing_placeholder.markdown(
            """
            <div class="chat-assistant-row">
                <div class="typing-bubble">
                    <span>Searching documents</span>
                    <span class="typing-dot"></span>
                    <span class="typing-dot"></span>
                    <span class="typing-dot"></span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        try:

            time.sleep(0.4)

            result = answer_question(search_query, role)

            typing_placeholder.empty()

            insufficient = not result["citations"]

            # ----------------------------------
            # ASSISTANT RESPONSE
            # ----------------------------------

            if insufficient:

                st.markdown(
                    """
                    <div class="chat-assistant-row">
                        <div class="no-evidence">
                            <b>Document Assistant</b>
                            <br><br>
                            <b>Sorry, I couldn't find enough information.</b>
                            <br><br>
                            I couldn't find relevant evidence in the
                            documents available to your current role.
                            Please try a more specific question.
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            else:

                safe_answer = html.escape(result["answer"])

                st.markdown(
                    f"""
                    <div class="chat-assistant-row">
                        <div class="chat-assistant-bubble">
                            <b>Document Assistant</b>
                            <br>
                            {safe_answer}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                st.markdown("**Source citations**")

                for citation in result["citations"]:

                    safe_citation = html.escape(citation)

                    st.markdown(
                        f"""
                        <span class="chat-citation">
                            📄 {safe_citation}
                        </span>
                        """,
                        unsafe_allow_html=True,
                    )

                if result["evidence"]:

                    with st.expander("View source evidence"):

                        for evidence in result["evidence"]:

                            safe_doc_id = html.escape(
                                evidence["doc_id"]
                            )

                            safe_section = html.escape(
                                evidence["section_ref"]
                            )

                            st.markdown(
                                f"**{safe_doc_id} · Section {safe_section}**"
                            )

                            st.write(evidence["source_text"])

            # ----------------------------------
            # SAVE CONVERSATION
            # ----------------------------------

            st.session_state.workspace_messages.append({
                "role": "user",
                "content": question,
            })

            st.session_state.workspace_messages.append({
                "role": "assistant",
                "content": result["answer"],
                "citations": result["citations"],
                "evidence": result["evidence"],
                "insufficient": insufficient,
            })

        except Exception:

            typing_placeholder.empty()

            st.error(
                "Something went wrong while searching "
                "the documents. Please try again."
            )

            st.session_state.workspace_messages.append({
                "role": "user",
                "content": question,
            })

            st.session_state.workspace_messages.append({
                "role": "assistant",
                "content": "Search failed.",
                "citations": [],
                "evidence": [],
                "insufficient": True,
            })


# ==================================================
# FOOTER
# ==================================================

st.markdown("---")

st.markdown(
    """
    <div class="workspace-footer">
        Document Intelligence Workspace
        <br>
        Regulatory Intelligence · Traceable Sources · Role-Based Access
    </div>
    """,
    unsafe_allow_html=True,
)
