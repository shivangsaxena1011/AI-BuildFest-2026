"use client";

import { AlertTriangle, CheckCircle2, ShieldAlert, ShieldCheck, Sparkles } from "lucide-react";
import type { AnalyzeResponse } from "@/types/api";

export function ResultPanel({ result }: { result: AnalyzeResponse }) {
  const isFraud = result.verdict === "Likely Fraudulent";
  const isSuspicious = result.verdict === "Suspicious";

  const badgeClass = isFraud
    ? "bg-rose-500/15 text-rose-300 border-rose-500/40"
    : isSuspicious
    ? "bg-amber-500/15 text-amber-300 border-amber-500/40"
    : "bg-emerald-500/15 text-emerald-300 border-emerald-500/40";

  const barColor =
    result.risk_score >= 75
      ? "bg-rose-500"
      : result.risk_score >= 50
      ? "bg-orange-500"
      : result.risk_score >= 25
      ? "bg-amber-400"
      : "bg-emerald-500";

  return (
    <section aria-label="Analysis Result" className="space-y-6">
      {/* Top Verdict Card */}
      <div className="rounded-2xl border border-slate-800 bg-slate-900/80 p-6 shadow-xl">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            {isFraud ? (
              <ShieldAlert className="h-9 w-9 text-rose-400" aria-hidden="true" />
            ) : isSuspicious ? (
              <AlertTriangle className="h-9 w-9 text-amber-400" aria-hidden="true" />
            ) : (
              <ShieldCheck className="h-9 w-9 text-emerald-400" aria-hidden="true" />
            )}
            <div>
              <p className="text-xs uppercase tracking-wider text-slate-400">Assessment Verdict</p>
              <h2 className="text-2xl font-bold text-white">{result.verdict}</h2>
            </div>
          </div>

          <span className={`rounded-full border px-4 py-1.5 text-sm font-semibold ${badgeClass}`}>
            {result.risk_level} · {result.risk_score}/100
          </span>
        </div>

        <div className="mt-5">
          <div className="mb-1.5 flex justify-between text-xs text-slate-400">
            <span>Overall Fraud Risk Score</span>
            <span className="font-mono text-slate-200">{result.risk_score}%</span>
          </div>
          <div className="h-3 w-full overflow-hidden rounded-full bg-slate-800">
            <div
              className={`h-full transition-all duration-500 ${barColor}`}
              style={{ width: `${result.risk_score}%` }}
            />
          </div>
        </div>

        <div className="mt-5 grid grid-cols-1 gap-3 sm:grid-cols-3">
          <div className="rounded-xl border border-slate-800 bg-slate-950/60 p-3">
            <p className="text-xs text-slate-400">Trained AI Model Probability</p>
            <p className="mt-1 text-lg font-bold text-indigo-300">
              {(result.ml_fraud_probability * 100).toFixed(1)}%
            </p>
            <p className="text-[11px] text-slate-500">{result.ml_model_name}</p>
          </div>
          <div className="rounded-xl border border-slate-800 bg-slate-950/60 p-3">
            <p className="text-xs text-slate-400">Rule Engine Risk Score</p>
            <p className="mt-1 text-lg font-bold text-cyan-300">{result.rule_score}/100</p>
            <p className="text-[11px] text-slate-500">{result.indicators.length} indicator(s) triggered</p>
          </div>
          <div className="rounded-xl border border-slate-800 bg-slate-950/60 p-3">
            <p className="text-xs text-slate-400">Document Integrity</p>
            <p className="mt-1 truncate font-mono text-xs text-slate-300">
              {result.file_sha256 ? `SHA-256: ${result.file_sha256.slice(0, 14)}...` : "Text / Form Input"}
            </p>
            <p className="text-[11px] text-slate-500">Magic-byte & payload verified</p>
          </div>
        </div>
      </div>

      {/* ML Feature & Token Attributions */}
      {result.ml_attributions.length > 0 && (
        <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-6">
          <div className="mb-3 flex items-center gap-2">
            <Sparkles className="h-5 w-5 text-indigo-400" aria-hidden="true" />
            <h3 className="text-base font-semibold text-white">
              Trained AI Model Signal Attributions
            </h3>
          </div>
          <p className="mb-4 text-xs text-slate-400">
            Top words and engineered recruitment features influencing the trained classifier on this posting:
          </p>
          <div className="flex flex-wrap gap-2">
            {result.ml_attributions.map((attr, idx) => (
              <span
                key={idx}
                className={`inline-flex items-center gap-1.5 rounded-lg border px-3 py-1 text-xs font-medium ${
                  attr.direction === "fraud_risk"
                    ? "border-rose-500/30 bg-rose-500/10 text-rose-300"
                    : "border-emerald-500/30 bg-emerald-500/10 text-emerald-300"
                }`}
              >
                <span>{attr.feature}</span>
                <span className="font-mono opacity-80">
                  {attr.contribution > 0 ? `+${attr.contribution.toFixed(2)}` : attr.contribution.toFixed(2)}
                </span>
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Triggered Evidence Indicators */}
      <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-6">
        <h3 className="mb-4 text-base font-semibold text-white">
          Detected Risk Indicators & Evidence ({result.indicators.length})
        </h3>
        {result.indicators.length === 0 ? (
          <div className="flex items-center gap-2 rounded-xl border border-emerald-500/20 bg-emerald-500/5 p-4 text-sm text-emerald-300">
            <CheckCircle2 className="h-5 w-5 shrink-0" />
            <span>No deterministic scam indicators were triggered in this posting.</span>
          </div>
        ) : (
          <div className="space-y-3">
            {result.indicators.map((ind) => (
              <div
                key={ind.indicator_id}
                className="rounded-xl border border-slate-800 bg-slate-950/60 p-4"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <span className="rounded bg-slate-800 px-2 py-0.5 font-mono text-xs text-slate-300">
                      {ind.indicator_id}
                    </span>
                    <span className="font-semibold text-white">{ind.name}</span>
                  </div>
                  <span className="rounded-full bg-slate-800 px-2.5 py-0.5 text-xs uppercase text-slate-300">
                    {ind.severity} · {ind.detection_method}
                  </span>
                </div>
                <p className="mt-2 text-sm text-slate-300">{ind.explanation}</p>
                {ind.evidence.length > 0 && (
                  <div className="mt-2 flex flex-wrap gap-2">
                    {ind.evidence.map((ev, i) => (
                      <code
                        key={i}
                        className="rounded border border-amber-500/30 bg-amber-500/10 px-2 py-0.5 text-xs text-amber-200"
                      >
                        &ldquo;{ev.snippet}&rdquo;
                      </code>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>

      {/* 6-Part Explainable Report */}
      <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-6">
        <h3 className="mb-4 text-base font-semibold text-white">Explainable Safety Report</h3>
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          <div className="rounded-xl border border-slate-800 bg-slate-950/50 p-4">
            <p className="text-xs font-semibold uppercase text-slate-400">What Was Analyzed</p>
            <p className="mt-1 text-sm text-slate-200">{result.explanation.what_was_analyzed}</p>
          </div>
          <div className="rounded-xl border border-slate-800 bg-slate-950/50 p-4">
            <p className="text-xs font-semibold uppercase text-slate-400">Why It Matters</p>
            <p className="mt-1 text-sm text-slate-200">{result.explanation.why_it_matters}</p>
          </div>
          <div className="rounded-xl border border-slate-800 bg-slate-950/50 p-4">
            <p className="text-xs font-semibold uppercase text-slate-400">Suspicious Summary</p>
            <p className="mt-1 text-sm text-slate-200">{result.explanation.suspicious_indicators_summary}</p>
          </div>
          <div className="rounded-xl border border-slate-800 bg-slate-950/50 p-4">
            <p className="text-xs font-semibold uppercase text-slate-400">Supporting Evidence</p>
            <p className="mt-1 text-sm text-slate-200">{result.explanation.supporting_evidence_summary}</p>
          </div>
        </div>

        <div className="mt-4 rounded-xl border border-indigo-500/20 bg-indigo-500/5 p-4">
          <p className="text-xs font-semibold uppercase text-indigo-300">Recommended Next Steps</p>
          <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-slate-200">
            {result.explanation.recommended_next_steps.map((step, i) => (
              <li key={i}>{step}</li>
            ))}
          </ul>
        </div>
      </div>
    </section>
  );
}
