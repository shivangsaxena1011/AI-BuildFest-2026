# JobShield AI — Intelligent Fraudulent Job & Internship Detector

<div align="center">

**AI BuildFest 2026 · Track 01: AI for Trust & Security (PS 01)**  
*Theme: Own Your AI — Train a Model That Solves a Real Problem*

[![Live API](https://img.shields.io/badge/Backend%20API-Render-059669?style=for-the-badge&logo=render&logoColor=white)](https://jobshield-ai-backend-538u.onrender.com/api/health)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-1.5+-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white)](https://scikit-learn.org/)
[![Next.js](https://img.shields.io/badge/Next.js-15-black?style=for-the-badge&logo=next.js&logoColor=white)](https://nextjs.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)

</div>

---

## Problem Statement

With the rapid growth of online recruitment platforms, students and job seekers are increasingly targeted by fake job postings, fraudulent internship offers, and misleading recruitment advertisements. These scams lead to financial exploitation, upfront fee fraud, and identity theft.

**JobShield AI** addresses **PS 01** by combining a **custom-trained hybrid ML/NLP model** with **explainable recruitment-risk intelligence** and **secure offer-document analysis** so applicants can evaluate any job or internship opportunity before applying.

---

## Key Capabilities

- **Custom-Trained Hybrid AI Model:** Combines Word TF-IDF (1–2 n-grams), Character TF-IDF (3–5 n-grams), and **17 engineered recruitment-domain features** (upfront fee demands, free-webmail recruiter domains, WhatsApp/Telegram-only channels, no-interview/direct-joining claims, premature KYC/OTP requests, urgency language, suspicious TLDs, URL shorteners, and structured interview signals).
- **Per-Sample Explainability & Attribution:** Surfaces the exact words and engineered features pushing each prediction toward *Fraudulent* or *Legitimate*, paired with a 6-part human-readable safety report and actionable next steps.
- **Deterministic Risk & Evidence Engine:** Flags critical recruitment red flags with exact evidence snippets from the posting text, recruiter email, or application URL.
- **Secure Offer Document Scanning:** Validates magic bytes, scans for active/malicious payloads (`/JavaScript`, `/Launch`, `/OpenAction`, `<script>`, EICAR), and extracts text from uploaded PDFs, PNG/JPEG images, and `.txt` files.
- **Trained Model Lab:** Interactive UI tab displaying 5-fold stratified cross-validation benchmarks, held-out test metrics, confusion matrix, dataset breakdown, and top learned fraud vs. legitimate signals.
- **Flexible Input Modes:** Supports **Structured Fields**, **Quick Paste** (for raw emails, WhatsApp, or LinkedIn messages), **PDF/Image Upload**, and 1-click sample presets.

---

## System Architecture

```text
User Input (Structured Form / Quick Paste / Offer PDF or Image)
        │
        ▼
┌─────────────────────────────────────────────────────────────┐
│ FastAPI Backend (backend/app/main.py)                       │
│  ├─ Document Security & OCR (pdfplumber / pytesseract)      │
│  ├─ Trained ML Pipeline (Word+Char TF-IDF + 17 Features)    │
│  ├─ Per-Sample Token & Feature Attribution                  │
│  ├─ Deterministic Recruitment & URL Rule Engine             │
│  └─ Hybrid Risk Fusion + 6-Part Explainable Safety Report   │
└─────────────────────────────────────────────────────────────┘
        │
        ▼
Next.js 15 + Tailwind CSS v4 Frontend (frontend/)
  ├─ Opportunity Analyzer & Evidence Report
  └─ Trained Model Lab (CV Benchmarks, Confusion Matrix, Signals)
```

---

## Trained AI Model & Evaluation

- **Training Pipeline:** `backend/ml/train_model.py`
- **Dataset:** `backend/ml/data/job_postings_dataset.csv` — 800 balanced samples (400 legitimate across enterprise/startup/FAANG postings + 400 fraudulent across 8 scam archetypes, including boundary cases to prevent single-feature shortcuts).
- **Model Selection:** Benchmarked `LogisticRegression`, `RandomForestClassifier`, and `HybridVotingEnsemble` using 5-fold stratified cross-validation on an 80/20 train-test split (`640` train / `160` test).
- **Artifacts:** Persisted in `backend/ml/artifacts/` (`job_fraud_model.joblib`, `job_fraud_explainer.joblib`, `model_card.json`).

---

## Project Structure

```text
.
├── backend/
│   ├── app/
│   │   ├── main.py                     # FastAPI entry point & REST endpoints
│   │   ├── schemas.py                  # Pydantic request/response contracts
│   │   └── services/
│   │       ├── detector_engine.py      # Deterministic recruitment & URL indicators
│   │       ├── document_engine.py      # Magic-byte validation, payload scan & OCR
│   │       ├── explainer.py            # 6-part explainable safety report builder
│   │       └── ml_inference.py         # Model loader, attributions & risk fusion
│   ├── ml/
│   │   ├── build_dataset.py            # Curated dataset generator
│   │   ├── features.py                 # Shared 17-feature extractor (train & serve)
│   │   ├── train_model.py              # 5-fold CV benchmarking & artifact export
│   │   ├── data/                       # Training dataset CSV
│   │   └── artifacts/                  # Trained .joblib models & model_card.json
│   ├── tests/
│   │   └── test_jobshield.py           # Automated pytest integration & edge-case suite
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/                        # Next.js App Router pages & styles
│   │   ├── components/                 # ResultPanel & ModelLabPanel
│   │   └── types/                      # TypeScript API contracts
│   └── package.json
├── render.yaml                         # Render deployment blueprint
└── README.md
```

---

## API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Service health and loaded model summary |
| `GET` | `/api/model-metrics` | Full model card, CV benchmarks, test metrics, and learned signals |
| `GET` | `/api/examples` | Preloaded sample postings for quick evaluation |
| `POST` | `/api/analyze` | Analyze structured job fields or raw pasted text |
| `POST` | `/api/analyze-file` | Validate, extract text, and analyze uploaded PDF/PNG/JPEG/TXT files |

---

## Local Setup & Verification

### 1. Train the AI Model *(optional — pre-trained artifacts included)*
```bash
python backend/ml/train_model.py
```

### 2. Start the FastAPI Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 3. Start the Next.js Frontend
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:3000` in your browser.

### 4. Run Automated Tests
```bash
python -m pytest backend/tests/test_jobshield.py -v
```

---

## Live Deployment

- **Backend API (Render):** https://jobshield-ai-backend-538u.onrender.com
- **Health Check:** https://jobshield-ai-backend-538u.onrender.com/api/health
- **Frontend (Vercel):** Set Root Directory to `frontend` and `NEXT_PUBLIC_API_URL=https://jobshield-ai-backend-538u.onrender.com`.
