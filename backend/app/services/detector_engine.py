"""Deterministic & heuristic recruitment fraud indicator engine.

Adapted from Sphoorthy-Hackathon-Promptwar & CodexMonarch-Promptwar-Hackathon
specifically for PS 01: Job & Internship Fraud Detection.
"""
from __future__ import annotations

import re
from urllib.parse import urlparse

from app.schemas import EvidenceItem, RiskIndicator
from ml.features import FREE_EMAIL_DOMAINS, SUSPICIOUS_TLDS, URL_SHORTENERS


def _find_matches(pattern: str, text: str) -> list[str]:
    return [m.group(0) for m in re.finditer(pattern, text, flags=re.IGNORECASE)][:4]


def detect_job_fraud_indicators(
    full_text: str,
    recruiter_email: str = "",
    application_url: str = "",
    payload_warnings: list[str] | None = None,
) -> list[RiskIndicator]:
    indicators: list[RiskIndicator] = []
    combined_email_text = f"{recruiter_email} {full_text}".strip()
    combined_url_text = f"{application_url} {full_text}".strip()

    if payload_warnings:
        indicators.append(RiskIndicator(
            indicator_id="DOC-SEC-001",
            name="Suspicious Active Payload in Offer Document",
            severity="critical",
            detection_method="deterministic",
            source="CodexMonarch Document Security",
            explanation="Uploaded file contains embedded script, launch, or executable signatures.",
            score_contribution=45,
            evidence=[EvidenceItem(evidence_type="payload_signature", snippet=w, location="file_bytes") for w in payload_warnings[:3]],
        ))

    # 1. Upfront fee / deposit demand
    fee_hits = _find_matches(
        r"\b(registration fee|security deposit|training fee|processing fee|laptop deposit|"
        r"id card fee|refundable deposit|onboarding fee|kit fee|joining fee|"
        r"verification charge|pay\s*(?:rs\.?|inr|₹|\$|usd)?\s*\d+)\b",
        full_text,
    )
    if fee_hits:
        indicators.append(RiskIndicator(
            indicator_id="JOB-FEE-001",
            name="Upfront Payment or Registration Fee Demand",
            severity="critical",
            detection_method="deterministic",
            source="Recruitment Rule Engine",
            explanation="Legitimate employers never ask candidates to pay registration, training, laptop, or security fees.",
            score_contribution=45,
            evidence=[EvidenceItem(evidence_type="fee_demand", snippet=h, location="posting_text") for h in fee_hits],
        ))

    # 2. Free webmail recruiter domain
    emails = re.findall(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+\.[A-Za-z]{2,})", combined_email_text)
    free_hits = [e for e in re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", combined_email_text)
                 if e.split("@", 1)[1].lower() in FREE_EMAIL_DOMAINS]
    if free_hits:
        indicators.append(RiskIndicator(
            indicator_id="JOB-MAIL-001",
            name="Recruiter Using Free Webmail Domain",
            severity="high",
            detection_method="deterministic",
            source="Recruitment Rule Engine",
            explanation="Corporate HR teams normally use an official company domain rather than free Gmail/Yahoo/Outlook accounts.",
            score_contribution=24,
            evidence=[EvidenceItem(evidence_type="email_domain", snippet=h, location="recruiter_contact") for h in free_hits[:3]],
        ))

    # 3. Messaging-app-only recruitment
    msg_hits = _find_matches(
        r"\b(whatsapp|telegram|wa\.me/\S+|t\.me/\S+|ping on whatsapp|message on whatsapp|dm on telegram)\b",
        combined_url_text,
    )
    if msg_hits:
        indicators.append(RiskIndicator(
            indicator_id="JOB-MSG-001",
            name="Unofficial Messaging-App Recruitment Channel",
            severity="high",
            detection_method="heuristic",
            source="Recruitment Rule Engine",
            explanation="Conducting hiring or onboarding exclusively over WhatsApp/Telegram is a common hallmark of job scams.",
            score_contribution=22,
            evidence=[EvidenceItem(evidence_type="messaging_channel", snippet=h, location="contact") for h in msg_hits],
        ))

    # 4. Unrealistic hiring or compensation promises
    unrealistic_hits = _find_matches(
        r"\b(no interview|without interview|direct joining|instant offer|guaranteed job|100% placement|"
        r"spot offer|earn\s*(?:rs\.?|inr|₹|\$)?\s*\d{3,6}\s*(?:daily|per day|per week|weekly|hourly)|"
        r"unlimited income|passive income|copy[- ]paste job)\b",
        full_text,
    )
    if unrealistic_hits:
        indicators.append(RiskIndicator(
            indicator_id="JOB-CLAIM-001",
            name="Unrealistic Hiring or Compensation Promise",
            severity="high",
            detection_method="heuristic",
            source="Recruitment Rule Engine",
            explanation="Promises direct joining without interviews, guaranteed placement, or implausibly high daily/weekly payouts.",
            score_contribution=26,
            evidence=[EvidenceItem(evidence_type="unrealistic_claim", snippet=h, location="posting_text") for h in unrealistic_hits],
        ))

    # 5. Sensitive KYC / banking / OTP request
    kyc_hits = _find_matches(
        r"\b(aadhaar|aadhar|pan card|bank account|ifsc|upi pin|otp|cvv|credit card|debit card|send bank details)\b",
        full_text,
    )
    if kyc_hits:
        indicators.append(RiskIndicator(
            indicator_id="JOB-KYC-001",
            name="Premature Sensitive KYC or Banking Data Request",
            severity="critical",
            detection_method="deterministic",
            source="Identity Protection Engine",
            explanation="Requests Aadhaar, PAN, bank details, or OTPs prior to verified hiring—high risk of identity theft.",
            score_contribution=35,
            evidence=[EvidenceItem(evidence_type="kyc_request", snippet=h, location="posting_text") for h in kyc_hits],
        ))

    # 6. Artificial urgency
    urgency_hits = _find_matches(
        r"\b(urgent hiring|within 24 hours|only \d+ seats? left|offer expires today|act fast|last chance|hurry up)\b",
        full_text,
    )
    if urgency_hits:
        indicators.append(RiskIndicator(
            indicator_id="JOB-URG-001",
            name="High-Pressure Urgency Language",
            severity="medium",
            detection_method="heuristic",
            source="Recruitment Rule Engine",
            explanation="Uses artificial deadlines or scarcity to pressure candidates into skipping due diligence.",
            score_contribution=16,
            evidence=[EvidenceItem(evidence_type="urgency_phrase", snippet=h, location="posting_text") for h in urgency_hits],
        ))

    # 7. URL structural checks (normalize bare application_url without scheme)
    app_url_clean = application_url.strip()
    if app_url_clean and "://" not in app_url_clean and "." in app_url_clean:
        app_url_clean = f"https://{app_url_clean}"
    urls = re.findall(r"https?://[^\s<>\"']+", f"{app_url_clean} {full_text}")
    for u in urls[:5]:
        parsed = urlparse(u)
        host = (parsed.hostname or "").lower()
        if parsed.scheme == "http":
            indicators.append(RiskIndicator(
                indicator_id="JOB-URL-001",
                name="Unencrypted HTTP Application Link",
                severity="medium",
                detection_method="deterministic",
                source="URL Structural Analyzer",
                explanation="Application portal uses unencrypted HTTP instead of HTTPS.",
                score_contribution=12,
                evidence=[EvidenceItem(evidence_type="scheme", snippet=u[:120], location="application_url")],
            ))
        if host in URL_SHORTENERS:
            indicators.append(RiskIndicator(
                indicator_id="JOB-URL-002",
                name="Obfuscated URL Shortener",
                severity="medium",
                detection_method="deterministic",
                source="URL Structural Analyzer",
                explanation="Uses a URL shortener that conceals the true destination domain.",
                score_contribution=18,
                evidence=[EvidenceItem(evidence_type="shortener", snippet=host, location="application_url")],
            ))
        if any(host.endswith(tld) for tld in SUSPICIOUS_TLDS):
            indicators.append(RiskIndicator(
                indicator_id="JOB-URL-003",
                name="High-Abuse Top-Level Domain",
                severity="high",
                detection_method="heuristic",
                source="URL Structural Analyzer",
                explanation="Application link uses a disposable TLD frequently abused in phishing campaigns.",
                score_contribution=20,
                evidence=[EvidenceItem(evidence_type="suspicious_tld", snippet=host, location="application_url")],
            ))
        if re.match(r"^\d{1,3}(\.\d{1,3}){3}$", host):
            indicators.append(RiskIndicator(
                indicator_id="JOB-URL-004",
                name="Raw IP Address Application Portal",
                severity="high",
                detection_method="deterministic",
                source="URL Structural Analyzer",
                explanation="Application URL points to a raw IPv4 address instead of an official company domain.",
                score_contribution=25,
                evidence=[EvidenceItem(evidence_type="ip_host", snippet=host, location="application_url")],
            ))

    # Deduplicate indicator_ids while preserving order
    seen: set[str] = set()
    unique: list[RiskIndicator] = []
    for ind in indicators:
        if ind.indicator_id not in seen:
            seen.add(ind.indicator_id)
            unique.append(ind)
    return unique
