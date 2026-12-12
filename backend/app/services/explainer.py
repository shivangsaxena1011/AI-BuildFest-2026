"""6-part human-understandable explanation builder for JobShield AI."""
from __future__ import annotations

from app.schemas import ExplanationReport, MLSignalAttribution, RiskIndicator


def build_student_actions(risk_level: str, indicators: list[RiskIndicator]) -> list[str]:
    actions = [
        "Verify the job or internship directly on the company's official careers page before sharing personal details.",
        "Confirm that the recruiter's email domain matches the company's official website.",
        "Never pay registration, training, laptop, or security deposit fees for any job or internship.",
    ]
    ids = {i.indicator_id for i in indicators}
    if "JOB-KYC-001" in ids:
        actions.append("Do not share Aadhaar, PAN, bank account numbers, or OTPs prior to verified onboarding.")
    if "JOB-MSG-001" in ids:
        actions.append("Avoid interviews or offer confirmations conducted solely via WhatsApp or Telegram.")
    if risk_level in {"High Risk", "Critical Risk"}:
        actions.append(
            "If you already paid money or shared sensitive IDs, report immediately at cybercrime.gov.in or call 1930 (India)."
        )
    return actions


def build_explanation_report(
    ml_prob: float,
    risk_score: int,
    risk_level: str,
    verdict: str,
    indicators: list[RiskIndicator],
    attributions: list[MLSignalAttribution],
    recruiter_email: str,
    application_url: str,
) -> ExplanationReport:
    what_analyzed = (
        f"Evaluated posting text, salary/stipend claims, recruiter contact, and application links using "
        f"the trained JobShield ML classifier (fraud probability: {ml_prob * 100:.1f}%) and deterministic recruitment rules."
    )

    if indicators:
        names = ", ".join(i.name for i in indicators[:4])
        suspicious_summary = f"Detected {len(indicators)} risk indicator(s): {names}."
        snippets = [f"[{i.indicator_id}] {i.evidence[0].snippet}" for i in indicators[:3] if i.evidence]
        evidence_summary = "; ".join(snippets) if snippets else "Structural recruitment anomalies matched."
    else:
        top_ml = [a.feature for a in attributions if a.direction == "fraud_risk"][:3]
        if ml_prob >= 0.5 and top_ml:
            suspicious_summary = f"ML model flagged linguistic/structural fraud patterns ({', '.join(top_ml)})."
            evidence_summary = "Trained NLP & feature model detected patterns associated with fraudulent postings."
        else:
            suspicious_summary = "No major recruitment scam indicators were triggered."
            evidence_summary = "Posting structure, contact channels, and language align with standard legitimate listings."

    if risk_score >= 50:
        why_matters = (
            f"Classified as {verdict} ({risk_level}). High-severity signals indicate potential financial exploitation, "
            "fake offer-letter fraud, or identity theft."
        )
    elif risk_score >= 25:
        why_matters = (
            "Some cautionary patterns were detected. Independent verification of the recruiter and company is strongly advised."
        )
    else:
        why_matters = "Low fraud risk detected, though you should still verify the listing on the official company portal."

    unverified: list[str] = []
    if not recruiter_email.strip():
        unverified.append("No corporate recruiter email was provided to verify sender domain authenticity.")
    if not application_url.strip():
        unverified.append("No application URL was provided to inspect domain/TLS reputation.")
    if not unverified:
        unverified.append("Live corporate HR registry / MCA incorporation lookup is not connected in offline mode.")

    actions = build_student_actions(risk_level, indicators)

    return ExplanationReport(
        what_was_analyzed=what_analyzed,
        suspicious_indicators_summary=suspicious_summary,
        supporting_evidence_summary=evidence_summary,
        why_it_matters=why_matters,
        what_could_not_be_verified=unverified,
        recommended_next_steps=actions,
    )
