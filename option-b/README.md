<div align="center">

# Regulatory & Document Intelligence

**Turning Regulatory Documents into Accessible, Traceable Intelligence.**

A role-aware document intelligence workspace for document exploration, obligation extraction, and evidence-grounded question answering.

<br>

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Application-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?style=flat-square&logo=sqlite&logoColor=white)
![Project](https://img.shields.io/badge/Project-Technical%20Assessment-6C63FF?style=flat-square)

</div>

---

## Overview

Regulatory & Document Intelligence is a lightweight application designed to simplify how users interact with structured regulatory and business documents.

The application enables users to explore document records, identify important obligations, and retrieve answers supported by relevant document evidence through a centralized workspace.

By combining structured document processing, rule-based obligation extraction, role-based access control, and keyword-based retrieval, the system provides an organized approach to document intelligence while maintaining permission boundaries.

The application uses deterministic processing without an external Large Language Model (LLM), making its behavior reproducible and independent of external model services.

## Key Features

| Feature | Description |
|---|---|
| Document Library | Browse accessible documents and inspect their metadata and content. |
| Obligation Explorer | Explore extracted obligations, prohibitions, permissions, and guidance with supporting document clauses. |
| Question Answering | Ask questions and retrieve relevant source clauses from accessible documents. |
| Role-Based Access Control | Restrict document visibility and retrieval according to predefined user roles. |
| Evidence Traceability | Present supporting document references alongside retrieved answers. |
| Insufficient Evidence Handling | Return an insufficient-evidence response when relevant supporting information cannot be found. |
| Prompt Injection Handling | Treat adversarial instructions inside source documents as untrusted document content. |
| Deadline Extraction | Extract supported deadline and time-frequency expressions from identified clauses. |
| Access Audit Logging | Record document access and retrieval decisions. |

## System Architecture

The application follows a modular architecture that separates document ingestion, obligation extraction, database management, retrieval, question answering, and user interface functionality.

```mermaid
flowchart TD
    A[JSON Document Dataset] --> B[Document Ingestion]
    B --> C[(SQLite Database)]
    C --> D[Obligation Extraction]
    D --> C

    C --> E[Streamlit Workspace]
    E --> F[Role Selection]
    F --> G[Permission-Aware Retrieval]

    G --> H[Document Library]
    G --> I[Obligation Explorer]
    G --> J[Question Answering]

    J --> K[Keyword-Based Retrieval]
    K --> L[Relevant Source Evidence]
    L --> M[Grounded Answer and Citations]

    G --> N[Access Audit Log]
```

### Application Workflow

1. **Document Ingestion**
   - Load structured fictional documents from the JSON dataset.
   - Validate document metadata, access levels, and numbered clauses.
   - Extract individual clauses and assign stable section references.
   - Store valid documents and clauses in the SQLite database.

2. **Obligation Extraction**
   - Process stored document clauses using predefined linguistic patterns.
   - Identify four clause categories: obligation, prohibition, permission, and guidance.
   - Extract relevant information, including source wording, responsible party, action, and supported deadline expressions.
   - Store extracted results with source references and confidence values.

3. **Role-Aware Retrieval**
   - Determine accessible document levels based on the selected role.
   - Apply access restrictions at the database retrieval layer.
   - Return only clauses from documents permitted for the selected role.

4. **Question Answering**
   - Extract keywords from the user's question.
   - Retrieve relevant accessible clauses using keyword-based matching.
   - Present retrieved source clauses with document and section citations.
   - Return an insufficient-evidence response when no qualifying evidence is found.

5. **Access Audit Logging**
   - Record access and retrieval decisions.
   - Maintain records of allowed and denied document access attempts.

## Role-Based Access Control

The application uses three predefined roles with different document access permissions.

| Role | Accessible Document Levels |
|---|---|
| Viewer | Public |
| Analyst | Public, Internal |
| Compliance Officer | Public, Internal, Restricted |

Access restrictions are applied during retrieval rather than relying only on interface visibility.

When a user selects a role, document browsing, obligation exploration, and question answering are restricted according to the corresponding access level.

**Note:** Role selection is implemented as a demonstration mechanism. The application does not include enterprise authentication or identity verification.

## Obligation Classification

The extraction component uses predefined regular-expression patterns to identify common normative language.

| Category | Example Keywords | Interpretation |
|---|---|---|
| Obligation | Must, Shall | A required action |
| Prohibition | Must not, Shall not | An action that is not permitted |
| Permission | May | An allowed action |
| Guidance | Should | A recommended action |

The application prioritizes prohibition patterns before general obligation patterns to avoid classifying negative requirements as ordinary obligations.

The extraction process also attempts to identify supported deadline and time-frequency expressions, such as:

- Within a specified number of hours.
- A specified number of working days before an event.
- Once every specified period.
- At least annually.
- Immediately.

The extraction results are rule-based and depend on the wording patterns implemented in the application.

## Technology Stack

| Component | Technology | Purpose |
|---|---|---|
| Programming Language | Python | Application logic and data processing |
| User Interface | Streamlit | Interactive document intelligence workspace |
| Database | SQLite | Persistent storage for documents, clauses, obligations, and access audit records |
| Document Format | JSON | Structured synthetic document dataset |
| Text Processing | Regular Expressions | Clause classification and information extraction |
| Retrieval | Keyword-Based Matching | Retrieve relevant document clauses |
| Testing | Pytest | Automated functional and negative-case testing |

## Project Structure

```text
option-b/
│
├── data/
│   └── documents.json
│
├── evidence/
│   ├── access_control_results.txt
│   ├── extraction_results.txt
│   ├── ingestion_results.txt
│   ├── ingestion_second_run.txt
│   ├── insufficient_evidence.txt
│   ├── persistence_check.txt
│   ├── prompt_injection_results.txt
│   └── test_results.txt
│
├── src/
│   ├── app.py
│   ├── database.py
│   ├── extraction.py
│   ├── ingestion.py
│   ├── qa.py
│   ├── retrieval.py
│   │
│   └── tests/
│       ├── test_extraction.py
│       └── test_retrieval.py
│
├── .gitignore
├── README.md
└── requirements.txt
```

## Core Components

### 1. Document Ingestion (`ingestion.py`)

Responsible for loading and validating the synthetic document dataset.

Main responsibilities:
- Validate document metadata and required fields.
- Validate document access levels.
- Identify numbered document clauses.
- Extract stable section references and source positions.
- Store documents and clauses in SQLite.
- Handle repeated ingestion using deterministic identifiers and database upsert operations.

### 2. Database Management (`database.py`)

Provides persistent storage using SQLite.

The database contains the following main tables:

| Table | Purpose |
|---|---|
| `documents` | Stores document metadata and access levels. |
| `clauses` | Stores individual document clauses and source references. |
| `obligations` | Stores extracted clause classifications and related information. |
| `access_audit` | Stores access and retrieval audit records. |

### 3. Obligation Extraction (`extraction.py`)

Identifies and structures relevant information from document clauses.

The extraction process includes:
- Clause classification.
- Source wording preservation.
- Responsible-party extraction.
- Action extraction.
- Supported deadline and time-frequency extraction.
- Structured result generation with source references.

### 4. Role-Aware Retrieval (`retrieval.py`)

Handles permission-aware document retrieval.

Main responsibilities:
- Validate the selected role.
- Determine accessible document levels.
- Apply role restrictions in database queries.
- Retrieve relevant clauses using keyword matching.
- Record access decisions in the audit log.

### 5. Question Answering (`qa.py`)

Provides deterministic, evidence-grounded question answering.

The component:
- Validates incoming questions.
- Retrieves relevant clauses through the retrieval component.
- Presents retrieved source wording with document and section citations.
- Returns an insufficient-evidence response when no qualifying evidence is available.

The current implementation is extractive: it presents relevant source clauses rather than generating a synthesized natural-language answer.

### 6. User Interface (`app.py`)

Provides the interactive Streamlit workspace.

The application includes three main sections:

- **Documents:** Browse accessible documents and inspect their content.
- **Obligation Explorer:** Explore extracted clause categories and their supporting source information.
- **Ask a Question:** Submit questions and inspect retrieved evidence and citations.

## Setup and Installation

### Prerequisites

- Python 3.10 or later.
- pip package installer.

### 1. Clone the Repository

```bash
git clone <repository-url>
cd option-b
```

Replace `<repository-url>` with the actual repository URL.

### 2. Create a Virtual Environment

**Windows PowerShell:**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

## Running the Application

Run the document ingestion process first:

```bash
python src/ingestion.py
```

Run obligation extraction:

```bash
python src/extraction.py
```

Start the Streamlit application from the project root:

```bash
python -m streamlit run src/app.py
```

The application will be available at the local address provided by Streamlit.

## Running Tests

Run the automated test suite from the project root:

```bash
python -m pytest src/tests/ -v
```

### Test Results

<badge color="success">15 tests passed</badge>

The automated test suite covers normal and negative scenarios, including:

| Test Area | Coverage |
|---|---|
| Role Validation | Valid and invalid role handling |
| Document Access | Public, internal, and restricted access boundaries |
| Permission-Aware Retrieval | Retrieval results respect the selected role |
| Question Answering | Relevant evidence and citation handling |
| Insufficient Evidence | Questions without qualifying evidence |
| Prompt Injection | Adversarial instructions treated as document content |
| Deadline Extraction | Supported time expressions and deadline patterns |

## Implementation Results

The current synthetic dataset contains:

| Metric | Result |
|---|---:|
| Synthetic Documents | 6 |
| Processed Clauses | 29 |
| Extracted Obligations and Related Clauses | 21 |
| Skipped Clauses | 8 |
| Defined User Roles | 3 |
| Automated Tests Passed | 15 |

### Obligation Explorer Results

The number of extracted clauses visible to each role differs according to its document access permissions.

| Role | Total Visible Clauses |
|---|---:|
| Compliance Officer | 21 |
| Analyst | 15 |
| Viewer | 3 |

The extracted clause categories are:

| Category | Compliance Officer | Analyst | Viewer |
|---|---:|---:|---:|
| Obligation | 12 | 8 | 1 |
| Prohibition | 2 | 2 | 0 |
| Permission | 4 | 3 | 1 |
| Guidance | 3 | 2 | 1 |
| **Total** | **21** | **15** | **3** |

These results demonstrate that the document and obligation views are filtered according to the configured role permissions.

## Design Decisions

### Deterministic Extraction

Regular-expression-based extraction was selected to provide predictable and explainable results for the limited document formats and normative language patterns in the assessment.

This approach avoids dependency on external LLM services and makes the extraction process reproducible.

### SQLite Persistence

SQLite provides lightweight persistent storage without requiring a separate database server.

It is sufficient for the small synthetic dataset and supports document, clause, obligation, and audit record relationships.

### Retrieval-Time Access Control

Access restrictions are applied within database retrieval queries so that inaccessible document content is not returned to the application layer for the selected role.

### Keyword-Based Retrieval

Keyword matching was selected as a simple and transparent retrieval approach.

It is suitable for demonstrating evidence retrieval and role-aware access control without introducing additional infrastructure such as vector databases or embedding services.

### Extractive Question Answering

The application presents relevant source clauses instead of generating unsupported answers.

This keeps the answer traceable to the available document evidence and supports the insufficient-evidence response when relevant information cannot be retrieved.

### Prompt Injection Handling

Document contents are treated as untrusted data.

Instructions appearing inside a document are not interpreted as application instructions or allowed to override the retrieval and access-control logic.

## Limitations

The application is a technical assessment prototype built using a small fictional dataset. Its current limitations include:

- **Rule-Based Extraction:** Extraction depends on predefined regular-expression patterns and may not recognize every variation of regulatory language.
- **Deadline Recognition:** Only supported deadline and time-frequency patterns are extracted. More complex or ambiguous expressions may not be recognized correctly.
- **Keyword-Based Retrieval:** The retrieval component may miss relevant clauses when users use synonyms or wording that differs from the source documents.
- **Extractive Question Answering:** The application retrieves and presents relevant clauses rather than synthesizing a complete natural-language answer.
- **Confidence Values:** The current confidence value is a fixed implementation value and is not a statistically calibrated probability.
- **Role Selection:** Roles are selected through the interface and are not linked to an authenticated enterprise identity.
- **Audit Scope:** The audit log records access and retrieval decisions but is not a comprehensive enterprise activity-monitoring system.
- **Synthetic Dataset:** The application has only been tested against a small fictional document collection.
- **Document Versioning:** The current implementation does not provide a complete historical document-version management workflow.

The application is intended to demonstrate document processing, evidence traceability, and role-aware retrieval. It is not a production compliance platform and does not claim to provide legal or regulatory advice.

## Future Improvements

Potential improvements include:

- More comprehensive obligation and deadline extraction patterns.
- Improved retrieval using semantic search.
- More detailed source-position display for retrieved evidence.
- Authenticated user identities and centralized role management.
- Document version history and change tracking.
- More extensive extraction validation and reviewer feedback workflows.
- Expanded test coverage using larger and more diverse document collections.

---

<div align="center">

**Regulatory & Document Intelligence**

*An evidence-grounded and role-aware document intelligence prototype.*

</div>