"use client";

import { BarChart3, Cpu, Database } from "lucide-react";
import type { ModelCard } from "@/types/api";

export function ModelLabPanel({
  card,
  error,
  onRetry,
}: {
  card: ModelCard | null;
  error?: string | null;
  onRetry?: () => void;
}) {
  if (error) {
    return (
      <div className="rounded-2xl border border-amber-500/30 bg-amber-500/10 p-8 text-center">
        <p className="text-sm text-amber-200">{error}</p>
        {onRetry && (
          <button
            type="button"
            onClick={onRetry}
            className="mt-4 rounded-lg bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-500"
          >
            Retry
          </button>
        )}
      </div>
    );
  }

  if (!card) {
    return (
      <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-8 text-center text-slate-400">
        Loading trained AI model metrics...
      </div>
    );
  }

  const m = card.test_metrics;
  const cm = m.confusion_matrix;

  return (
    <div className="space-y-6">
      <div className="rounded-2xl border border-slate-800 bg-slate-900/80 p-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <Cpu className="h-7 w-7 text-indigo-400" />
            <div>
              <h2 className="text-xl font-bold text-white">{card.model_name}</h2>
              <p className="text-xs text-slate-400">
                Hybrid Word + Char TF-IDF + 17 Engineered Recruitment Features
              </p>
            </div>
          </div>
          <span className="rounded-full border border-emerald-500/30 bg-emerald-500/10 px-3 py-1 text-xs font-semibold text-emerald-300">
            Held-out Test F1: {(m.f1_score * 100).toFixed(1)}%
          </span>
        </div>

        <div className="mt-5 grid grid-cols-2 gap-3 sm:grid-cols-5">
          {[
            ["Accuracy", `${(m.accuracy * 100).toFixed(1)}%`],
            ["Precision", `${(m.precision * 100).toFixed(1)}%`],
            ["Recall", `${(m.recall * 100).toFixed(1)}%`],
            ["F1 Score", `${(m.f1_score * 100).toFixed(1)}%`],
            ["ROC-AUC", `${(m.roc_auc * 100).toFixed(1)}%`],
          ].map(([label, val]) => (
            <div key={label} className="rounded-xl border border-slate-800 bg-slate-950/60 p-3">
              <p className="text-xs text-slate-400">{label}</p>
              <p className="mt-1 text-lg font-bold text-white">{val}</p>
            </div>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
        {/* Dataset & CV Benchmark */}
        <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-6">
          <div className="mb-3 flex items-center gap-2">
            <Database className="h-5 w-5 text-cyan-400" />
            <h3 className="font-semibold text-white">5-Fold CV Benchmark & Dataset</h3>
          </div>
          <p className="mb-3 text-xs text-slate-400">
            Total samples: {card.dataset.total_samples} ({card.dataset.fraud_samples} fraudulent /{" "}
            {card.dataset.legitimate_samples} legitimate) · Split: {m.train_samples} train / {m.test_samples} test
          </p>
          <div className="space-y-2">
            {Object.entries(card.cv_benchmark).map(([name, res]) => (
              <div
                key={name}
                className="flex items-center justify-between rounded-lg border border-slate-800 bg-slate-950/50 px-3 py-2 text-sm"
              >
                <span className="font-medium text-slate-200">{name}</span>
                <span className="font-mono text-xs text-cyan-300">
                  F1 {res.cv_f1_mean.toFixed(4)} (±{res.cv_f1_std.toFixed(4)})
                </span>
              </div>
            ))}
          </div>

          <h4 className="mt-5 mb-2 text-xs font-semibold uppercase text-slate-400">Confusion Matrix (Test Set)</h4>
          <div className="grid grid-cols-2 gap-2 text-center text-xs">
            <div className="rounded-lg bg-emerald-500/10 p-2 text-emerald-300">
              True Legit: <strong>{cm[0]?.[0] ?? 0}</strong>
            </div>
            <div className="rounded-lg bg-rose-500/10 p-2 text-rose-300">
              False Positive: <strong>{cm[0]?.[1] ?? 0}</strong>
            </div>
            <div className="rounded-lg bg-rose-500/10 p-2 text-rose-300">
              False Negative: <strong>{cm[1]?.[0] ?? 0}</strong>
            </div>
            <div className="rounded-lg bg-emerald-500/10 p-2 text-emerald-300">
              True Fraud: <strong>{cm[1]?.[1] ?? 0}</strong>
            </div>
          </div>
        </div>

        {/* Top Learned Signals */}
        <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-6">
          <div className="mb-3 flex items-center gap-2">
            <BarChart3 className="h-5 w-5 text-rose-400" />
            <h3 className="font-semibold text-white">Top Learned Fraud vs. Legitimate Signals</h3>
          </div>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div>
              <p className="mb-2 text-xs font-semibold uppercase text-rose-300">Fraud Indicators (+)</p>
              <div className="space-y-1.5">
                {card.top_fraud_signals.slice(0, 8).map((s) => (
                  <div key={s.feature} className="flex justify-between rounded bg-rose-500/10 px-2.5 py-1 text-xs text-rose-200">
                    <span className="truncate pr-2">{s.feature}</span>
                    <span className="font-mono">+{s.weight.toFixed(2)}</span>
                  </div>
                ))}
              </div>
            </div>
            <div>
              <p className="mb-2 text-xs font-semibold uppercase text-emerald-300">Legitimate Signals (-)</p>
              <div className="space-y-1.5">
                {card.top_legitimate_signals.slice(0, 8).map((s) => (
                  <div key={s.feature} className="flex justify-between rounded bg-emerald-500/10 px-2.5 py-1 text-xs text-emerald-200">
                    <span className="truncate pr-2">{s.feature}</span>
                    <span className="font-mono">{s.weight.toFixed(2)}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
