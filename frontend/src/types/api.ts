export interface EvidenceItem {
  evidence_type: string;
  snippet: string;
  location: string;
}

export interface RiskIndicator {
  indicator_id: string;
  name: string;
  severity: "low" | "medium" | "high" | "critical";
  detection_method: "deterministic" | "heuristic" | "ml_model";
  source: string;
  explanation: string;
  score_contribution: number;
  evidence: EvidenceItem[];
}

export interface MLSignalAttribution {
  feature: string;
  contribution: number;
  direction: "fraud_risk" | "legitimate_signal";
}

export interface ExplanationReport {
  what_was_analyzed: string;
  suspicious_indicators_summary: string;
  supporting_evidence_summary: string;
  why_it_matters: string;
  what_could_not_be_verified: string[];
  recommended_next_steps: string[];
}

export interface AnalyzeResponse {
  verdict: "Legitimate" | "Suspicious" | "Likely Fraudulent";
  risk_score: number;
  risk_level: "Low Risk" | "Moderate Risk" | "High Risk" | "Critical Risk";
  ml_fraud_probability: number;
  ml_model_name: string;
  rule_score: number;
  indicators: RiskIndicator[];
  ml_attributions: MLSignalAttribution[];
  explanation: ExplanationReport;
  extracted_text_preview?: string | null;
  file_sha256?: string | null;
}

export interface ModelCard {
  model_name: string;
  selected_architecture: string;
  trained_at: string;
  dataset: {
    total_samples: number;
    fraud_samples: number;
    legitimate_samples: number;
    archetypes: Record<string, number>;
  };
  cv_benchmark: Record<string, { cv_f1_mean: number; cv_f1_std: number }>;
  test_metrics: {
    accuracy: number;
    precision: number;
    recall: number;
    f1_score: number;
    roc_auc: number;
    confusion_matrix: number[][];
    test_samples: number;
    train_samples: number;
  };
  top_fraud_signals: { feature: string; weight: number }[];
  top_legitimate_signals: { feature: string; weight: number }[];
}
