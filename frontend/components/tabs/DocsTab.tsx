"use client";

import { useState } from "react";
import { enhanceDocs, ApiRequestError } from "@/lib/api";
import { DocEnhanceResponse } from "@/lib/types";
import Markdown from "@/components/Markdown";
import ErrorBanner from "@/components/ErrorBanner";

export default function DocsTab({ sessionId }: { sessionId: string }) {
  const [result, setResult] = useState<DocEnhanceResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<{ message: string; code?: string } | null>(null);

  async function run() {
    setLoading(true);
    setError(null);
    try {
      const res = await enhanceDocs(sessionId);
      setResult(res);
    } catch (e) {
      const err = e as ApiRequestError;
      setError({ message: err.message, code: err.code });
    } finally {
      setLoading(false);
    }
  }

  async function copy() {
    if (result) await navigator.clipboard.writeText(result.improved_readme_markdown);
  }

  if (!result && !loading && !error) {
    return (
      <div className="animate-rise text-center py-12">
        <p className="text-paper-dim mb-4 max-w-md mx-auto">
          Generate an improved README based on what the repository actually contains.
        </p>
        <button
          onClick={run}
          className="rounded-lg bg-amber px-5 py-2.5 font-mono text-xs font-medium text-graphite hover:bg-amber-dim transition-colors focus-ring"
        >
          generate improved readme
        </button>
      </div>
    );
  }

  return (
    <div className="animate-rise">
      {loading && <p className="font-mono text-xs text-paper-dim animate-blink">drafting improvements…</p>}
      {error && <ErrorBanner message={error.message} code={error.code} />}
      {result && (
        <div className="space-y-6">
          <p className="font-mono text-xs text-paper-dim">
            {result.original_readme_found ? "existing README found and improved" : "no README found — drafted from scratch"}
          </p>

          {result.suggestions.length > 0 && (
            <div>
              <h3 className="font-mono text-xs uppercase tracking-wide text-paper-dim mb-3">What changed</h3>
              <ul className="space-y-1.5">
                {result.suggestions.map((s, i) => (
                  <li key={i} className="flex gap-2 text-paper-dim text-sm">
                    <span className="text-teal">·</span>
                    {s}
                  </li>
                ))}
              </ul>
            </div>
          )}

          <div>
            <div className="flex items-center justify-between mb-3">
              <h3 className="font-mono text-xs uppercase tracking-wide text-paper-dim">Improved README</h3>
              <button
                onClick={copy}
                className="font-mono text-[10px] uppercase tracking-wide text-teal border border-teal/30 rounded-full px-3 py-1 hover:bg-teal/10 transition-colors focus-ring"
              >
                copy markdown
              </button>
            </div>
            <div className="rounded-lg border border-slate-line bg-graphite-raised p-5">
              <Markdown>{result.improved_readme_markdown}</Markdown>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
