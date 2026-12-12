"""ML model loader, per-sample attribution, and hybrid risk fusion."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd

from app.schemas import MLSignalAttribution, RiskIndicator
from ml.features import (
    ENGINEERED_FEATURE_NAMES,
    build_feature_matrix,
    extract_combined_text,
)

ARTIFACTS_DIR = Path(__file__).resolve().parent.parent.parent / "ml" / "artifacts"


@lru_cache(maxsize=1)
def get_model_bundle() -> tuple[Any, Any, dict[str, Any]]:
    model = joblib.load(ARTIFACTS_DIR / "job_fraud_model.joblib")
    explainer = joblib.load(ARTIFACTS_DIR / "job_fraud_explainer.joblib")
    with (ARTIFACTS_DIR / "model_card.json").open("r", encoding="utf-8") as f:
        model_card = json.load(f)
    return model, explainer, model_card


def _record_to_df(record: dict[str, Any]) -> pd.DataFrame:
    text = extract_combined_text(record)
    eng = build_feature_matrix([record])
    df = pd.DataFrame(eng, columns=ENGINEERED_FEATURE_NAMES)
    df.insert(0, "combined_text", [text])
    return df


def predict_with_attributions(record: dict[str, Any]) -> tuple[float, str, list[MLSignalAttribution]]:
    """Run trained ML model and compute per-sample feature/token attributions."""
    model, explainer, card = get_model_bundle()
    df = _record_to_df(record)

    prob = float(model.predict_proba(df)[0, 1])

    # Compute local linear contribution (x_i * coef_i) using the explainer pipeline
    pre = explainer.named_steps["preprocessor"]
    clf = explainer.named_steps["classifier"]
    X_vec = pre.transform(df)
    coefs = clf.coef_[0]

    word_names = [f"term: '{t}'" for t in pre.named_transformers_["word_tfidf"].get_feature_names_out()]
    char_names = [f"char: '{t}'" for t in pre.named_transformers_["char_tfidf"].get_feature_names_out()]
    num_names = [f"signal: {t.replace('_', ' ')}" for t in ENGINEERED_FEATURE_NAMES]
    all_names = word_names + char_names + num_names

    # Element-wise contribution
    if hasattr(X_vec, "toarray"):
        x_arr = X_vec.toarray()[0]
    else:
        x_arr = np.asarray(X_vec)[0]

    contribs = x_arr * coefs

    attributions: list[MLSignalAttribution] = []
    # Gather top positive (fraud) and negative (legit) excluding noisy char n-grams
    indexed = [
        (all_names[i], float(contribs[i]))
        for i in range(len(all_names))
        if not all_names[i].startswith("char:") and abs(float(contribs[i])) > 0.03
    ]
    pos = sorted([x for x in indexed if x[1] > 0], key=lambda x: x[1], reverse=True)[:5]
    neg = sorted([x for x in indexed if x[1] < 0], key=lambda x: x[1])[:4]

    for name, val in pos:
        attributions.append(MLSignalAttribution(feature=name, contribution=round(val, 4), direction="fraud_risk"))
    for name, val in neg:
        attributions.append(MLSignalAttribution(feature=name, contribution=round(val, 4), direction="legitimate_signal"))

    return prob, str(card.get("model_name", "JobShield-ML")), attributions


def fuse_risk_score(ml_prob: float, indicators: list[RiskIndicator]) -> tuple[int, int, str, str]:
    """Fuse trained ML probability with deterministic rule indicators."""
    rule_score = min(100, sum(ind.score_contribution for ind in indicators))
    ml_score = ml_prob * 100.0
    fused = int(round(0.65 * ml_score + 0.35 * rule_score))

    # Critical deterministic safety floor (e.g. upfront fee or KYC/OTP request)
    has_critical = any(ind.severity == "critical" for ind in indicators)
    if has_critical and fused < 75:
        fused = max(fused, 75)

    fused = max(0, min(100, fused))

    if fused >= 75:
        risk_level = "Critical Risk"
        verdict = "Likely Fraudulent"
    elif fused >= 50:
        risk_level = "High Risk"
        verdict = "Likely Fraudulent"
    elif fused >= 25:
        risk_level = "Moderate Risk"
        verdict = "Suspicious"
    else:
        risk_level = "Low Risk"
        verdict = "Legitimate"

    return fused, rule_score, risk_level, verdict
