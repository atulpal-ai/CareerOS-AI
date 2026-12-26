# CareerOS AI – Career Intelligence Platform

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask)
![Machine Learning](https://img.shields.io/badge/Machine_Learning-F7931E?style=for-the-badge)
![NLP](https://img.shields.io/badge/NLP-6C63FF?style=for-the-badge)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite)
![Pytest](https://img.shields.io/badge/Pytest-0A9EDC?style=for-the-badge&logo=pytest)

## Overview

CareerOS AI is an end-to-end career intelligence platform designed to help students evaluate their placement readiness, analyze resumes, identify skill gaps, and generate personalized learning roadmaps.

The application combines Machine Learning, Natural Language Processing, and rule-based recommendation systems without relying on external AI APIs.

![CareerOS AI Landing Page](assets/images/careeros-landing.png)

## Key Features

- PDF resume parsing and job description analysis.
- NLP-based semantic skill matching.
- ATS-style resume scoring.
- Skill-gap identification.
- Placement readiness prediction.
- Personalized learning roadmaps.
- What-if career improvement simulator.
- Local AI career coach.
- Consolidated downloadable career reports.
- Secure authentication and user profile management.

## Application Screenshots

### 1. Resume Intelligence

Analyzes resumes against target job descriptions and evaluates skill matching, semantic similarity, experience, and resume structure.

![Resume Analysis](assets/images/careeros-resume-analysis.png)

### 2. Skill Gap Analysis

Identifies missing skills and prioritizes areas for improvement.

![Skill Gap Analysis](assets/images/careeros-skill-gap.png)

### 3. Personalized Career Roadmap

Generates prerequisite-based weekly learning plans with estimated effort and progress tracking.

![Career Roadmap](assets/images/careeros-roadmap.png)

### 4. Placement Prediction and What-if Simulator

Evaluates placement readiness and estimates how changes in academic and professional skills affect model predictions.

![What-if Simulator](assets/images/careeros-what-if.png)

### 5. Career Readiness Report

Combines resume analysis, placement predictions, academic performance, and personalized recommendations.

![Career Readiness Report](assets/images/careeros-readiness-report.png)

## Technology Stack

| Category | Technology |
|---|---|
| Programming Language | Python |
| Backend | Flask |
| Frontend | HTML, CSS, JavaScript |
| Database | SQLite |
| Machine Learning | scikit-learn |
| Algorithms | Random Forest, Gradient Boosting |
| NLP | Sentence-Transformers, TF-IDF |
| PDF Processing | pdfplumber |
| Testing | pytest |
| Version Control | Git and GitHub |

## System Architecture

![System Architecture](assets/images/careeros-architecture.png)

## Machine Learning Model

The placement prediction engine uses a soft-voting ensemble combining:

- Random Forest
- Gradient Boosting

A decision threshold of 0.47 was selected using validation data.

### Reported Test Performance

Evaluated on 1,500 held-out test records.

| Metric | Result |
|---|---:|
| Accuracy | 78.53% |
| Precision (Placed) | 73.99% |
| Recall (Placed) | 75.40% |
| F1 Score (Placed) | 74.69% |
| ROC-AUC | 0.8655 |

### Confusion Matrix

![Confusion Matrix](assets/images/careeros-confusion-matrix.png)

### Model Evaluation Output

![Model Evaluation](assets/images/careeros-model-evaluation.png)

## Resume Analysis Pipeline

1. PDF text extraction and file validation.
2. Resume and job description skill extraction.
3. Hard and soft skill matching.
4. Semantic matching using Sentence-Transformers.
5. TF-IDF fallback.
6. ATS-style structure evaluation.
7. Experience and credential analysis.
8. Explainable composite resume scoring.

## Project Structure

```text
CareerOS-AI/
├── assets/
├── data/
├── database/
├── ml/
├── routes/
├── services/
├── templates/
├── tests/
├── utils/
├── app.py
├── requirements.txt
├── .env.example
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/atulpal-ai/CareerOS-AI.git
cd CareerOS-AI
```

### 2. Create a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env` and configure the required environment variables. Set a secure `CAREEROS_SECRET_KEY` for deployment.

### 5. Train the model

```bash
python ml/train_model.py
```

### 6. Start the application

```bash
python app.py
```

Open the local application URL displayed in the terminal.

## Testing

Run automated tests using:

```bash
pytest
```

## Security Features

- Secure password hashing using scrypt.
- CSRF protection.
- Login throttling.
- PDF signature validation.
- Parameterized SQL queries.
- Persisted secret key configuration.
- Audit logging.

## Known Limitations

- The placement model is trained on a public-style tabular dataset rather than actual university placement outcomes.
- Predictions are decision-support estimates, not guarantees of employment.
- The roadmap engine covers commonly requested skills and provides generic recommendations for unsupported skills.
- Production deployment would require additional database, security, and scalability improvements.
- The screenshots and evaluation metrics represent reported project results.

## Future Enhancements

- Cloud deployment.
- Expanded skill knowledge base.
- Improved recommendation engine.
- Real-world placement dataset integration.
- Enhanced analytics and model explainability.

## Developer

**Atul Pal**

MCA (Artificial Intelligence & Machine Learning)  
Chandigarh University

[LinkedIn](https://www.linkedin.com/in/atulpal-ai/) |
[GitHub](https://github.com/atulpal-ai)

---

<p align="center">
  CareerOS AI — Turning career insights into actionable learning plans.
</p>
