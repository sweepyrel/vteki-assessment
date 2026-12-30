

<div align="center">



\# ◈ FRAUD \& RISK INTELLIGENCE



\### Customer Risk Monitoring \& Investigation Dashboard



A data-driven application for identifying suspicious customer activity, prioritizing risk investigations, and supporting fraud monitoring through a structured analytical workflow.



<br/>



!\[Python](https://img.shields.io/badge/Python-3.x-blue?logo=python)

!\[FastAPI](https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi)

!\[Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B?logo=streamlit)

!\[SQLite](https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite)

!\[Scikit-learn](https://img.shields.io/badge/ML-Scikit--learn-F7931E?logo=scikitlearn)



</div>



\---



\## Overview



\*\*Fraud \& Risk Intelligence\*\* is a customer risk monitoring and investigation application designed to process customer activity data, identify potentially suspicious patterns, and prioritize customers for further investigation.



The application combines rule-based risk scoring and machine learning-based anomaly detection with a FastAPI backend, SQLite database, and interactive Streamlit dashboard.



The system is intended to support investigation prioritization. A high risk score or detected anomaly does \*\*not\*\* automatically establish that a customer has committed fraud.



\## Key Features



| Feature | Description |

|---|---|

| Data Ingestion | Loads customer, device, login, and transaction datasets into persistent storage. |

| Data Validation | Checks input records and handles invalid or duplicate data. |

| Data Quarantine | Separates records that fail validation from accepted records. |

| Feature Engineering | Aggregates customer activity into risk-related behavioral features. |

| Risk Scoring | Calculates customer risk scores using configurable rule-based logic. |

| Anomaly Detection | Uses Isolation Forest to identify unusual behavioral patterns. |

| Investigation API | Provides customer risk information and prioritized review queues through protected API endpoints. |

| Interactive Dashboard | Presents risk summaries, review queues, and customer investigation details. |



\## System Architecture



```mermaid

flowchart TD

&#x20;   A\[CSV Datasets] --> B\[Data Ingestion]

&#x20;   B --> C\[Validation \& Quarantine]

&#x20;   C --> D\[(SQLite Database)]

&#x20;   D --> E\[Feature Engineering]

&#x20;   E --> F\[Risk Scoring]

&#x20;   E --> G\[Isolation Forest]

&#x20;   F --> H\[Investigation Service]

&#x20;   G --> H

&#x20;   H --> I\[FastAPI Backend]

&#x20;   I --> J\[Streamlit Dashboard]

&#x20;   J --> K\[Overview]

&#x20;   J --> L\[Customer Investigation]

```



\## Technology Stack



| Category | Technologies |

|---|---|

| Programming Language | Python |

| Backend | FastAPI, Uvicorn |

| Frontend | Streamlit |

| Database | SQLite |

| Data Processing | Pandas, NumPy |

| Machine Learning | Scikit-learn, Isolation Forest |

| Data Visualization | Altair |

| API Communication | Requests |

| Testing | Pytest |



\## Project Structure



```text

option-a/

├── .streamlit/

│   ├── config.toml

│   └── requirements.txt

├── data/

│   ├── customers.csv

│   ├── devices.csv

│   ├── login\_events.csv

│   └── transactions.csv

├── src/

│   ├── tests/

│   ├── anomaly\_detection.py

│   ├── api.py

│   ├── app.py

│   ├── customer\_detail.py

│   ├── database.py

│   ├── features.py

│   ├── generate\_data.py

│   ├── ingestion.py

│   ├── scoring.py

│   └── service.py

├── .gitignore

├── requirements.txt

├── check\_database.py

└── test\_database.py

```



\## Getting Started



\### 1. Clone the Repository



```bash

git clone <YOUR\_GITHUB\_REPOSITORY\_URL>

cd option-a

```



\### 2. Install Dependencies



It is recommended to use a virtual environment.



```bash

python -m venv .venv

```



Activate the environment on Windows:



```powershell

.venv\\Scripts\\Activate.ps1

```



Install the required packages:



```bash

python -m pip install -r requirements.txt

```



\### 3. Prepare the Database



Generate the synthetic datasets:



```bash

python src/generate\_data.py

```



Run the ingestion process:



```bash

python src/ingestion.py

```



This process validates the input records and stores accepted data in the SQLite database.



\### 4. Configure API Authentication



Generate a secure API key:



```bash

python -c "import secrets; print(secrets.token\_urlsafe(32))"

```



Set the API key in PowerShell:



```powershell

$env:VTEKI\_API\_KEY = "YOUR\_GENERATED\_API\_KEY"

```



Create `.streamlit/secrets.toml` with the same key:



```toml

VTEKI\_API\_KEY = "YOUR\_GENERATED\_API\_KEY"

```



\*\*Security note:\*\* Do not commit `secrets.toml` or expose your API key publicly.



\### 5. Start the Backend



Open a terminal and navigate to the source directory:



```powershell

cd src

```



Set the API key in that terminal and start FastAPI:



```powershell

$env:VTEKI\_API\_KEY = "YOUR\_GENERATED\_API\_KEY"

python -m uvicorn api:app --host 127.0.0.1 --port 8000

```



The API will be available at:



`http://127.0.0.1:8000`



Interactive API documentation:



`http://127.0.0.1:8000/docs`



\### 6. Start the Dashboard



Open another terminal in the project root:



```powershell

python -m streamlit run src/app.py

```



The Streamlit dashboard will open in your browser.



\## API Reference



The backend exposes the following endpoints:



| Method | Endpoint | Description | Authentication |

|---|---|---|---|

| GET | `/` | API health check | Not required |

| GET | `/review-queue` | Retrieves prioritized customer review queue | API Key |

| GET | `/customers/{customer\_id}` | Retrieves customer investigation details | API Key |



Protected endpoints require an `X-API-Key` request header.



Example:



```http

GET /review-queue?limit=20

X-API-Key: YOUR\_API\_KEY

```



\## Testing



Automated tests are implemented using Pytest.



Run the test suite from the `src` directory:



```bash

python -m pytest tests -v

```



\*\*Latest verified test result:\*\*



\- 19 tests passed.

\- Includes tests for feature engineering, risk scoring, anomaly detection, service logic, and API behavior.

\- API tests cover authentication and error handling, including missing or invalid API keys.



\## Design Considerations \& Limitations



\- \*\*Risk prioritization, not fraud confirmation:\*\* Risk scores are intended to support investigation decisions, not automatically classify customers as fraudulent.

\- \*\*Synthetic data:\*\* The included datasets are synthetic and intended for development and demonstration.

\- \*\*Rule-based scoring:\*\* Risk scores depend on predefined conditions and weights. They should not be interpreted as calibrated fraud probabilities.

\- \*\*Anomaly detection:\*\* Isolation Forest identifies unusual patterns, which may include legitimate customer behavior.

\- \*\*Authentication:\*\* The API uses a shared API key. It does not implement individual user identity management or role-based access control.

\- \*\*Database:\*\* SQLite is used for local persistent storage. A production deployment would require additional consideration of database scalability, backup, and operational security.

\- \*\*Validation scope:\*\* Input validation covers the implemented data-quality rules, but does not yet cover every possible malformed or extreme input.



\## Responsible Use



This project is designed as a demonstration of data processing, risk assessment, anomaly detection, and investigation workflow development.



Any real-world fraud investigation should involve additional evidence, appropriate human review, and applicable privacy and security controls.



\---



<div align="center">



\*\*Built with Python, FastAPI, Streamlit, and Scikit-learn.\*\*



</div>



