# Sentinel (Data Governance Intelligence)

### Enterprise Data Discovery, PII Classification & Governance Monitoring

**Discover sensitive data. Evaluate governance policies. Maintain accountable human review.**

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-red)
![Database](https://img.shields.io/badge/Database-SQLite-lightgrey)
![Tests](https://img.shields.io/badge/Tests-14%20Passed-success)

---

## Overview

Sentinel is a lightweight data governance application designed to help organizations discover potentially sensitive information across registered data sources.

The application profiles structured datasets, identifies potential Personally Identifiable Information (PII), classifies data sensitivity, and evaluates basic access governance policies.

It also provides a Human-in-the-Loop (HITL) review workflow that allows reviewers to confirm findings, mark false positives, or request further investigation. Review decisions and remediation actions are recorded in an audit trail.

The application uses synthetic datasets and deterministic classification rules to demonstrate a practical and explainable governance workflow.

## Key Features

- **Data Source Registration:** Loads registered datasets and their metadata from a centralized JSON registry.
- **Metadata Discovery:** Identifies missing source metadata, including ownership and descriptions.
- **Data Profiling:** Measures row counts, non-empty values, missing values, missing ratios, and unique values for each column.
- **PII Classification:** Detects potential names, email addresses, phone numbers, and national identification numbers.
- **Ambiguity Handling:** Uses confidence levels to distinguish stronger matches from uncertain detections in free-text columns.
- **Sensitivity Classification:** Assigns detected information to sensitivity categories such as confidential and restricted.
- **Policy Monitoring:** Identifies restricted information exposed through sources with public access levels.
- **Human-in-the-Loop Review:** Allows reviewers to confirm findings, mark false positives, or flag findings for further investigation.
- **Remediation Tracking:** Records remediation actions for confirmed findings.
- **Audit Trail:** Stores reviewer decisions, notes, actions, and timestamps.
- **Persistent Storage:** Uses SQLite to preserve scan results and review history across application sessions.

## Supported Data Sources

Sentinel currently uses four synthetic CSV datasets.

| Data Source | Description | Access Level |
|---|---|---|
| Customer CRM | Customer profiles and contact information | Restricted |
| HR Records | Employee information and contact details | Confidential |
| Orders | Transaction and order reference information | Internal |
| Application Logs | Application events and activity records | Public |

Source registration and metadata are maintained in `data/source_registry.json`.

The registry contains source identifiers, names, file paths, ownership information, descriptions, and access levels.

Some source metadata is intentionally incomplete to demonstrate metadata quality checks.

## System Architecture

```text
                 Registered Data Sources
                           |
                           v
                  Source Registry
                 (source_registry.json)
                           |
                           v
                  Data Discovery
                  and Profiling
                           |
                           v
                   PII Detection
                           |
                           v
                Sensitivity Classification
                           |
                           v
                   Policy Evaluation
                           |
              +------------+------------+
              |                         |
              v                         v
        Governance Findings       Policy Issues
              |                         |
              +------------+------------+
                           |
                           v
                    SQLite Database
                           |
                           v
                  Streamlit Application
                           |
              +------------+------------+
              |            |            |
              v            v            v
          Discovery     Review      Audit Trail
                       Workflow
              |            |
              |            v
              |      Reviewer Decision
              |            |
              |            v
              |      Remediation Action
              |            |
              +------------+
                           |
                           v
                     Audit History
```

## How It Works

### 1. Data Source Registration

The application loads registered data sources from `data/source_registry.json`.

Each source contains:

- Source ID
- Source name
- File path
- Owner
- Description
- Access level

### 2. Data Discovery and Profiling

The discovery process reads each registered CSV file and profiles its columns.

The profiling process calculates:

- Total row count
- Non-empty values
- Missing values
- Missing value ratio
- Unique value count

The application also checks whether important source metadata is missing.

### 3. PII Detection

The classification module uses deterministic rules and pattern matching to identify potential sensitive information.

Supported categories include:

| Category | Detection Approach |
|---|---|
| Personal Name | Recognized column names |
| Email Address | Email pattern matching |
| Phone Number | Phone-related column names and patterns |
| National ID | Explicit identification-number columns and 16-digit patterns |

For ambiguous free-text columns, the application evaluates detected patterns and assigns confidence levels.

A 16-digit number in an unrelated reference-code column is not automatically classified as a national identification number. This helps reduce obvious false positives.

### 4. Sensitivity Classification

Detected information is assigned a sensitivity level based on its category and evidence.

Examples include:

- Confidential: personal names, email addresses, and phone numbers.
- Restricted: national identification numbers.

Classification results are stored as findings without retaining raw sensitive sample values.

### 5. Policy Evaluation

The policy evaluation module checks whether restricted information is detected in a source registered with public access.

When a violation is identified, the application generates a policy issue containing:

- Source ID
- Column name
- Issue description
- Severity
- Recommended action

The current policy implementation demonstrates a basic access-level consistency check. It is not a complete enterprise compliance engine.

### 6. Human-in-the-Loop Review

Reviewers can inspect pending findings and select one of three decisions:

| Decision | Description |
|---|---|
| Confirmed | Confirms the classification and requires a remediation action |
| False Positive | Marks the finding as an incorrect classification |
| Needs Investigation | Flags the finding for additional investigation |

Confirmed findings require a remediation action, such as restricting access.

Reviewer notes and decisions are stored in the database.

### 7. Audit Logging

Every review decision is recorded in the audit log.

The audit trail includes:

- Finding ID
- Review decision
- Review notes
- Remediation action
- Reviewer identifier
- Timestamp

This provides a record of human review activities and supports accountability.

## Application Pages

The Streamlit application provides the following pages:

| Page | Purpose |
|---|---|
| Overview | Displays discovery and review summaries |
| Discovery | Shows registered sources, metadata, profiling results, and PII findings |
| Policy Monitoring | Displays policy issues identified during discovery |
| Classification Review | Supports human review and remediation decisions |
| Audit Trail | Displays historical reviewer decisions and actions |

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| User Interface | Streamlit |
| Database | SQLite |
| Data Processing | Python Standard Library |
| Classification | Regular Expressions and Rule-Based Logic |
| Testing | Pytest |
| Configuration | JSON and Streamlit Secrets |

## Project Structure

```text
option-d/
│
├── data/
│   ├── customer_crm.csv
│   ├── hr_records.csv
│   ├── orders.csv
│   ├── application_logs.csv
│   └── source_registry.json
│
├── evidence/
│   ├── discovery_results.txt
│   ├── false_positive_check.txt
│   ├── policy_test.txt
│   ├── review_and_audit_summary.txt
│   └── test_results.txt
│
├── src/
│   ├── app.py
│   ├── database.py
│   ├── governance.py
│   └── tests/
│       ├── test_governance.py
│       └── test_database.py
│
├── .streamlit/
│   └── secrets.toml
│
├── requirements.txt
└── README.md
```

The `.streamlit/secrets.toml` file is a local configuration file and must not be committed to the repository.

The SQLite database is generated locally when the application initializes.

## Installation and Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd vteki-assessment/option-d
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate the environment:

**Windows PowerShell**

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Reviewer Credentials

Create the local file `.streamlit/secrets.toml`.

Example configuration:

```toml
[reviewers.reviewer01]
name = "reviewer01"
password = "your_password"

[reviewers.reviewer02]
name = "reviewer02"
password = "your_password"
```

Replace the example passwords with your own local credentials.

Do not commit this file or share its contents.

### 5. Run the Application

From the `option-d` directory:

```bash
streamlit run src/app.py
```

The application will open in the browser.

## Running Tests

Run the automated test suite from the `option-d` directory:

```powershell
python -m pytest .\src\tests -v
```

### Test Coverage

The test suite covers:

- Email classification
- Phone number classification
- National identification number classification
- False-positive handling for 16-digit reference codes
- Confidence handling for ambiguous free-text detection
- Policy violations involving restricted data in public sources
- Database initialization
- Scan persistence
- Repeated scan idempotency
- Review decisions
- Invalid review decisions
- Required review information

### Test Results

**14 automated tests passed.**

Detailed test output is available in `evidence/test_results.txt`.

## Evidence

The `evidence/` directory contains supporting outputs from implementation and verification.

| Evidence File | Description |
|---|---|
| `discovery_results.txt` | Source discovery and profiling summary |
| `false_positive_check.txt` | Verification that unrelated 16-digit reference codes are not classified as national IDs |
| `policy_test.txt` | Policy evaluation using a restricted-data test case in a public source |
| `review_and_audit_summary.txt` | Review status counts and audit log summary |
| `test_results.txt` | Automated test execution results |

## Security and Data Handling

The application follows several basic data-handling principles:

- Uses synthetic datasets for demonstration.
- Avoids storing raw sensitive sample values in finding records.
- Separates source metadata from classification findings.
- Requires remediation actions for confirmed findings.
- Records reviewer decisions and actions in an audit log.
- Keeps local reviewer credentials outside the source repository.

The reviewer login is intended for assessment demonstration. It is not a production-grade authentication or enterprise role-based access control system.

## Limitations

This implementation is a lightweight proof of concept and has several limitations:

- Uses synthetic CSV datasets rather than live enterprise integrations.
- Uses deterministic rules and regular expressions instead of advanced machine learning models.
- Classification accuracy depends on column names, patterns, and available data.
- Ambiguous free-text detection may produce false positives or miss sensitive information.
- Confidence levels are rule-based indicators, not statistically calibrated probabilities.
- Policy evaluation currently demonstrates a limited access-level consistency rule.
- Reviewer authentication is configured locally and is not integrated with an enterprise identity provider.
- Remediation actions are recorded but are not automatically executed against source systems.
- The application does not provide full data lineage, automated deletion, or regulatory certification.

## Future Improvements

Potential improvements include:

- Integration with additional structured data sources.
- More advanced PII detection and contextual classification.
- Configurable governance policies.
- Enterprise identity and access management integration.
- Automated remediation workflows.
- Data lineage and source-level monitoring.
- More comprehensive audit and reporting capabilities.

## Responsible Use

Classification findings should be treated as potential indicators that require appropriate validation.

Automated detection does not establish that a dataset is compliant or non-compliant with a particular regulation.

Human review remains important, particularly for ambiguous data and potential false positives.

---

<div align="center">

**Sentinel — Data Discovery, Classification, and Governance Monitoring**

*V-TEKI AI Solution Engineer Candidate Assessment 2027*

</div>
