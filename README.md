
<div align="center">

# FRAUD & RISK INTELLIGENCE

### Customer Risk Monitoring & Investigation Dashboard

**Detect suspicious patterns. Prioritize investigations. Support informed decisions.**

An end-to-end risk intelligence application combining behavioral analytics, explainable risk scoring, and machine learning-based anomaly detection.

<br/>

![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python)
![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B?logo=streamlit)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite)
![Scikit-learn](https://img.shields.io/badge/ML-Scikit--learn-F7931E?logo=scikitlearn)
![Tests](https://img.shields.io/badge/Tests-66%20Passed-success)

</div>

---

## Overview

**Fraud & Risk Intelligence** is a customer risk monitoring and investigation application designed to process customer activity data, identify potentially suspicious patterns, and prioritize customers for further investigation.

The application combines two complementary assessment approaches:

- **Rule-Based Risk Scoring** — evaluates behavioral indicators using predefined thresholds and transparent scoring logic.
- **Isolation Forest** — identifies unusual behavioral patterns through unsupervised anomaly detection.

Supported by a FastAPI backend, SQLite database, and interactive Streamlit dashboard, the system provides a structured workflow from data ingestion to customer investigation.

> **Note:** Risk scores and anomaly flags are investigation signals, not proof of fraudulent activity. Final decisions require human review and supporting evidence.

## Key Features

| Feature | Description |
|---|---|
| Data Ingestion | Loads customer, device, login, and transaction datasets into persistent storage. |
| Data Validation | Validates records, normalizes identifiers, and checks data consistency. |
| Data Quarantine | Preserves invalid records with corresponding rejection reasons. |
| Idempotent Storage | Prevents duplicate insertion when ingestion is rerun. |
| Point-in-Time Features | Generates behavioral features using a specified `as_of` timestamp. |
| Explainable Risk Scoring | Calculates risk scores from 0–100 with reason codes and method version. |
| Anomaly Detection | Uses Isolation Forest to identify unusual customer behavior. |
| Method Comparison | Compares customer prioritization produced by rule-based scoring and anomaly detection. |
| Investigation API | Provides protected review queue and customer investigation endpoints. |
| Interactive Dashboard | Presents risk summaries, review queues, and customer-level investigation evidence. |

## System Architecture

```mermaid
flowchart TD
    A[CSV Datasets] --> B[Data Ingestion]
    B --> C[Validation & Quarantine]
    C --> D[(SQLite Database)]
    D --> E[Point-in-Time Feature Engineering]
    E --> F[Rule-Based Risk Scoring]
    E --> G[Isolation Forest]
    F --> H[Investigation Service]
    H --> I[FastAPI Backend]
    I --> J[Streamlit Dashboard]
    J --> K[Risk Overview]
    J --> L[Customer Investigation]
    F --> M[Method Comparison]
    G --> M
```

## Dataset Overview

The application uses synthetic datasets designed to represent customer behavior and transactional activity.

| Dataset | Records | Description |
|---|---:|---|
| `customers.csv` | 200 | Customer profiles and account status. |
| `devices.csv` | 100 | Registered device information. |
| `login_events.csv` | 2,044 | Customer login activity and device usage. |
| `transactions.csv` | 2,319 | Customer transaction activity and amounts. |
| `reviewed_outcomes.csv` | 20 | Synthetic investigation outcomes. |

The generated datasets include:

- Duplicate and inconsistent identifiers.
- Missing or invalid records.
- Multiple timestamp formats.
- Shared-device scenarios involving both legitimate and suspicious behavior.
- Legacy account flags that are not treated as definitive fraud labels.

Invalid operational records are preserved in a quarantine table with rejection reasons.

The reviewed outcomes are maintained separately from operational ingestion and are intended for illustrative investigation analysis.

**All data is synthetic. No real customer information is used.**

## Risk Assessment Methods

### 1. Rule-Based Risk Scoring

The rule-based scoring method calculates customer risk scores using predefined behavioral thresholds:

- Failed login attempts.
- Number of unique devices.
- Shared-device account activity.
- Transaction amount.
- Account age.

Each triggered condition contributes to the overall score and generates an associated reason code.

Method version: `rule_v1`.

The score is an investigation prioritization indicator, not a calibrated probability of fraud.

### 2. Isolation Forest

Isolation Forest provides an alternative unsupervised anomaly detection approach.

It evaluates customer behavioral features and identifies observations that differ from the broader population.

Method version: `isolation_forest_v1`.

Anomaly scores are used for comparative prioritization rather than direct fraud classification.

### 3. Method Comparison

Both methods are evaluated using the same point-in-time customer feature set.

The comparison output includes:

- Rule-based ranking and risk score.
- Rule-based reason codes.
- Isolation Forest ranking and anomaly score.
- Anomaly flag.
- Method versions.
- Evaluation cutoff timestamp.

The generated comparison covers 200 customers. In the top-10 comparison, the two methods share six customers.

This overlap describes ranking agreement only. It does not establish predictive accuracy or fraud detection performance.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn |
| Database | SQLite |
| Backend API | FastAPI |
| API Server | Uvicorn |
| Dashboard | Streamlit |
| Testing | Pytest |
| Data Format | CSV, JSON |

## Project Structure

```text
option-a/
├── .streamlit/
│   └── config.toml
├── data/
│   ├── customers.csv
│   ├── devices.csv
│   ├── login_events.csv
│   ├── transactions.csv
│   └── reviewed_outcomes.csv
├── evidence/
│   ├── test_results.txt
│   ├── api_test_results.txt
│   ├── ingestion_first_run.txt
│   ├── ingestion_second_run.txt
│   └── method_comparison.txt
├── outputs/
│   └── method_comparison.csv
├── src/
│   ├── tests/
│   ├── anomaly_detection.py
│   ├── api.py
│   ├── app.py
│   ├── customer_detail.py
│   ├── database.py
│   ├── features.py
│   ├── generate_data.py
│   ├── ingestion.py
│   ├── run_comparison.py
│   ├── run_scoring.py
│   ├── scoring.py
│   └── service.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

The SQLite database is generated locally during ingestion and is not included in version control.

## Getting Started

### Prerequisites

- Python 3.x
- pip

### 1. Clone the Repository

```bash
git clone <repository-url>
cd <repository-folder>/option-a
```

### 2. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 3. Configure API Authentication

Set the API key in PowerShell:

```powershell
$env:VTEKI_API_KEY = "your_secure_api_key"
```

Create `.streamlit/secrets.toml`:

```toml
VTEKI_API_KEY = "your_secure_api_key"
```

Use the same secure key for both configurations.

Do not commit `.streamlit/secrets.toml` or expose API credentials in source code.

### 4. Generate Synthetic Data

From the project root:

```bash
python src/generate_data.py
```

This generates the synthetic CSV datasets in the `data/` directory.

### 5. Run Data Ingestion

From the project root:

```bash
python src/ingestion.py
```

The ingestion process validates records, stores valid data in SQLite, and preserves rejected records in quarantine.

Running ingestion again should not insert existing records twice.

### 6. Start the FastAPI Backend

Open a terminal and run:

```powershell
cd src
python -m uvicorn api:app --host 127.0.0.1 --port 8000
```

The backend runs at:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

The `VTEKI_API_KEY` environment variable must be configured before starting the backend.

### 7. Start the Streamlit Dashboard

Open another terminal from the project root:

```bash
python -m streamlit run src/app.py
```

The dashboard will be available at the local Streamlit URL displayed in the terminal.

## API Reference

The application exposes the following endpoints:

| Method | Endpoint | Description | Authentication |
|---|---|---|---|
| GET | `/` | API health check | Not required |
| GET | `/review-queue` | Retrieves ranked customer review queue. | Required |
| GET | `/customers/{customer_id}` | Retrieves customer investigation details. | Required |

Protected endpoints require an API key through the `X-API-Key` request header.

Example:

```bash
curl -H "X-API-Key: your_secure_api_key" \
"http://127.0.0.1:8000/review-queue?limit=10"
```

The review queue supports an `as_of` timestamp and a configurable result limit.

Invalid datetime values return HTTP 400. Missing or invalid API keys return HTTP 401. Unknown customers return HTTP 404.

## Testing & Verification

Run the complete test suite from the `src/` directory:

```bash
python -m pytest tests/ -v
```

The current implementation has **66 automated test cases across 6 test modules**.

Coverage includes:

- Data validation and ingestion.
- Duplicate handling and quarantine.
- Point-in-time feature generation.
- Temporal leakage prevention.
- Risk scoring and input validation.
- Anomaly detection.
- API authentication and endpoint behavior.
- Customer investigation service behavior.

Latest recorded execution:

`66 passed in 4.04s`

API-specific execution:

`7 passed in 3.31s`

Execution evidence is available in the `evidence/` directory.

## Design Considerations & Limitations

- The datasets and investigation outcomes are synthetic and do not represent real-world fraud distributions.
- The reviewed outcome sample is small and should not be used to claim statistically reliable model performance.
- Rule-based scoring uses manually defined thresholds rather than statistically calibrated probabilities.
- Isolation Forest identifies unusual patterns but does not establish fraudulent intent.
- Shared devices may be legitimate and should not independently determine customer risk.
- API authentication uses a shared API key; user-level identity and role-based access control are not implemented.
- The application is designed as an assessment prototype, not a production-ready fraud platform.
- Monitoring, model retraining, and production deployment infrastructure are outside the current scope.

## Responsible Use

The application is intended to support human investigation and decision-making.

Risk scores, anomaly flags, and reason codes should be interpreted together with supporting evidence. No customer should be classified as fraudulent solely based on an automated score or anomaly result.

All datasets are synthetic and intended for demonstration and technical evaluation.
