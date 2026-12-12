"""FastAPI application for JobShield AI (AI BuildFest 2026 — PS 01)."""
from __future__ import annotations

import sys
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.schemas import AnalyzeRequest, AnalyzeResponse, RiskIndicator
from app.services.detector_engine import detect_job_fraud_indicators
from app.services.document_engine import extract_text_from_upload, validate_file_bytes
from app.services.explainer import build_explanation_report
from app.services.ml_inference import fuse_risk_score, get_model_bundle, predict_with_attributions

app = FastAPI(
    title="JobShield AI — Fraudulent Job & Internship Detector",
    description="AI BuildFest 2026 (PS 01) — Trained ML/NLP model + explainable recruitment fraud analysis.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _run_analysis(
    record: dict,
    payload_warnings: list[str] | None = None,
    extracted_preview: str | None = None,
    file_sha256: str | None = None,
) -> AnalyzeResponse:
    full_text = "\n".join(
        str(record.get(k, "") or "")
        for k in ("title", "company", "salary_or_stipend", "description", "requirements", "raw_text")
    ).strip()

    if len(full_text) < 10:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please provide a job/internship description or raw posting text (at least 10 characters).",
        )

    # If user pasted raw_text without structured fields, map it to description for ML
    ml_record = dict(record)
    if not ml_record.get("description") and ml_record.get("raw_text"):
        ml_record["description"] = ml_record["raw_text"]

    ml_prob, model_name, attributions = predict_with_attributions(ml_record)
    indicators = detect_job_fraud_indicators(
        full_text=full_text,
        recruiter_email=str(record.get("recruiter_email", "") or ""),
        application_url=str(record.get("application_url", "") or ""),
        payload_warnings=payload_warnings,
    )

    if ml_prob >= 0.70:
        indicators.append(RiskIndicator(
            indicator_id="ML-NLP-001",
            name="Trained AI Model High Fraud Probability",
            severity="high",
            detection_method="ml_model",
            source=model_name,
            explanation=f"Trained TF-IDF + recruitment-feature classifier assigned a {ml_prob * 100:.1f}% fraud probability.",
            score_contribution=0,
            evidence=[],
        ))

    risk_score, rule_score, risk_level, verdict = fuse_risk_score(ml_prob, indicators)
    explanation = build_explanation_report(
        ml_prob=ml_prob,
        risk_score=risk_score,
        risk_level=risk_level,
        verdict=verdict,
        indicators=indicators,
        attributions=attributions,
        recruiter_email=str(record.get("recruiter_email", "") or ""),
        application_url=str(record.get("application_url", "") or ""),
    )

    return AnalyzeResponse(
        verdict=verdict,
        risk_score=risk_score,
        risk_level=risk_level,
        ml_fraud_probability=round(ml_prob, 4),
        ml_model_name=model_name,
        rule_score=rule_score,
        indicators=indicators,
        ml_attributions=attributions,
        explanation=explanation,
        extracted_text_preview=extracted_preview,
        file_sha256=file_sha256,
    )


@app.get("/api/health")
def health():
    _, _, card = get_model_bundle()
    return {
        "status": "ok",
        "model_name": card.get("model_name"),
        "test_f1": card.get("test_metrics", {}).get("f1_score"),
    }


@app.get("/api/model-metrics")
def model_metrics():
    _, _, card = get_model_bundle()
    return card


@app.get("/api/examples")
def examples():
    return {
        "examples": [
            {
                "id": "scam_internship_fee",
                "label": "Fake Internship (Registration Fee)",
                "data": {
                    "title": "Software Developer Intern",
                    "company": "TCS Hiring Cell",
                    "recruiter_email": "hr.recruitment2026@gmail.com",
                    "salary_or_stipend": "₹45,000 / month",
                    "employment_type": "Internship",
                    "application_url": "https://bit.ly/apply-instant-job26",
                    "description": (
                        "Congratulations! You are shortlisted for an internship. To confirm your seat and receive "
                        "your official offer letter and laptop kit, pay a refundable registration fee of Rs. 1,499 "
                        "within 24 hours. 100% placement guarantee!"
                    ),
                    "requirements": "Any college student. No interview required. Send payment screenshot on WhatsApp.",
                },
            },
            {
                "id": "scam_whatsapp_task",
                "label": "Part-Time Data Entry Scam",
                "data": {
                    "title": "Work From Home Data Entry & Typing",
                    "company": "EasyEarn Digital",
                    "recruiter_email": "careers.desk.india@yahoo.com",
                    "salary_or_stipend": "₹5,000 daily",
                    "employment_type": "Part-Time",
                    "application_url": "https://wa.me/919876543210",
                    "description": (
                        "Earn Rs. 5,000 daily working 1 hour a day from your smartphone! Simple copy-paste job with "
                        "unlimited income potential. Message on WhatsApp or join our Telegram channel."
                    ),
                    "requirements": "Share Aadhaar card and bank account details for instant activation.",
                },
            },
            {
                "id": "legit_swe_intern",
                "label": "Legitimate SWE Internship",
                "data": {
                    "title": "Software Engineering Intern",
                    "company": "Razorpay",
                    "recruiter_email": "careers@razorpay.com",
                    "salary_or_stipend": "₹45,000 / month",
                    "employment_type": "Internship",
                    "application_url": "https://razorpay.com/jobs",
                    "description": (
                        "Join our core platform engineering team for a 6-month summer internship. You will build REST APIs, "
                        "write unit tests, and participate in code reviews. Laptop and onboarding kit provided free of cost."
                    ),
                    "requirements": (
                        "Pursuing B.Tech/M.Tech in CS/IT. Strong Python/Go fundamentals. "
                        "Selection involves an online coding assessment followed by 2 technical interview rounds."
                    ),
                },
            },
        ]
    }


@app.post("/api/analyze", response_model=AnalyzeResponse)
def analyze_posting(req: AnalyzeRequest):
    return _run_analysis(req.model_dump())


@app.post("/api/analyze-file", response_model=AnalyzeResponse)
async def analyze_uploaded_file(file: UploadFile = File(...)):
    content = await file.read()
    mime_type = file.content_type or "application/octet-stream"
    if mime_type == "application/octet-stream" and file.filename:
        ext = Path(file.filename).suffix.lower()
        ext_map = {
            ".pdf": "application/pdf",
            ".png": "image/png",
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".txt": "text/plain",
        }
        mime_type = ext_map.get(ext, mime_type)
    sha256, payload_warnings = validate_file_bytes(content, mime_type)
    extracted_text, extraction_status = extract_text_from_upload(content, mime_type)

    if not extracted_text:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Could not extract readable text from uploaded file (status: {extraction_status}).",
        )

    record = {
        "title": file.filename or "Uploaded Offer / Job Document",
        "description": extracted_text,
        "raw_text": extracted_text,
    }
    return _run_analysis(
        record=record,
        payload_warnings=payload_warnings,
        extracted_preview=extracted_text[:600],
        file_sha256=sha256,
    )
