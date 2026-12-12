# JobShield AI — Intelligent Detection of Fraudulent Job & Internship Opportunities

Built for **AI BuildFest 2026** (**Track 01: AI for Trust & Security — PS 01** | Theme: *"Own Your AI – Train a Model That Solves a Real Problem"*).

## Overview

**JobShield AI** helps students and job seekers identify fraudulent job postings, fake internship offers, and recruitment scams before applying. It combines a **custom-trained hybrid ML/NLP model** with **explainable recruitment-fraud rules** and **secure offer-document scanning**.

### Features Extracted & Adapted from Prior Repositories
- **From `Sphoorthy-Hackathon-Promptwar` (ScamShield AI):**
  - Evidence-driven risk indicator schema (`indicator_id`, `severity`, `detection_method`, `evidence` snippets)
  - 6-part explainable safety report (`What Was Analyzed`, `Suspicious Summary`, `Supporting Evidence`, `Why It Matters`, `What Could Not Be Verified`, `Recommended Next Steps`)
  - Safe PDF/Image text extraction (`pdfplumber` + `pytesseract` OCR)
- **From `CodexMonarch-Promptwar-Hackathon` (OfferTrust):**
  - Magic-byte upload validation & active-payload signature scanning (`/JavaScript`, `/Launch`, `/OpenAction`, `<script`, `MZ`, EICAR)
  - Recruitment-specific fraud patterns (upfront registration/laptop fees, free webmail recruiters, unrealistic hiring claims)
- **New for AI BuildFest 2026 (PS 01):**
  - **Custom-Trained ML/NLP Model** (`backend/ml/train_model.py`) combining Word TF-IDF (1–2 n-grams), Char TF-IDF (3–5 n-grams), and 18 engineered recruitment features
  - **Per-Sample ML Attribution** showing exact words and signals pushing a posting toward Fraudulent or Legitimate
  - **Trained Model Lab** tab in the UI displaying 5-fold CV benchmarks, held-out test metrics, confusion matrix, and top learned fraud/legitimate signals

## Project Structure

- `backend/ml/` — Dataset generator (`build_dataset.py`), shared feature extractor (`features.py`), training & benchmarking pipeline (`train_model.py`), and saved model artifacts (`artifacts/job_fraud_model.joblib`, `model_card.json`)
- `backend/app/` — FastAPI server (`main.py`), schemas, ML inference + risk fusion (`services/ml_inference.py`), recruitment rule engine (`services/detector_engine.py`), document security & OCR (`services/document_engine.py`), and 6-part explainer (`services/explainer.py`)
- `backend/tests/` — Automated pytest suite (`test_jobshield.py`)
- `frontend/` — Accessible Next.js 15 + React 19 + Tailwind CSS v4 web application

## Quick Start

### 1. Train the AI Model (optional — pre-trained artifacts included)
```bash
python backend/ml/train_model.py
```

### 2. Run the FastAPI Backend
```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

### 3. Run the Next.js Frontend
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:3000` in your browser.

### 4. Run Tests
```bash
python -m pytest backend/tests/test_jobshield.py -v
```
