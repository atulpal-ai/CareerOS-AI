# CareerOS AI — Career Intelligence Platform

CareerOS AI turns a student's resume, academic profile and target job into one explainable readiness picture, then tells them exactly what to do next. **No external AI API is used**: every engine runs locally.

## What is implemented
- **Resume pipeline**: PDF extraction → skill extraction → JD analysis → skill matching → semantic similarity (sentence-transformers `all-MiniLM-L6-v2`, TF-IDF fallback) → ATS-style structure score → experience → credentials → composite score (hard skills 15, soft 10, semantic 10, experience 30, ATS 20, credentials 15).
- **Placement ML**: Random Forest + Gradient Boosting soft-voting ensemble; validation-selected threshold; held-out test metrics stored in `ml/model_metadata.json`.
- **What-if simulator**: re-scores the same student after one improvement at a time (internship, project, certification, aptitude, CGPA, training).
- **Roadmap Engine** (`services/roadmap_engine.py`): local knowledge base of skill prerequisites, effort, topics and portfolio projects; orders missing skills, inserts missing foundations, converts hours to weeks, tracks progress.
- **Local AI Coach** (`services/ai_service.py`): answers from the student's own results and roadmap.
- **Reports**: consolidated, printable/PDF report with a weighted readiness score (resume 35 %, placement model 35 %, academics 30 %).
- **Security**: scrypt hashing, CSRF, login throttling, PDF signature check, persisted secret key, audit log.

## Run (Windows)
```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python ml/train_model.py
python app.py
```
Copy `.env.example` to `.env` and set `CAREEROS_SECRET_KEY` for deployments. Run tests with `pytest`.

## Known limitations
The placement model is trained on a public-style tabular dataset, not on real campus outcomes; treat its output as a decision-support signal. The roadmap knowledge base covers ~40 common skills and falls back to a generic plan for others. Use PostgreSQL, a managed secret store and a shared rate limiter for multi-instance production.
