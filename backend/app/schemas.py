"""Pydantic schemas for JobShield AI (PS 01)."""
from __future__ import annotations

from typing import Literal, Optional
from pydantic import BaseModel, Field


class AnalyzeRequest(BaseModel):
    raw_text: str = Field(default="", description="Optional raw pasted job/internship posting or email")
    title: str = Field(default="", description="Job or internship title")
    company: str = Field(default="", description="Company or organization name")
    recruiter_email: str = Field(default="", description="Recruiter email address")
    salary_or_stipend: str = Field(default="", description="Offered salary, CTC, or stipend")
    employment_type: str = Field(default="Internship", description="Internship, Full-Time, Part-Time, etc.")
    application_url: str = Field(default="", description="Application or offer verification URL")
    description: str = Field(default="", description="Job/internship description")
    requirements: str = Field(default="", description="Eligibility and application requirements")


class EvidenceItem(BaseModel):
    evidence_type: str
    snippet: str
    location: str


class RiskIndicator(BaseModel):
    indicator_id: str
    name: str
    severity: Literal["low", "medium", "high", "critical"]
    detection_method: Literal["deterministic", "heuristic", "ml_model"]
    source: str
    explanation: str
    score_contribution: int
    evidence: list[EvidenceItem] = Field(default_factory=list)


class MLSignalAttribution(BaseModel):
    feature: str
    contribution: float
    direction: Literal["fraud_risk", "legitimate_signal"]


class ExplanationReport(BaseModel):
    what_was_analyzed: str
    suspicious_indicators_summary: str
    supporting_evidence_summary: str
    why_it_matters: str
    what_could_not_be_verified: list[str]
    recommended_next_steps: list[str]


class AnalyzeResponse(BaseModel):
    verdict: Literal["Legitimate", "Suspicious", "Likely Fraudulent"]
    risk_score: int = Field(ge=0, le=100)
    risk_level: Literal["Low Risk", "Moderate Risk", "High Risk", "Critical Risk"]
    ml_fraud_probability: float = Field(ge=0.0, le=1.0)
    ml_model_name: str
    rule_score: int = Field(ge=0, le=100)
    indicators: list[RiskIndicator]
    ml_attributions: list[MLSignalAttribution]
    explanation: ExplanationReport
    extracted_text_preview: Optional[str] = None
    file_sha256: Optional[str] = None
