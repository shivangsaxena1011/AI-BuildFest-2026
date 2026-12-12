"use client";

import { useEffect, useState } from "react";
import { FileUp, SearchCheck, Shield, Sparkles } from "lucide-react";
import { ResultPanel } from "@/components/ResultPanel";
import { ModelLabPanel } from "@/components/ModelLabPanel";
import type { AnalyzeResponse, ModelCard } from "@/types/api";

const API_BASE = (process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000").replace(/\/+$/, "");

interface ExampleItem {
  id: string;
  label: string;
  data: {
    title: string;
    company: string;
    recruiter_email: string;
    salary_or_stipend: string;
    employment_type: string;
    application_url: string;
    description: string;
    requirements: string;
  };
}

export default function HomePage() {
  const [tab, setTab] = useState<"analyzer" | "model-lab">("analyzer");
  const [inputMode, setInputMode] = useState<"structured" | "raw">("structured");
  const [rawText, setRawText] = useState("");
  const [title, setTitle] = useState("");
  const [company, setCompany] = useState("");
  const [recruiterEmail, setRecruiterEmail] = useState("");
  const [salaryOrStipend, setSalaryOrStipend] = useState("");
  const [employmentType, setEmploymentType] = useState("Internship");
  const [applicationUrl, setApplicationUrl] = useState("");
  const [description, setDescription] = useState("");
  const [requirements, setRequirements] = useState("");
  const [examples, setExamples] = useState<ExampleItem[]>([]);
  const [modelCard, setModelCard] = useState<ModelCard | null>(null);
  const [modelError, setModelError] = useState<string | null>(null);
  const [result, setResult] = useState<AnalyzeResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  function loadModelMetrics() {
    setModelError(null);
    fetch(`${API_BASE}/api/model-metrics`)
      .then((r) => {
        if (!r.ok) throw new Error(`HTTP ${r.status}`);
        return r.json();
      })
      .then((d) => setModelCard(d))
      .catch(() => setModelError("Backend is waking up or unreachable. Click Retry in a few seconds."));
  }

  useEffect(() => {
    fetch(`${API_BASE}/api/examples`)
      .then((r) => r.json())
      .then((d) => setExamples(d.examples || []))
      .catch(() => {});

    loadModelMetrics();
  }, []);

  function applyExample(ex: ExampleItem) {
    setInputMode("structured");
    setTitle(ex.data.title);
    setCompany(ex.data.company);
    setRecruiterEmail(ex.data.recruiter_email);
    setSalaryOrStipend(ex.data.salary_or_stipend);
    setEmploymentType(ex.data.employment_type);
    setApplicationUrl(ex.data.application_url);
    setDescription(ex.data.description);
    setRequirements(ex.data.requirements);
    setResult(null);
    setError(null);
  }

  async function handleAnalyze(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const payload =
        inputMode === "raw"
          ? { raw_text: rawText }
          : {
              title,
              company,
              recruiter_email: recruiterEmail,
              salary_or_stipend: salaryOrStipend,
              employment_type: employmentType,
              application_url: applicationUrl,
              description,
              requirements,
            };
      const res = await fetch(`${API_BASE}/api/analyze`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Analysis failed");
      setResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to analyze posting");
    } finally {
      setLoading(false);
    }
  }

  async function handleFileUpload(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;
    setLoading(true);
    setError(null);
    try {
      const formData = new FormData();
      formData.append("file", file);
      const res = await fetch(`${API_BASE}/api/analyze-file`, {
        method: "POST",
        body: formData,
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "File analysis failed");
      setResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to analyze file");
    } finally {
      setLoading(false);
      e.target.value = "";
    }
  }

  return (
    <main className="mx-auto max-w-6xl px-4 py-8 sm:px-6 lg:px-8">
      {/* Header */}
      <header className="mb-8 flex flex-wrap items-center justify-between gap-4 border-b border-slate-800 pb-6">
        <div className="flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-indigo-600/20 text-indigo-400 ring-1 ring-indigo-500/40">
            <Shield className="h-6 w-6" aria-hidden="true" />
          </div>
          <div>
            <h1 className="text-2xl font-bold tracking-tight text-white">JobShield AI</h1>
            <p className="text-sm text-slate-400">
              AI BuildFest 2026 (PS 01) · Intelligent Detection of Fraudulent Job & Internship Opportunities
            </p>
          </div>
        </div>

        <nav className="flex gap-2" aria-label="Primary Views">
          <button
            type="button"
            onClick={() => setTab("analyzer")}
            className={`rounded-lg px-4 py-2 text-sm font-medium transition ${
              tab === "analyzer"
                ? "bg-indigo-600 text-white"
                : "border border-slate-800 bg-slate-900 text-slate-300 hover:bg-slate-800"
            }`}
          >
            Opportunity Analyzer
          </button>
          <button
            type="button"
            onClick={() => setTab("model-lab")}
            className={`rounded-lg px-4 py-2 text-sm font-medium transition ${
              tab === "model-lab"
                ? "bg-indigo-600 text-white"
                : "border border-slate-800 bg-slate-900 text-slate-300 hover:bg-slate-800"
            }`}
          >
            Trained Model Lab
          </button>
        </nav>
      </header>

      {tab === "model-lab" ? (
        <ModelLabPanel card={modelCard} error={modelError} onRetry={loadModelMetrics} />
      ) : (
        <div className="space-y-8">
          {/* Form Card */}
          <section className="rounded-2xl border border-slate-800 bg-slate-900/70 p-6 shadow-xl">
            <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
              <div>
                <h2 className="text-lg font-semibold text-white">Evaluate a Job or Internship Posting</h2>
                <p className="text-xs text-slate-400">
                  Paste posting details or upload an offer letter (PDF, PNG, JPEG, TXT) for AI + rule-based verification.
                </p>
              </div>
              <div className="flex flex-wrap gap-2">
                {examples.map((ex) => (
                  <button
                    key={ex.id}
                    type="button"
                    onClick={() => applyExample(ex)}
                    className="inline-flex items-center gap-1 rounded-lg border border-slate-700 bg-slate-800/80 px-3 py-1.5 text-xs font-medium text-slate-200 hover:border-indigo-500/50 hover:bg-slate-800"
                  >
                    <Sparkles className="h-3.5 w-3.5 text-indigo-400" />
                    {ex.label}
                  </button>
                ))}
              </div>
            </div>

            <form onSubmit={handleAnalyze} className="space-y-4">
              <div className="flex gap-2 border-b border-slate-800 pb-3">
                <button
                  type="button"
                  onClick={() => setInputMode("structured")}
                  className={`rounded-md px-3 py-1.5 text-xs font-medium transition ${
                    inputMode === "structured"
                      ? "bg-slate-800 text-white"
                      : "text-slate-400 hover:text-slate-200"
                  }`}
                >
                  Structured Fields
                </button>
                <button
                  type="button"
                  onClick={() => setInputMode("raw")}
                  className={`rounded-md px-3 py-1.5 text-xs font-medium transition ${
                    inputMode === "raw"
                      ? "bg-slate-800 text-white"
                      : "text-slate-400 hover:text-slate-200"
                  }`}
                >
                  Quick Paste (Email / WhatsApp / LinkedIn)
                </button>
              </div>

              {inputMode === "raw" ? (
                <div>
                  <label htmlFor="rawText" className="mb-1 block text-xs font-medium text-slate-300">
                    Paste Complete Job / Internship Message *
                  </label>
                  <textarea
                    id="rawText"
                    rows={7}
                    value={rawText}
                    onChange={(e) => setRawText(e.target.value)}
                    placeholder="Paste the full WhatsApp message, email, or LinkedIn job post here..."
                    className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white placeholder-slate-500 focus:border-indigo-500 focus:outline-none"
                  />
                </div>
              ) : (
                <>
                  <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
                <div>
                  <label htmlFor="title" className="mb-1 block text-xs font-medium text-slate-300">
                    Job / Internship Title
                  </label>
                  <input
                    id="title"
                    value={title}
                    onChange={(e) => setTitle(e.target.value)}
                    placeholder="e.g. Software Engineering Intern"
                    className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white placeholder-slate-500 focus:border-indigo-500 focus:outline-none"
                  />
                </div>
                <div>
                  <label htmlFor="company" className="mb-1 block text-xs font-medium text-slate-300">
                    Company / Organization
                  </label>
                  <input
                    id="company"
                    value={company}
                    onChange={(e) => setCompany(e.target.value)}
                    placeholder="e.g. Razorpay / TCS Hiring Cell"
                    className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white placeholder-slate-500 focus:border-indigo-500 focus:outline-none"
                  />
                </div>
                <div>
                  <label htmlFor="email" className="mb-1 block text-xs font-medium text-slate-300">
                    Recruiter Email
                  </label>
                  <input
                    id="email"
                    value={recruiterEmail}
                    onChange={(e) => setRecruiterEmail(e.target.value)}
                    placeholder="e.g. hr@company.com"
                    className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white placeholder-slate-500 focus:border-indigo-500 focus:outline-none"
                  />
                </div>
                <div>
                  <label htmlFor="salary" className="mb-1 block text-xs font-medium text-slate-300">
                    Salary / Stipend Claim
                  </label>
                  <input
                    id="salary"
                    value={salaryOrStipend}
                    onChange={(e) => setSalaryOrStipend(e.target.value)}
                    placeholder="e.g. ₹45,000 / month"
                    className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white placeholder-slate-500 focus:border-indigo-500 focus:outline-none"
                  />
                </div>
                <div>
                  <label htmlFor="type" className="mb-1 block text-xs font-medium text-slate-300">
                    Opportunity Type
                  </label>
                  <select
                    id="type"
                    value={employmentType}
                    onChange={(e) => setEmploymentType(e.target.value)}
                    className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white focus:border-indigo-500 focus:outline-none"
                  >
                    <option value="Internship">Internship</option>
                    <option value="Full-Time">Full-Time</option>
                    <option value="Part-Time">Part-Time</option>
                    <option value="Contract">Contract</option>
                  </select>
                </div>
                <div>
                  <label htmlFor="url" className="mb-1 block text-xs font-medium text-slate-300">
                    Application / Portal URL
                  </label>
                  <input
                    id="url"
                    value={applicationUrl}
                    onChange={(e) => setApplicationUrl(e.target.value)}
                    placeholder="https://company.com/careers"
                    className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white placeholder-slate-500 focus:border-indigo-500 focus:outline-none"
                  />
                </div>
              </div>

              <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
                <div>
                  <label htmlFor="description" className="mb-1 block text-xs font-medium text-slate-300">
                    Job / Internship Description *
                  </label>
                  <textarea
                    id="description"
                    rows={4}
                    value={description}
                    onChange={(e) => setDescription(e.target.value)}
                    placeholder="Paste the full job description, offer message, or email body here..."
                    className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white placeholder-slate-500 focus:border-indigo-500 focus:outline-none"
                  />
                </div>
                <div>
                  <label htmlFor="requirements" className="mb-1 block text-xs font-medium text-slate-300">
                    Application Requirements & Process
                  </label>
                  <textarea
                    id="requirements"
                    rows={4}
                    value={requirements}
                    onChange={(e) => setRequirements(e.target.value)}
                    placeholder="Eligibility, interview rounds, fees, or documents requested..."
                    className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white placeholder-slate-500 focus:border-indigo-500 focus:outline-none"
                  />
                </div>
              </div>
                </>
              )}

              {error && (
                <div role="alert" className="rounded-lg border border-rose-500/40 bg-rose-500/10 px-4 py-2.5 text-sm text-rose-300">
                  {error}
                </div>
              )}

              <div className="flex flex-wrap items-center justify-between gap-4 pt-2">
                <label className="inline-flex cursor-pointer items-center gap-2 rounded-lg border border-slate-700 bg-slate-800/70 px-4 py-2.5 text-sm font-medium text-slate-200 hover:bg-slate-800">
                  <FileUp className="h-4 w-4 text-cyan-400" />
                  <span>Upload Offer PDF / Image</span>
                  <input
                    type="file"
                    accept=".pdf,.png,.jpg,.jpeg,.txt"
                    onChange={handleFileUpload}
                    className="sr-only"
                  />
                </label>

                <button
                  type="submit"
                  disabled={loading}
                  className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-6 py-2.5 text-sm font-semibold text-white shadow-lg shadow-indigo-600/20 hover:bg-indigo-500 disabled:opacity-50"
                >
                  <SearchCheck className="h-4 w-4" />
                  {loading ? "Analyzing with AI Model..." : "Analyze Opportunity"}
                </button>
              </div>
            </form>
          </section>

          {result && <ResultPanel result={result} />}
        </div>
      )}
    </main>
  );
}
