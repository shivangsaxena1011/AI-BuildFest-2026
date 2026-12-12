"""Train, benchmark, and persist the Job & Internship Fraud Detection AI Model."""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import MinMaxScaler
from sklearn.svm import LinearSVC

# Ensure backend/ is importable
BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from ml.build_dataset import generate_dataset
from ml.features import (
    ENGINEERED_FEATURE_NAMES,
    build_feature_matrix,
    extract_combined_text,
)


def records_to_dataframe(records: list[dict]) -> pd.DataFrame:
    """Convert raw posting dicts into the exact DataFrame schema expected by the Pipeline."""
    texts = [extract_combined_text(r) for r in records]
    eng_matrix = build_feature_matrix(records)
    df = pd.DataFrame(eng_matrix, columns=ENGINEERED_FEATURE_NAMES)
    df.insert(0, "combined_text", texts)
    return df


def build_preprocessor() -> ColumnTransformer:
    return ColumnTransformer(
        transformers=[
            (
                "word_tfidf",
                TfidfVectorizer(
                    ngram_range=(1, 2),
                    max_features=4000,
                    sublinear_tf=True,
                    strip_accents="unicode",
                ),
                "combined_text",
            ),
            (
                "char_tfidf",
                TfidfVectorizer(
                    analyzer="char_wb",
                    ngram_range=(3, 5),
                    max_features=3000,
                    sublinear_tf=True,
                ),
                "combined_text",
            ),
            ("num_features", MinMaxScaler(), ENGINEERED_FEATURE_NAMES),
        ],
        remainder="drop",
    )


def train_and_evaluate() -> dict:
    ml_dir = Path(__file__).resolve().parent
    data_path = ml_dir / "data" / "job_postings_dataset.csv"
    artifacts_dir = ml_dir / "artifacts"
    artifacts_dir.mkdir(parents=True, exist_ok=True)

    if not data_path.exists():
        generate_dataset(data_path, n_per_class=400)

    raw_df = pd.read_csv(data_path).fillna("")
    records = raw_df.to_dict(orient="records")
    X = records_to_dataframe(records)
    y = raw_df["label"].astype(int).values

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, stratify=y, random_state=42
    )

    candidates = {
        "LogisticRegression": LogisticRegression(max_iter=1500, C=2.0, random_state=42),
        "RandomForest": RandomForestClassifier(
            n_estimators=250, max_depth=18, random_state=42, n_jobs=-1
        ),
        "HybridVotingEnsemble": VotingClassifier(
            estimators=[
                ("lr", LogisticRegression(max_iter=1500, C=2.0, random_state=42)),
                ("svc", CalibratedClassifierCV(LinearSVC(C=1.0, random_state=42), cv=3)),
                ("rf", RandomForestClassifier(n_estimators=200, max_depth=18, random_state=42, n_jobs=-1)),
            ],
            voting="soft",
            weights=[2, 2, 1],
        ),
    }

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_results: dict[str, dict[str, float]] = {}
    best_name = ""
    best_cv_f1 = -1.0
    best_pipeline: Pipeline | None = None

    for name, clf in candidates.items():
        pipe = Pipeline([
            ("preprocessor", build_preprocessor()),
            ("classifier", clf),
        ])
        scores = cross_val_score(pipe, X_train, y_train, cv=cv, scoring="f1")
        mean_f1 = float(np.mean(scores))
        std_f1 = float(np.std(scores))
        cv_results[name] = {"cv_f1_mean": round(mean_f1, 4), "cv_f1_std": round(std_f1, 4)}
        print(f"[CV] {name}: F1 = {mean_f1:.4f} (+/- {std_f1:.4f})")

        if mean_f1 > best_cv_f1:
            best_cv_f1 = mean_f1
            best_name = name
            best_pipeline = pipe

    assert best_pipeline is not None
    best_pipeline.fit(X_train, y_train)

    # Also fit a standalone LogisticRegression explainer for fast per-token feature attribution
    explainer_pipe = Pipeline([
        ("preprocessor", build_preprocessor()),
        ("classifier", LogisticRegression(max_iter=1500, C=2.0, random_state=42)),
    ])
    explainer_pipe.fit(X_train, y_train)

    y_pred = best_pipeline.predict(X_test)
    y_prob = best_pipeline.predict_proba(X_test)[:, 1]
    cm = confusion_matrix(y_test, y_pred).tolist()

    metrics = {
        "accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
        "precision": round(float(precision_score(y_test, y_pred)), 4),
        "recall": round(float(recall_score(y_test, y_pred)), 4),
        "f1_score": round(float(f1_score(y_test, y_pred)), 4),
        "roc_auc": round(float(roc_auc_score(y_test, y_prob)), 4),
        "confusion_matrix": cm,
        "test_samples": int(len(y_test)),
        "train_samples": int(len(y_train)),
    }

    # Extract top learned fraud vs. legitimate features from explainer_pipe
    pre = explainer_pipe.named_steps["preprocessor"]
    lr_clf = explainer_pipe.named_steps["classifier"]
    word_names = [f"word:{t}" for t in pre.named_transformers_["word_tfidf"].get_feature_names_out()]
    char_names = [f"char:{t}" for t in pre.named_transformers_["char_tfidf"].get_feature_names_out()]
    num_names = [f"feat:{t}" for t in ENGINEERED_FEATURE_NAMES]
    all_names = word_names + char_names + num_names
    coefs = lr_clf.coef_[0]

    top_fraud_idx = np.argsort(coefs)[::-1]
    top_fraud_signals = [
        {"feature": all_names[i], "weight": round(float(coefs[i]), 4)}
        for i in top_fraud_idx
        if not all_names[i].startswith("char:")
    ][:15]

    top_legit_idx = np.argsort(coefs)
    top_legit_signals = [
        {"feature": all_names[i], "weight": round(float(coefs[i]), 4)}
        for i in top_legit_idx
        if not all_names[i].startswith("char:")
    ][:15]

    archetype_counts = raw_df["scam_archetype"].value_counts().to_dict()

    model_card = {
        "model_name": f"JobShield-{best_name}",
        "selected_architecture": best_name,
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "dataset": {
            "total_samples": int(len(raw_df)),
            "fraud_samples": int((y == 1).sum()),
            "legitimate_samples": int((y == 0).sum()),
            "archetypes": archetype_counts,
        },
        "cv_benchmark": cv_results,
        "test_metrics": metrics,
        "top_fraud_signals": top_fraud_signals,
        "top_legitimate_signals": top_legit_signals,
    }

    joblib.dump(best_pipeline, artifacts_dir / "job_fraud_model.joblib")
    joblib.dump(explainer_pipe, artifacts_dir / "job_fraud_explainer.joblib")
    with (artifacts_dir / "model_card.json").open("w", encoding="utf-8") as f:
        json.dump(model_card, f, indent=2)

    print(f"\nSaved best model ({best_name}) -> {artifacts_dir / 'job_fraud_model.joblib'}")
    print(f"Test Metrics: {json.dumps(metrics, indent=2)}")
    return model_card


if __name__ == "__main__":
    train_and_evaluate()
