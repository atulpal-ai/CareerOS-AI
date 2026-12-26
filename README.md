
# CareerOS AI – Career Intelligence Platform

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask)
![Machine Learning](https://img.shields.io/badge/Machine_Learning-F7931E?style=for-the-badge)
![NLP](https://img.shields.io/badge/NLP-6C63FF?style=for-the-badge)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite)
![Pytest](https://img.shields.io/badge/Pytest-0A9EDC?style=for-the-badge&logo=pytest)
[![Live Demo](https://img.shields.io/badge/Live_Demo-Render-46E3B7?style=for-the-badge&logo=render&logoColor=white)](https://careeros-ai-5j4c.onrender.com)

## Overview

CareerOS AI is an end-to-end career intelligence platform designed to help students evaluate their placement readiness, analyze resumes, identify skill gaps, and generate personalized learning roadmaps.

The application combines Machine Learning, Natural Language Processing, and rule-based recommendation systems without relying on external AI APIs.

![CareerOS AI Landing Page](assets/images/careeros-landing.png)

## 🚀 Live Demo

**Application:** https://careeros-ai-5j4c.onrender.com

[![Launch Application](https://img.shields.io/badge/Launch-CareerOS_AI-6366F1?style=for-the-badge)](https://careeros-ai-5j4c.onrender.com)

### How to Explore

1. Create a student account using fictional information.
2. Complete the academic profile.
3. Upload a dummy PDF resume and enter a sample job description.
4. Analyze skill gaps and generate a personalized roadmap.
5. Run placement predictions and explore the what-if simulator.
6. Generate a consolidated career readiness report.
7. Explore profile-based recommendations using the local AI career coach.

### Demo Notes

- The application is hosted on Render using Flask and Gunicorn.
- The first request may take longer due to free-tier cold starts.
- The hosted demo uses lightweight TF-IDF similarity instead of transformer embeddings.
- Demo accounts and application data may reset during restarts.
- Uploaded resume PDFs are not intentionally retained by the demo application.
- Use fictional resumes and test data only. Do not submit personal or confidential information.
- Placement predictions are estimates, not guarantees of employment.

## Key Features

- PDF resume parsing and job description analysis.
- NLP-based semantic similarity and skill matching.
- ATS-style resume scoring.
- Skill-gap identification.
- Machine learning-based placement readiness prediction.
- Personalized learning roadmaps.
- Learning progress tracking.
- What-if career improvement simulator.
- Local profile-based AI career coach.
- Consolidated printable career reports.
- Student authentication and profile management.

## Application Screenshots

### 1. Resume Intelligence

Analyzes resumes against target job descriptions and evaluates skill matching, semantic similarity, experience, credentials, and resume structure.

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
| NLP | Sentence-Transformers, TF-IDF, Cosine Similarity |
| PDF Processing | pdfplumber |
| Model Persistence | Joblib |
| Testing | pytest |
| Application Server | Gunicorn |
| Cloud Hosting | Render |
| Version Control | Git and GitHub |

## System Architecture

![System Architecture](assets/images/careeros-architecture.png)

### Application Workflow

```mermaid
flowchart TD
    A[Student Registration and Login] --> B[Academic Profile]
    B --> C[Placement Prediction]
    A --> D[Resume and Job Description]
    D --> E[PDF Parsing and NLP Analysis]
    E --> F[Resume Scoring and Skill Gap]
    F --> G[Personalized Roadmap]
    C --> H[Career Readiness Report]
    F --> H
    B --> H
    G --> I[Learning Progress Tracking]
```

## Machine Learning Model

The placement prediction engine uses a soft-voting ensemble combining:

- Random Forest Classifier
- Gradient Boosting Classifier

The model produces placement probability estimates using ten academic and professional profile features.

### Input Features

| Feature | Description |
|---|---|
| CGPA | Academic performance |
| Internships | Internship exposure |
| Projects | Completed projects |
| Workshops/Certifications | Learning credentials |
| Aptitude Test Score | Aptitude performance |
| Soft Skills Rating | Communication and interpersonal skills |
| Extracurricular Activities | Participation in activities |
| Placement Training | Training completion status |
| SSC Marks | Secondary school performance |
| HSC Marks | Higher secondary performance |

### Model Training Strategy

- Separate training, validation, and test datasets.
- Binary encoding of categorical profile features.
- Weighted soft-voting ensemble.
- Validation-based decision threshold selection.
- Final evaluation on held-out test data.
- Model serialization using Joblib.

A decision threshold of **0.47** was selected using validation data.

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

### What-if Simulator

The simulator re-evaluates the same profile after changing one feature at a time, such as:

- Increasing CGPA.
- Completing an additional internship.
- Building an additional project.
- Earning another certification.
- Improving aptitude and soft-skills scores.
- Completing placement training.

These results describe model sensitivity rather than proven causal improvements in employment outcomes.

## Resume Analysis Pipeline

1. PDF text extraction and file validation.
2. Resume and job description skill extraction.
3. Hard and soft skill matching.
4. Semantic matching using Sentence-Transformers.
5. TF-IDF and cosine similarity fallback.
6. ATS-style structure evaluation.
7. Experience and credential analysis.
8. Composite resume scoring.
9. Missing skill identification.
10. Personalized roadmap generation.

## Career Readiness Score

The application combines three components to calculate an overall career readiness index.

| Component | Weight |
|---|---:|
| Resume Quality | 35% |
| Placement Model | 35% |
| Academic Profile | 30% |

The composite score is intended as a career development indicator, not a validated hiring assessment.

## Project Structure

```text
CareerOS-AI/
├── assets/
│   └── images/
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

### 1. Clone the Repository

```bash
git clone https://github.com/atulpal-ai/CareerOS-AI.git
cd CareerOS-AI
```

### 2. Create a Virtual Environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Refer to `.env.example` for the supported environment variables.

Configure environment variables through your shell or deployment environment. Use a strong, randomly generated `CAREEROS_SECRET_KEY` for deployment.

### 5. Train the Model (Optional)

The repository includes a saved placement model. To retrain it using the supplied datasets, run:

```bash
python ml/train_model.py
```

### 6. Start the Application

```bash
python app.py
```

Open:

```text
http://127.0.0.1:5000
```

## Cloud Deployment

The public portfolio demo is deployed using Render's Python runtime.

| Configuration | Value |
|---|---|
| Hosting Platform | Render |
| Runtime | Python |
| Application Server | Gunicorn |
| Deployment Branch | render-demo |
| Database | Temporary SQLite |
| Health Endpoint | /health |
| NLP Mode | TF-IDF |

### Build Command

```bash
pip install -r requirements-render.txt
```

### Start Command

```bash
gunicorn --bind 0.0.0.0:$PORT --workers 1 --threads 2 --timeout 120 app:app
```

The `render-demo` branch maintains lightweight dependencies and demo-specific resume handling to accommodate limited hosting resources.

The `main` branch retains the full application implementation.

## Testing

Run automated tests locally using:

```bash
pytest
```

### Live Demo Smoke Testing

| Module | Status |
|---|---|
| Student Registration and Login | Passed |
| Profile Management | Passed |
| Placement Prediction | Passed |
| What-if Simulator | Passed |
| Resume Analysis | Passed |
| Skill Gap Analysis | Passed |
| Career Roadmap Generation | Passed |
| Progress Tracking | Passed |
| Career Readiness Report | Passed |
| PDF Print Preview | Passed |
| Local AI Career Coach | Passed |

Live demo smoke testing was performed using fictional student information and a dummy resume. This does not constitute a complete security, performance, or reliability audit.

## Security Features

- Password hashing using scrypt.
- CSRF protection.
- Login throttling.
- PDF signature validation.
- Parameterized SQL queries.
- HTTP-only session cookies.
- Configurable secure cookies.
- Environment-based secret key configuration.
- Audit logging.
- Configurable upload size limits.

## Known Limitations

- The placement model is trained on a public-style tabular dataset rather than actual university placement outcomes.
- Model probabilities are decision-support estimates, not guarantees of employment.
- Skill extraction and roadmap generation depend on the supported skill knowledge base.
- ATS-style scoring is heuristic and does not represent a commercial ATS evaluation.
- The hosted demo uses TF-IDF rather than the full transformer-based NLP implementation.
- Free-tier hosting has limited computational resources and temporary storage.
- Production deployment would require additional database, privacy, security, and scalability improvements.

## Future Enhancements

- Persistent cloud database integration.
- Expanded skill knowledge base and synonym recognition.
- Improved NLP and recommendation engines.
- Real-world placement dataset integration.
- Model calibration and advanced explainability.
- Automated CI/CD pipelines.
- Enhanced monitoring and analytics.
- Production-grade privacy and security improvements.

## Developer

**Atul Pal**

MCA (Artificial Intelligence & Machine Learning) — Batch 2027  
Chandigarh University

[LinkedIn](https://www.linkedin.com/in/atulpal-ai/) |
[GitHub](https://github.com/atulpal-ai) |
[Live Demo](https://careeros-ai-5j4c.onrender.com)

---

<p align="center">
  CareerOS AI — Turning career insights into actionable learning plans.
</p>
