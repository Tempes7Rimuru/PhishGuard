# PhishGuard
### Machine Learning-Based Phishing URL Detection and Domain Intelligence System

**Know Before You Click.**

PhishGuard is a web-based phishing URL analysis system that combines machine learning, domain intelligence, and heuristic risk assessment to help users investigate potentially suspicious URLs.

Rather than relying on a single detection technique, the system evaluates URL characteristics, examines available domain information, identifies potential brand impersonation, and generates an overall risk assessment.

## Features

- **Machine Learning Classification:** Uses a Logistic Regression model to classify URLs as legitimate or phishing.
- **URL Feature Analysis:** Examines ten structural characteristics of a URL.
- **Domain Intelligence:** Retrieves available DNS and domain registration information.
- **Lookalike Domain Detection:** Identifies potential similarities between domains and known brands.
- **Risk Assessment:** Combines model output and domain-related indicators into a heuristic risk score.
- **Web-Based Interface:** Provides an interactive React frontend for submitting and reviewing URL analyses.
- **REST API:** Exposes URL analysis functionality through a FastAPI backend.

## System Architecture

PhishGuard follows a modular architecture consisting of three main components:

1. **Frontend:** React-based interface for URL submission and displaying analysis results.
2. **Backend:** FastAPI application responsible for coordinating URL classification, domain analysis, and risk assessment.
3. **Machine Learning and Intelligence Modules:** Handle feature extraction, prediction, DNS/RDAP lookups, lookalike detection, and risk evaluation.

### Analysis Pipeline

1. The user submits a URL through the web interface.
2. The frontend sends the URL to the backend API.
3. The URL analyzer extracts structural features.
4. The trained machine learning model generates a classification and phishing probability.
5. Domain intelligence modules examine available DNS and registration information.
6. Lookalike analysis checks for potential brand impersonation.
7. The risk assessor combines relevant indicators into a heuristic risk score.
8. The backend returns the analysis results to the frontend.

## Machine Learning Approach

PhishGuard uses a **Logistic Regression classifier** with feature standardization through `StandardScaler`.

### Dataset

The model was trained using the UCI PhiUSIIL Phishing URL Dataset.

- Total records: 235,795
- Legitimate URLs: 134,850
- Phishing URLs: 100,945
- Training/testing split: 80/20
- Stratification: Enabled
- Random state: 42

The original training dataset is not included in this repository because of its file size. The trained model is included.

Dataset source:

[UCI Machine Learning Repository – PhiUSIIL Phishing URL Dataset](https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset)

### Extracted Features

The classifier uses ten URL-related features:

| Feature | Description |
|---|---|
| `url_length` | Total URL length |
| `hostname_length` | Hostname length |
| `path_length` | URL path length |
| `query_length` | Query string length |
| `dot_count` | Number of dots |
| `hyphen_count` | Number of hyphens |
| `subdomain_count` | Number of subdomains |
| `has_at_symbol` | Presence of an @ symbol |
| `is_https` | Whether HTTPS is used |
| `has_ip_address` | Whether the hostname is an IP address |

### Model Performance

The standard held-out test evaluation achieved approximately **99.22% accuracy**.

This result reflects evaluation on the selected dataset split and should not be interpreted as a guarantee of equivalent performance on previously unseen real-world phishing campaigns.

## Domain Intelligence

PhishGuard supplements machine learning predictions with additional domain-related information.

The domain intelligence module includes:

- DNS record analysis (A, AAAA, and MX records).
- Domain registration information using RDAP.
- Domain age estimation when registration data is available.
- Known-brand comparison.
- Potential lookalike domain identification.

The system also uses a local Tranco domain list to provide additional domain context.

## Heuristic Risk Assessment

The risk assessment module combines machine learning output with selected domain-related indicators.

Examples of indicators include:

- Recently registered domains.
- Potential brand impersonation.
- Suspicious lookalike domains.

The resulting risk score is heuristic and is not a calibrated probability of malicious activity.

## Technology Stack

| Component | Technologies |
|---|---|
| Programming Language | Python |
| Backend | FastAPI, Uvicorn |
| Frontend | React, Vite, JavaScript |
| Machine Learning | Scikit-learn |
| Data Processing | Pandas |
| Domain Analysis | DNS, RDAP, tldextract |
| Model Serialization | Joblib |
| Version Control | Git, GitHub |

## Project Structure

```text
PhishGuard/
│
├── backend/
│   ├── __init__.py
│   ├── app.py
│   ├── domain_analyzer.py
│   ├── predictor.py
│   ├── reputation.py
│   ├── risk_assessor.py
│   └── url_analyzer.py
│
├── data/
│   ├── known_domains.json
│   ├── tranco_domains.csv
│   └── update_tranco.py
│
├── frontend/
│   └── app.py
│
├── frontend-react/
│   ├── src/
│   ├── package.json
│   ├── package-lock.json
│   └── vite.config.js
│
├── ml/
│   ├── train.py
│   └── inspect_dataset.py
│
├── models/
│   └── Phishing_model.joblib
│
├── main.py
├── requirements.txt
├── ReadMe.md
└── .gitignore
```

*The structure above highlights the main project components. Generated files, virtual environments, dependencies, and the original training dataset are excluded from version control.*

## Installation and Setup

### Prerequisites

- Python 3.10 or later, with compatible package versions.
- Node.js and npm.
- Git.

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/PhishGuard.git
cd PhishGuard
```

Replace `YOUR_USERNAME` with your GitHub username.

### 2. Set Up the Python Environment

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Install the required Python dependencies:

```bash
pip install -r requirements.txt
```

### 3. Start the Backend

From the project root:

```bash
python -m uvicorn backend.app:app --reload
```

The backend will be available at:

`http://127.0.0.1:8000`

FastAPI interactive API documentation:

`http://127.0.0.1:8000/docs`

### 4. Start the React Frontend

Open another terminal and navigate to the React frontend:

```bash
cd frontend-react
npm install
npm run dev
```

Use the local URL displayed by Vite to access the application.

### Optional: Run the Streamlit Frontend

The original Streamlit interface is retained in the repository:

```bash
streamlit run frontend/app.py
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Checks backend availability |
| POST | `/predict` | Analyzes a submitted URL |

### Example Request

```json
{
  "url": "https://example.com"
}
```

The prediction endpoint returns the URL analysis, classification, domain intelligence, lookalike findings, and risk assessment.

## Limitations

- Machine learning performance depends on the training dataset and extracted features.
- Domain registration and DNS information may be unavailable or incomplete.
- Similarity to a known brand does not necessarily indicate malicious activity.
- The local domain lists are not equivalent to continuously updated threat intelligence feeds.
- A legitimate classification does not guarantee that a URL is safe.
- Risk scores are heuristic indicators rather than calibrated probabilities.

## Future Scope

Potential improvements include:

- Integration with regularly updated threat intelligence feeds.
- Expansion of known-brand and domain reputation databases.
- Additional URL and domain-based detection features.
- Improved model evaluation on independent, real-world datasets.
- Deployment and scalability improvements.
- More comprehensive historical analysis and reporting.

## References

1. UCI Machine Learning Repository – PhiUSIIL Phishing URL Dataset.
2. Scikit-learn Documentation – Logistic Regression and StandardScaler.
3. FastAPI Documentation.
4. Tranco – A Research-Oriented Top Sites Ranking.
5. IETF – Registration Data Access Protocol (RDAP).

---

**PhishGuard — Know Before You Click.**