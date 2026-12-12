"""Shared feature engineering for Job & Internship Fraud Detection (train + inference)."""
from __future__ import annotations

import re
from typing import Any
from urllib.parse import urlparse

import numpy as np

FREE_EMAIL_DOMAINS = {
    "gmail.com", "yahoo.com", "hotmail.com", "outlook.com",
    "protonmail.com", "aol.com", "rediffmail.com", "ymail.com", "mail.com",
}
URL_SHORTENERS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly",
    "is.gd", "buff.ly", "rb.gy", "cutt.ly", "shorturl.at",
}
SUSPICIOUS_TLDS = (
    ".xyz", ".top", ".tk", ".ml", ".ga", ".cf", ".gq", ".icu", ".buzz", ".click", ".work", ".loan"
)

ENGINEERED_FEATURE_NAMES = [
    "has_upfront_fee",
    "uses_free_email",
    "has_messaging_only",
    "has_no_interview",
    "has_unrealistic_earning",
    "has_urgency_pressure",
    "has_sensitive_kyc_request",
    "has_url_shortener",
    "has_suspicious_tld",
    "has_raw_ip_url",
    "has_corporate_email",
    "has_structured_interview",
    "has_company_info",
    "uppercase_ratio",
    "exclamation_count",
    "digit_ratio",
    "salary_mentioned",
]


def _count_pattern(pattern: str, text: str) -> int:
    return len(re.findall(pattern, text, flags=re.IGNORECASE))


def extract_combined_text(record: dict[str, Any]) -> str:
    """Combine structured job posting fields into a single normalized text representation."""
    parts = [
        f"Title: {record.get('title', '') or ''}",
        f"Company: {record.get('company', '') or ''}",
        f"Type: {record.get('employment_type', '') or ''}",
        f"Salary: {record.get('salary_or_stipend', '') or ''}",
        f"Email: {record.get('recruiter_email', '') or ''}",
        f"URL: {record.get('application_url', '') or ''}",
        f"Description: {record.get('description', '') or ''}",
        f"Requirements: {record.get('requirements', '') or ''}",
    ]
    return "\n".join(p for p in parts if p.split(": ", 1)[1].strip())


def extract_engineered_features(record: dict[str, Any]) -> list[float]:
    """Extract 18 deterministic domain features from a job/internship posting."""
    title = str(record.get("title", "") or "")
    company = str(record.get("company", "") or "")
    email = str(record.get("recruiter_email", "") or "").lower()
    salary = str(record.get("salary_or_stipend", "") or "")
    url = str(record.get("application_url", "") or "").strip()
    desc = str(record.get("description", "") or "")
    reqs = str(record.get("requirements", "") or "")

    full_text = f"{title} {company} {salary} {desc} {reqs} {email} {url}"
    lower = full_text.lower()

    # 1. Upfront fee / deposit
    has_upfront_fee = float(bool(re.search(
        r"\b(registration fee|security deposit|training fee|processing fee|laptop deposit|"
        r"id card fee|refundable deposit|onboarding fee|pay\s*(?:rs\.?|inr|₹|\$|usd)?\s*\d+|"
        r"kit fee|joining fee|verification charge)\b",
        lower,
    )))

    # 2. Free webmail domain in recruiter email or body
    emails_found = re.findall(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+\.[A-Za-z]{2,})", f"{email} {full_text}")
    uses_free_email = float(any(dom.lower() in FREE_EMAIL_DOMAINS for dom in emails_found))

    # 3. Messaging app only (WhatsApp / Telegram)
    has_messaging_only = float(bool(re.search(
        r"\b(whatsapp|telegram|wa\.me/|t\.me/|ping on whatsapp|dm on telegram|message on whatsapp)\b",
        lower,
    )))

    # 4. No interview / direct joining / 100% placement
    has_no_interview = float(bool(re.search(
        r"\b(no interview|without interview|direct joining|instant offer|guaranteed job|"
        r"100% placement|selected without|direct selection|spot offer)\b",
        lower,
    )))

    # 5. Unrealistic daily/weekly earning promises
    has_unrealistic_earning = float(bool(re.search(
        r"\b(earn\s*(?:rs\.?|inr|₹|\$)?\s*\d{3,6}\s*(?:daily|per day|per week|weekly|hourly)|"
        r"unlimited income|passive income|work\s*1\s*hour|part[- ]time\s*typing|copy[- ]paste job|"
        r"guaranteed\s*(?:rs\.?|inr|₹|\$)?\s*\d+)\b",
        lower,
    )))

    # 6. Artificial urgency / threat language
    has_urgency_pressure = float(bool(re.search(
        r"\b(urgent hiring|within 24 hours|only \d+ seats? left|limited slots|offer expires today|"
        r"immediate payment|act fast|last chance|hurry up|apply immediately or lose)\b",
        lower,
    )))

    # 7. Sensitive KYC / banking / OTP info requested upfront
    has_sensitive_kyc_request = float(bool(re.search(
        r"\b(aadhaar|aadhar|pan card|bank account|ifsc|upi pin|otp|cvv|credit card|"
        r"debit card|passport copy before interview|send bank details)\b",
        lower,
    )))

    # 8-10. URL checks (include bare application_url without scheme)
    normalized_app_url = f"https://{url}" if (url and "://" not in url and "." in url) else url
    urls_found = re.findall(r"https?://[^\s<>\"']+", f"{normalized_app_url} {full_text}")
    has_url_shortener = 0.0
    has_suspicious_tld = 0.0
    has_raw_ip_url = 0.0
    for u in urls_found:
        host = (urlparse(u).hostname or "").lower()
        if host in URL_SHORTENERS:
            has_url_shortener = 1.0
        if any(host.endswith(tld) for tld in SUSPICIOUS_TLDS):
            has_suspicious_tld = 1.0
        if re.match(r"^\d{1,3}(\.\d{1,3}){3}$", host):
            has_raw_ip_url = 1.0

    # 11. Corporate domain email (non-free email present)
    has_corporate_email = float(any(dom.lower() not in FREE_EMAIL_DOMAINS for dom in emails_found))

    # 12. Structured interview / legitimate hiring signals
    has_structured_interview = float(bool(re.search(
        r"\b(technical round|coding assessment|coding interview|technical interview|"
        r"system design|hr round|panel interview|take-home assignment|"
        r"portfolio review|screening call|interview process|interview rounds|"
        r"online assessment|aptitude test)\b",
        lower,
    )))

    # 13. Company info present
    has_company_info = float(len(company.strip()) >= 3 and company.strip().lower() not in {"confidential", "unknown", "n/a", "hiring"})

    # 14-16. Bounded text statistics
    alpha_chars = [c for c in full_text if c.isalpha()]
    uppercase_ratio = float(sum(1 for c in alpha_chars if c.isupper()) / max(len(alpha_chars), 1))
    exclamation_count = float(min(full_text.count("!"), 20))
    digit_ratio = float(sum(1 for c in full_text if c.isdigit()) / max(len(full_text), 1))

    # 17. Salary mentioned
    salary_mentioned = float(bool(re.search(r"(\$|₹|rs\.?|inr|lpa|stipend|salary|ctc|per month|p\.a\.)", lower)))

    return [
        has_upfront_fee,
        uses_free_email,
        has_messaging_only,
        has_no_interview,
        has_unrealistic_earning,
        has_urgency_pressure,
        has_sensitive_kyc_request,
        has_url_shortener,
        has_suspicious_tld,
        has_raw_ip_url,
        has_corporate_email,
        has_structured_interview,
        has_company_info,
        uppercase_ratio,
        exclamation_count,
        digit_ratio,
        salary_mentioned,
    ]


def build_feature_matrix(records: list[dict[str, Any]]) -> np.ndarray:
    """Vectorize a batch of posting dicts into an (N, 18) numpy array."""
    return np.array([extract_engineered_features(r) for r in records], dtype=np.float64)
