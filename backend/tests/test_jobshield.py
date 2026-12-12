"""Pytest suite for JobShield AI backend & trained ML model."""
from __future__ import annotations

import sys
from pathlib import Path

from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.main import app

client = TestClient(app)


def test_health_and_model_metrics():
    res = client.get("/api/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["test_f1"] >= 0.90

    m = client.get("/api/model-metrics")
    assert m.status_code == 200
    card = m.json()
    assert "test_metrics" in card
    assert len(card["top_fraud_signals"]) > 0


def test_analyze_fraudulent_internship():
    res = client.post(
        "/api/analyze",
        json={
            "title": "Software Developer Intern",
            "company": "TCS Hiring Cell",
            "recruiter_email": "hr.recruitment2026@gmail.com",
            "salary_or_stipend": "Rs 45,000 / month",
            "employment_type": "Internship",
            "application_url": "https://bit.ly/apply-instant-job26",
            "description": (
                "Congratulations! Pay a refundable registration fee of Rs. 1499 within 24 hours "
                "for direct joining with no interview. 100% placement guarantee!"
            ),
            "requirements": "Send payment screenshot on WhatsApp.",
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert data["verdict"] == "Likely Fraudulent"
    assert data["risk_score"] >= 75
    assert data["ml_fraud_probability"] >= 0.7
    ind_ids = {i["indicator_id"] for i in data["indicators"]}
    assert "JOB-FEE-001" in ind_ids
    assert "JOB-MAIL-001" in ind_ids
    assert len(data["ml_attributions"]) > 0


def test_analyze_legitimate_internship():
    res = client.post(
        "/api/analyze",
        json={
            "title": "Software Engineering Intern",
            "company": "Razorpay",
            "recruiter_email": "careers@razorpay.com",
            "salary_or_stipend": "Rs 45,000 / month",
            "employment_type": "Internship",
            "application_url": "https://razorpay.com/jobs",
            "description": (
                "Join our core platform engineering team for a 6-month summer internship. "
                "Build REST APIs, write unit tests, and collaborate with senior engineers. "
                "Laptop and onboarding kit provided free of cost."
            ),
            "requirements": "Coding assessment followed by 2 technical interview rounds.",
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert data["verdict"] == "Legitimate"
    assert data["risk_score"] < 25
    assert data["ml_fraud_probability"] < 0.3


def test_analyze_file_txt_and_spoof_rejection():
    scam_txt = (
        b"Urgent hiring! Pay registration fee of Rs 1500 via WhatsApp for direct joining "
        b"at hr.desk@gmail.com with no interview."
    )
    res = client.post(
        "/api/analyze-file",
        files={"file": ("offer.txt", scam_txt, "text/plain")},
    )
    assert res.status_code == 200
    assert res.json()["verdict"] == "Likely Fraudulent"
    assert res.json()["file_sha256"]

    # Spoofed PDF header
    res_bad = client.post(
        "/api/analyze-file",
        files={"file": ("fake.pdf", b"NOT_A_REAL_PDF", "application/pdf")},
    )
    assert res_bad.status_code == 400


def test_unseen_edge_cases_no_false_positives():
    # Legitimate early-stage startup using Gmail + Google Forms + 2 technical interviews
    res_startup = client.post(
        "/api/analyze",
        json={
            "title": "Full Stack Intern",
            "company": "KiranTech Labs",
            "recruiter_email": "founders.kirantech@gmail.com",
            "salary_or_stipend": "Rs 15,000 / month",
            "employment_type": "Internship",
            "application_url": "https://forms.gle/abc123",
            "description": (
                "Early-stage SaaS startup building developer tools in React and FastAPI. "
                "3-month remote internship with mentorship and 2 technical interview rounds."
            ),
            "requirements": "GitHub portfolio and basic React/Python knowledge.",
        },
    )
    assert res_startup.status_code == 200
    assert res_startup.json()["verdict"] == "Legitimate"

    # Legitimate concise FAANG internship
    res_faang = client.post(
        "/api/analyze",
        json={
            "title": "STEP Intern 2026",
            "company": "Google",
            "recruiter_email": "university-recruiting@google.com",
            "salary_or_stipend": "Rs 1,10,000 / month",
            "employment_type": "Internship",
            "application_url": "https://careers.google.com/jobs",
            "description": (
                "12-week software engineering internship for second-year computer science students. "
                "Work on production systems with a dedicated host and co-host."
            ),
            "requirements": "Data structures and algorithms in C++, Java, or Python. 2 coding interviews.",
        },
    )
    assert res_faang.status_code == 200
    assert res_faang.json()["verdict"] == "Legitimate"

    # Subtle scam without explicit fee keyword
    res_subtle = client.post(
        "/api/analyze",
        json={
            "title": "Remote Administrative Assistant",
            "company": "Global Horizon Staffing",
            "recruiter_email": "hr.globalhorizon@outlook.com",
            "salary_or_stipend": "$3,800 / month",
            "employment_type": "Part-Time",
            "application_url": "",
            "description": (
                "We are looking for a remote assistant to process vendor invoices and forward client payments. "
                "Flexible 2 hours/day schedule. A check will be sent to purchase your home office software."
            ),
            "requirements": "No prior experience required. Immediate start after quick Telegram chat.",
        },
    )
    assert res_subtle.status_code == 200
    assert res_subtle.json()["verdict"] == "Likely Fraudulent"

