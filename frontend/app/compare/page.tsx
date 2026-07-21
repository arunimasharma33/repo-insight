"use client";

import { Suspense, useEffect, useState, FormEvent } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { compareRepos, fetchHistoryDetail, ApiRequestError } from "@/lib/api";
import { Audience, CompareResponse } from "@/lib/types";
import AudienceToggle from "@/components/AudienceToggle";
import AnalyzingState from "@/components/AnalyzingState";
import ErrorBanner from "@/components/ErrorBanner";
import Markdown from "@/components/Markdown";

function CompareContent() {
  const router = useRouter();
  const params = useSearchParams();
  const historyId = params.get("historyId");

  const [urlA, setUrlA] = useState("");
  const [urlB, setUrlB] = useState("");
  const [audience, setAudience] = useState<Audience>("beginner");
  const [loading, setLoading] = useState(!!historyId);
  const [error, setError] = useState<{ message: string; code?: string } | null>(null);
  const [result, setResult] = useState<CompareResponse | null>(null);

  useEffect(() => {
    if (!historyId) return;
    fetchHistoryDetail(Number(historyId))
      .then((res) => setResult(res as CompareResponse))
      .catch((e: ApiRequestError) => setError({ message: e.message, code: e.code }))
      .finally(() => setLoading(false));
  }, [historyId]);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (!urlA.trim() || !urlB.trim()) return;
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const res = await compareRepos(urlA.trim(), urlB.trim(), audience);
      setResult(res);
    } catch (err) {
      const e2 = err as ApiRequestError;
      setError({ message: e2.message, code: e2.code });
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="max-w-5xl mx-auto px-6 py-10">
      <button
        onClick={() => router.push("/")}
        className="font-mono text-xs text-paper-dim hover:text-teal transition-colors mb-6 focus-ring rounded"
      >
        ← back to home
      </button>

      <h1 className="font-display text-3xl font-semibold text-paper mb-2">Compare two repositories</h1>
      <p className="text-paper-dim mb-8 max-w-xl">
        See two public GitHub projects side by side — purpose, stack, and when you'd reach for each.
      </p>

      <form onSubmit={handleSubmit} className="grid sm:grid-cols-2 gap-4 mb-6">
        {[
          { value: urlA, set: setUrlA, label: "repository a" },
          { value: urlB, set: setUrlB, label: "repository b" },
        ].map((f, i) => (
          <div key={i}>
            <label className="block font-mono text-xs text-paper-dim mb-2">{f.label}</label>
            <div className="flex items-center rounded-lg border border-slate-line bg-graphite-raised focus-within:border-amber transition-colors">
              <span className="font-mono text-amber pl-4 pr-1">$</span>
              <input
                value={f.value}
                onChange={(e) => f.set(e.target.value)}
                placeholder="github.com/owner/repository"
                className="flex-1 bg-transparent font-mono text-sm py-3 pr-3 outline-none text-paper placeholder:text-paper-dim/60"
                spellCheck={false}
              />
            </div>
          </div>
        ))}

        <div className="sm:col-span-2 flex flex-wrap items-center justify-between gap-4 mt-1">
          <AudienceToggle value={audience} onChange={setAudience} />
          <button
            type="submit"
            disabled={loading}
            className="rounded-full bg-amber px-6 py-2.5 text-sm font-medium text-graphite hover:bg-amber-dim transition-colors focus-ring disabled:opacity-50"
          >
            {loading ? "comparing…" : "Compare repositories"}
          </button>
        </div>
      </form>

      {loading && <AnalyzingState label="reading both repositories…" />}
      {error && !loading && <ErrorBanner message={error.message} code={error.code} />}

      {result && !loading && (
        <div className="space-y-10 animate-rise">
          <div className="grid sm:grid-cols-2 gap-4">
            {[result.summary_a, result.summary_b].map((s, i) => (
              <div key={i} className="rounded-lg border border-slate-line bg-graphite-raised p-5">
                <p className="font-mono text-xs text-amber mb-2">repo {i === 0 ? "a" : "b"}</p>
                <p className="text-paper leading-relaxed mb-3">{s.tldr}</p>
                <div className="flex flex-wrap gap-1.5">
                  {s.technologies.map((t) => (
                    <span key={t} className="font-mono text-[10px] rounded-full border border-slate-line px-2 py-0.5 text-teal">
                      {t}
                    </span>
                  ))}
                </div>
              </div>
            ))}
          </div>

          {result.verdict_table.length > 0 && (
            <div>
              <h3 className="font-mono text-xs uppercase tracking-wide text-paper-dim mb-3">At a glance</h3>
              <div className="rounded-lg border border-slate-line bg-graphite-raised overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b border-slate-line">
                      <th className="text-left font-mono text-xs text-paper-dim px-3 py-2">dimension</th>
                      <th className="text-left font-mono text-xs text-paper-dim px-3 py-2">repo a</th>
                      <th className="text-left font-mono text-xs text-paper-dim px-3 py-2">repo b</th>
                    </tr>
                  </thead>
                  <tbody>
                    {result.verdict_table.map((row, i) => (
                      <tr key={i} className="border-b border-slate-line/50 last:border-0">
                        <td className="px-3 py-2 font-mono text-paper text-xs">{row.dimension}</td>
                        <td className="px-3 py-2 text-paper-dim text-xs">{row.repo_a}</td>
                        <td className="px-3 py-2 text-paper-dim text-xs">{row.repo_b}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          <div>
            <h3 className="font-mono text-xs uppercase tracking-wide text-paper-dim mb-3">Full comparison</h3>
            <div className="rounded-lg border border-slate-line bg-graphite-raised p-5">
              <Markdown>{result.comparison_markdown}</Markdown>
            </div>
          </div>
        </div>
      )}
    </main>
  );
}

export default function ComparePage() {
  return (
    <Suspense fallback={<div className="max-w-5xl mx-auto px-6 py-24 font-mono text-xs text-paper-dim">loading…</div>}>
      <CompareContent />
    </Suspense>
  );
}
