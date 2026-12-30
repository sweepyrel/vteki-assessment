<div align="center">

# WorkforceOS (Agentic Workforce Automation)

### Employee Request Management & Workflow Automation System

**Automate request handling. Enforce approval policies. Maintain accountable execution.**

A workflow automation application that processes employee requests through rule-based classification, information extraction, policy evaluation, human review, approval routing, and controlled execution.

![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B?logo=streamlit)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite)
![Workflow](https://img.shields.io/badge/Workflow-Automation-blue)
![HITL](https://img.shields.io/badge/Human--in--the--Loop-Enabled-orange)
![Tests](https://img.shields.io/badge/Tests-17%20Passed-success)

</div>

---

## Overview

WorkforceOS is an employee request management and workflow automation application designed to handle internal workforce requests through a structured and controlled process.

The application accepts employee requests, generates unique request identifiers, classifies request categories, extracts relevant information, evaluates approval policies, and routes requests to eligible reviewers or approvers.

It supports four request categories:

- **Invoice** — handles invoice-related requests and payment approval.
- **System Access** — manages employee system access requests.
- **Leave** — processes employee leave requests.
- **Equipment** — handles employee equipment requests.

The system combines automated rule-based processing with Human-in-the-Loop (HITL) review for ambiguous requests. Consequential actions require the appropriate approval before execution.

> **Note:** This is an assessment prototype using synthetic employee records and simulated internal tools. It demonstrates workflow orchestration and approval control rather than integration with actual enterprise systems.

## Key Features

| Feature | Description |
|---|---|
| Request Intake | Accepts employee requests and validates required information. |
| Automatic Request ID | Generates unique request identifiers based on category and submission period. |
| Rule-Based Classification | Classifies requests using deterministic regex pattern matching. |
| Information Extraction | Extracts invoice numbers, invoice amounts, and leave dates. |
| Policy Evaluation | Determines approval requirements using configurable JSON policies. |
| Human-in-the-Loop Review | Allows authorized reviewers to resolve ambiguous classifications or request clarification. |
| Approval Routing | Routes requests to eligible approver roles with fallback handling. |
| Approval & Rejection | Supports explicit approval or rejection with a mandatory reason. |
| Controlled Execution | Executes approved requests through simulated internal tools. |
| Idempotent Execution | Prevents completed actions from being executed again. |
| Failure Handling | Records execution failures and supports retries. |
| Audit Trail | Records important request, review, approval, and execution events. |
| Workflow Monitoring | Displays request statuses and processing history. |

## Supported Request Categories

| Category | Primary Classification Reviewer | Fallback Reviewer | Approval Role |
|---|---|---|---|
| Invoice | Finance Approver | Finance Supervisor | Finance Approver |
| System Access | IT Admin | IT Supervisor | IT Admin |
| Leave | Manager | Senior Manager | Manager |
| Equipment | IT Admin | IT Supervisor | Manager |

Equipment classification review and approval are intentionally separated: IT personnel review the classification, while the configured manager role handles approval.

Fallback roles are used when the primary employee is the requester, provided an eligible fallback employee exists.

## System Architecture

```text
                 Employee
                    |
                    v
             Streamlit Interface
                    |
                    v
              Request Intake
                    |
                    v
          Automatic Request ID
                    |
                    v
          Rule-Based Classification
                    |
          +---------+---------+
          |                   |
          v                   v
    Classified             Ambiguous
          |                   |
          v                   v
   Information          Human-in-the-Loop
    Extraction               Review
          |                   |
          |             +-----+------+
          |             |            |
          |             v            v
          |       Category       Clarification
          |        Confirmed       Required
          |             |
          +-------------+
                    |
                    v
             Policy Evaluation
                    |
          +---------+---------+
          |                   |
          v                   v
    Pending Approval    Needs Clarification
          |
          v
     Approval Routing
          |
          v
    Human Approval
          |
     +----+----+
     |         |
     v         v
  Approved  Rejected
     |
     v
  Execution
     |
  +--+----------------+
  |                   |
  v                   v
Completed        Execution Failed
                      |
                      v
                    Retry

       Workflow events
                |
                v
           Audit Trail
                |
                v
           SQLite Database
```

## How It Works

### 1. Request Intake

An employee submits a request through the Streamlit interface by providing an employee ID and request description.

The system validates the employee registration and request text, then generates a unique request ID.

Request ID format:

```text
CATEGORY-MMYY-NNN
```

Examples:

```text
INVOICE-1226-001
ACCESS-1226-001
LEAVE-1226-001
EQUIPMENT-1226-001
```

The sequence is maintained in SQLite to prevent duplicate identifiers.

### 2. Request Classification

The system classifies incoming requests using deterministic regex pattern matching.

Supported categories:

- Invoice
- System Access
- Leave
- Equipment

If no category matches or multiple categories match, the request is classified as ambiguous and enters `pending_classification_review`.

This is a rule-based classifier, not an LLM or machine-learning semantic model.

### 3. Information Extraction

After classification, the system extracts relevant information based on the request category.

| Category | Extracted Information |
|---|---|
| Invoice | Invoice number and amount |
| Leave | Dates in `YYYY-MM-DD` format |
| System Access | No additional structured fields |
| Equipment | No additional structured fields |

An invoice request without an extractable amount requires clarification.

### 4. Policy Evaluation

The policy engine evaluates requests against `data/approval_policy.json`.

For invoice requests, the configured amount threshold is IDR 10,000,000. Both high-value and lower-value invoice requests require finance approval, but the reason recorded by the policy engine differs.

The policy engine also checks whether an eligible approver exists and prevents requesters from approving their own requests.

Request descriptions cannot override configured approval requirements.

### 5. Human-in-the-Loop Review

Ambiguous requests enter the classification review workflow.

An authorized reviewer can:

- Confirm the appropriate request category.
- Add mandatory review notes.
- Request additional clarification.

When a category is confirmed, the system extracts relevant information and evaluates the approval policy again.

When clarification is requested, the request moves to `needs_clarification`.

### 6. Approval Routing

Requests requiring approval are routed according to the configured primary and fallback approver roles.

The system checks employee registration, role eligibility, and requester identity before allowing an approval decision.

### 7. Approval and Execution

An eligible approver can approve or reject a request. A reason is required and recorded in the audit trail.

Only approved requests can proceed to execution.

The execution layer uses simulated tools:

| Category | Simulated Tool |
|---|---|
| Invoice | `mock_erp` |
| System Access | `mock_access_management` |
| Leave | `mock_hr_system` |
| Equipment | `mock_equipment_system` |

Execution and approval are separate stages.

If execution fails, the request can be retried. Once a successful action is recorded, a subsequent execution attempt returns `already_executed` instead of performing the action again.

### 8. Audit Trail

Important workflow events are persisted in SQLite, including:

- Request processing.
- Classification review.
- Clarification requests.
- Approval and rejection.
- Execution failure.
- Successful execution.

Multiple audit records can reference the same request ID because each record represents a separate event in the request lifecycle.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| User Interface | Streamlit |
| Data Processing | Pandas |
| Database | SQLite |
| Classification | Python Regex / Pattern Matching |
| Information Extraction | Python Regex |
| Workflow Orchestration | Python Service Layer |
| Policy Configuration | JSON |
| Testing | Pytest |
| Data Format | JSON, SQLite |

## Project Structure

```text
option-c/
├── data/
│   ├── employees.json
│   └── approval_policy.json
├── evidence/
│   ├── test_results.txt
│   ├── manual_classifier_results.txt
│   └── persistence_check.txt
├── src/
│   ├── tests/
│   │   └── test_workflow.py
│   ├── app.py
│   ├── classification.py
│   ├── database.py
│   ├── extraction.py
│   ├── intake.py
│   ├── policy.py
│   ├── tools.py
│   ├── workflow.py
│   ├── test_classifier_manual.py
│   └── requirements.txt
├── requirements.txt
└── README.md
```

### Main Modules

| Module | Responsibility |
|---|---|
| `app.py` | Provides the Streamlit interface and workflow management pages. |
| `intake.py` | Validates employee requests and generates request IDs. |
| `classification.py` | Classifies requests using regex patterns. |
| `extraction.py` | Extracts invoice and leave information. |
| `policy.py` | Evaluates approval requirements and resolves approver roles. |
| `workflow.py` | Coordinates classification review, approval, rejection, and execution. |
| `database.py` | Creates and manages SQLite tables and database connections. |
| `tools.py` | Provides simulated internal action execution. |
| `test_workflow.py` | Contains automated workflow tests. |
| `test_classifier_manual.py` | Provides additional manual classification checks. |

The SQLite database is generated locally as `workflow.db` and stores request records, actions, audit events, and request ID sequences.

## Getting Started

### Prerequisites

- Python 3.x
- pip

### 1. Install Dependencies

Run from the `option-c/` directory:

```powershell
python -m pip install -r requirements.txt
```

### 2. Run the Application

From the `option-c/` directory:

```powershell
python -m streamlit run src/app.py
```

Open the local URL displayed in the terminal to access the WorkforceOS dashboard.

### 3. Run Automated Tests

From the `option-c/` directory:

```powershell
python -m pytest src/tests/ -v
```

### 4. Run Manual Classifier Checks

From the `option-c/` directory:

```powershell
python src/test_classifier_manual.py
```

## Application Pages

| Page | Purpose |
|---|---|
| Overview | Displays workflow summaries and request status metrics. |
| Request Intake | Allows employees to submit new requests. |
| Workflow Monitor | Displays request information, extracted data, and processing status. |
| Classification Review | Allows authorized reviewers to resolve ambiguous requests. |
| Approval Center | Allows eligible approvers to approve or reject requests. |
| Execution Center | Executes approved requests and displays execution results. |
| Audit Trail | Displays workflow event history and supports CSV export. |

## Sample Usage

### Example 1: Invoice Request

**Sample Input**

```text
Employee ID: EMP-001

Request Description:
Please process an invoice payment of IDR 12,500,000
for the software maintenance service.
```

**Expected Workflow Output**

```text
Category: Invoice
Extracted Data:
  invoice_number: null
  amount: 12500000

Approval Required: Yes
Approver Role: Finance Approver
Status: Pending Approval
```

The request is routed to an eligible Finance Approver before execution.

### Example 2: Ambiguous Request

**Sample Input**

```text
Employee ID: EMP-001

Request Description:
I need access to a laptop.
```

**Expected Workflow Output**

```text
Category: Ambiguous
Status: Pending Classification Review
Next Action: Human-in-the-Loop Review
```

The request matches both System Access and Equipment patterns, so the system requires human classification review.

### Example 3: Approval and Execution

After an eligible approver approves the invoice request:

**Workflow Output**

```text
Approval Status: Approved
Execution Status: Completed
Final Request Status: Completed
```

The execution action is simulated through the mock ERP tool.

> **Note:** These examples illustrate expected workflow behavior. Actual request IDs are generated automatically and actual statuses depend on reviewer and approver decisions.

## Testing & Verification

The current implementation includes **17 automated test cases**.

Automated tests cover:

- Request classification.
- Information extraction.
- Invoice approval policy evaluation.
- Invoice threshold handling.
- Missing invoice amount validation.
- Requester self-approval prevention.
- Unauthorized approval prevention.
- Execution restrictions before approval.
- Successful execution.
- Idempotent execution.
- Failed execution and retry.
- Rejected request execution prevention.
- Ambiguous request handling.
- Authorized classification review.
- Unauthorized classification review.
- Requester self-review prevention.

Additional manual checks cover classification, fallback routing, approval, rejection, execution, failure recovery, and persistence.

| Verification | Result |
|---|---:|
| Automated workflow tests | 17 passed |
| Manual classifier checks | 33/33 passed |
| Request ID uniqueness check | 24 unique IDs / 24 requests |
| Execution retry | Passed |
| Rejection handling | Passed |
| HITL classification review | Passed |
| Audit trail CSV export | Passed |

Execution evidence is available in the `evidence/` directory.

## Security & Reliability

The application implements several workflow safeguards:

- **Role-based authorization:** Classification review and approval actions check employee roles.
- **Self-approval prevention:** Employees cannot approve or reject their own requests.
- **Self-review prevention:** Requesters cannot review their own ambiguous requests.
- **Policy enforcement:** Approval requirements are determined by configured policy rules.
- **Approval before execution:** Requests cannot be executed before approval.
- **Idempotency:** Successfully executed actions cannot be executed again.
- **Failure recovery:** Failed execution attempts can be retried.
- **Audit logging:** Important workflow events are recorded persistently.
- **Transactional operations:** Critical workflow operations use SQLite transactions.

## Design Considerations & Limitations

- Classification and information extraction use deterministic regex patterns rather than an LLM or machine-learning model.
- Ambiguous requests require human review.
- Clarification requests currently allow configured reviewer roles across supported categories rather than enforcing category-specific reviewer authorization.
- Invoice extraction supports the implemented IDR and Rp amount patterns and optional invoice identifiers.
- Leave extraction currently recognizes dates in `YYYY-MM-DD` format.
- System Access and Equipment requests do not currently extract additional structured fields.
- Employee records and approval policies are stored in local JSON files.
- Internal execution tools are simulated and do not perform actual enterprise system changes.
- SQLite is used for local, assessment-scale persistence.
- External enterprise identity management and real-time HR, finance, and IT integrations are outside the current scope.
- Distributed workflow orchestration and production deployment infrastructure are not implemented.

## Future Improvements

Potential improvements for a production-oriented implementation include:

- Integration with enterprise HR, finance, and IT service management systems.
- Centralized identity management and stronger access controls.
- Category-specific clarification reviewer authorization.
- Configurable policy administration.
- Notifications for pending reviews and approvals.
- More advanced request classification with an optional LLM-assisted approach.
- Expanded monitoring and operational reporting.
- Production-grade database and distributed task execution.

## Responsible Use

WorkforceOS is designed to support structured employee request handling while retaining human accountability for consequential decisions.

Automated classification and extraction assist the workflow but do not replace authorized human approval. Requests requiring clarification must be resolved before proceeding through the relevant approval process.

The application is an assessment prototype and should not be treated as a production-ready enterprise workflow platform.