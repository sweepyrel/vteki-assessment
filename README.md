# V-TEKI AI Solution Engineer Candidate Assessment 2027

This repository contains four independent assessment prototypes (Options A–D). Each option addresses a different business problem and includes its own implementation, setup instructions, and supporting evidence.

## Repository Structure

```text
vteki-assessment/
├── README.md
├── .gitignore
├── option-a/
├── option-b/
├── option-c/
└── option-d/
```

Each option is maintained as a separate, self-contained project. Install dependencies and run the application from the corresponding option directory.

## Assessment Options

| Option | Project | Business Problem | Main Capabilities |
|---|---|---|---|
| A | Digital Wallet Fraud & Risk Monitoring | Identify potentially risky wallet activity | Data ingestion and validation, risk scoring, anomaly comparison, investigation interface, API |
| B | Regulatory & Document Intelligence | Find and interpret relevant regulatory document content | Document ingestion, clause and obligation extraction, role-aware retrieval, citation-grounded answers |
| C | WorkforceOS — Agentic Workforce Automation | Manage employee requests through controlled workflows | Request classification, policy-based routing, human approval, simulated execution, retries, audit trail |
| D | Sentinel — Data Governance Intelligence | Discover potentially sensitive information across data sources | Data profiling, PII detection, sensitivity classification, policy checks, human review, audit trail |

## Option Documentation

- [Option A — Digital Wallet Fraud & Risk Monitoring](option-a/README.md)
- [Option B — Regulatory & Document Intelligence](option-b/README.md)
- [Option C — WorkforceOS: Agentic Workforce Automation](option-c/README.md)
- [Option D — Sentinel: Data Governance Intelligence](option-d/README.md)

## Running an Option

Options are independent. Open a terminal in the relevant option directory before installing dependencies or running its application.

### Option A

```powershell
cd option-a
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Follow the Option A README for its application and API run commands.

### Option B

```powershell
cd option-b
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Follow the Option B README for its application run instructions.

### Option C

```powershell
cd option-c
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Follow the Option C README for its application run instructions.

### Option D

```powershell
cd option-d
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run src/app.py
```

Option D reviewer credentials are configured locally through `.streamlit/secrets.toml`. Do not commit this file.

## Testing

Run each option's test suite from its own directory. Refer to that option's README for the exact test command and test scope.

Recorded automated test results:

| Option | Recorded Automated Tests |
|---|---:|
| A | 66 passed |
| B | 15 passed |
| C | 17 passed |
| D | 14 passed |

These are the test results recorded during development. Refer to each option's `evidence/` directory for supporting outputs and its README for known limitations.

## Technical Decision Note

The combined Technical Decision Note summarizes the problem framing, architecture, engineering decisions, verification, and limitations across Options A–D.

Place `Technical_Decision_Note_VTEKI_2027.pdf` in the repository root for submission.

## Data, Credentials, and Generated Files

The repository-level `.gitignore` excludes local environments, Python cache files, Streamlit secrets, and SQLite database files.

Before committing, verify that the repository does not contain:

- `.env` files or credentials
- `.streamlit/secrets.toml`
- Local SQLite databases (`*.db`, `*.db-journal`)
- Temporary database backups
- Virtual environments or cache directories

The projects use synthetic or demonstration data. Their documented limitations and responsible-use boundaries are described in the individual option READMEs.

## Important Notes

- Each option is a separate prototype and can be run independently.
- The projects are assessment demonstrations, not production deployments.
- Simulated workflows and remediation actions do not modify external enterprise systems.
- Automated scores and classifications are indicators for human review, not definitive judgments.
