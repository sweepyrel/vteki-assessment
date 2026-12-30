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