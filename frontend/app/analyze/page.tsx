"use client";

import { Suspense, useEffect, useRef, useState } from "react";
import { useSearchParams, useRouter } from "next/navigation";
import { analyzeRepo, fetchHistoryDetail, ApiRequestError } from "@/lib/api";
import { AnalyzeResponse, Audience } from "@/lib/types";
import AudienceToggle from "@/components/AudienceToggle";
import AnalyzingState from "@/components/AnalyzingState";
import ErrorBanner from "@/components/ErrorBanner";
import Tabs from "@/components/Tabs";
import StatPill from "@/components/StatPill";
import SummaryTab from "@/components/tabs/SummaryTab";
import RuntimeTab from "@/components/tabs/RuntimeTab";
import ArchitectureTab from "@/components/tabs/ArchitectureTab";
import WalkthroughTab from "@/components/tabs/WalkthroughTab";
import DocsTab from "@/components/tabs/DocsTab";

const TABS = [
  { id: "summary", label: "summary" },
  { id: "runtime", label: "runtime" },
  { id: "architecture", label: "architecture" },
  { id: "walkthrough", label: "walkthrough" },
  { id: "docs", label: "docs" },
];

function AnalyzeContent() {
  const params = useSearchParams();
  const router = useRouter();
  const url = params.get("url") || "";
  const historyId = params.get("historyId");
  const initialAudience = (params.get("audience") as Audience) || "beginner";

  const [audience, setAudience] = useState<Audience>(initialAudience);
  const [data, setData] = useState<AnalyzeResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<{ message: string; code?: string } | null>(null);
  const [activeTab, setActiveTab] = useState("summary");
  const skipNextAutoFetch = useRef(!!historyId);

  // Load a cached result from history, once, if we arrived via a history link.
  useEffect(() => {
    if (!historyId) return;
    let cancelled = false;
    setLoading(true);
    setError(null);
    fetchHistoryDetail(Number(historyId))
      .then((res) => {
        if (cancelled) return;
        const r = res as AnalyzeResponse;
        setData(r);
        setAudience(r.summary.audience);
      })
      .catch((e: ApiRequestError) => {
        if (!cancelled) setError({ message: e.message, code: e.code });
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [historyId]);

  // Live analysis — runs for fresh requests, and again if the audience is
  // changed after viewing a cached history entry.
  useEffect(() => {
    if (!url) return;
    if (skipNextAutoFetch.current) {
      skipNextAutoFetch.current = false;
      return;
    }
    let cancelled = false;
    setLoading(true);
    setError(null);
    setData(null);

    analyzeRepo(url, audience)
      .then((res) => {
        if (!cancelled) setData(res);
      })
      .catch((e: ApiRequestError) => {
        if (!cancelled) setError({ message: e.message, code: e.code });
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });

    return () => {
      cancelled = true;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [url, audience]);

  if (!url) {
    return (
      <div className="max-w-2xl mx-auto px-6 py-24 text-center">
        <p className="text-paper-dim mb-4">No repository URL was provided.</p>
        <button
          onClick={() => router.push("/")}
          className="font-mono text-xs text-teal hover:underline focus-ring rounded"
        >
          ← back to home
        </button>
      </div>
    );
  }

  return (
    <main className="max-w-5xl mx-auto px-6 py-10">
      <button
        onClick={() => router.push("/")}
        className="font-mono text-xs text-paper-dim hover:text-teal transition-colors mb-6 focus-ring rounded"
      >
        ← analyze another repo
      </button>

      <div className="flex flex-wrap items-start justify-between gap-4 mb-6">
        <div>
          <p className="font-mono text-xs text-paper-dim mb-1">{url}</p>
          <h1 className="font-display text-2xl sm:text-3xl font-semibold text-paper">
            {data ? data.meta.full_name : "analyzing…"}
          </h1>
          {data?.meta.description && <p className="text-paper-dim mt-2 max-w-xl">{data.meta.description}</p>}
        </div>
        <div className="flex items-center gap-3">
          <AudienceToggle value={audience} onChange={setAudience} />
          {data && (
            <button
              onClick={() =>
                router.push(
                  `/analyze/qa?session=${data.session_id}&audience=${audience}&repo=${encodeURIComponent(
                    data.meta.full_name
                  )}&url=${encodeURIComponent(url)}`
                )
              }
              className="rounded-lg bg-teal/10 border border-teal/30 px-4 py-2 text-sm font-medium text-teal hover:bg-teal/20 transition-colors focus-ring whitespace-nowrap"
            >
              Ask questions →
            </button>
          )}
        </div>
      </div>

      {data && (
        <div className="flex flex-wrap gap-2 mb-8">
          {data.meta.stars !== null && <StatPill label="stars" value={data.meta.stars ?? 0} />}
          {data.meta.forks !== null && <StatPill label="forks" value={data.meta.forks ?? 0} />}
          {data.meta.primary_language && <StatPill label="lang" value={data.meta.primary_language} />}
          <StatPill label="indexed" value={`${data.indexed_files} files`} />
        </div>
      )}

      {data?.warnings.map((w, i) => (
        <p key={i} className="font-mono text-xs text-amber mb-4">
          ⚠ {w}
        </p>
      ))}

      {loading && <AnalyzingState />}
      {error && !loading && <ErrorBanner message={error.message} code={error.code} />}

      {data && !loading && (
        <div>
          <Tabs tabs={TABS} active={activeTab} onChange={setActiveTab} />
          <div className="pt-8">
            {activeTab === "summary" && <SummaryTab summary={data.summary} />}
            {activeTab === "runtime" && <RuntimeTab runtime={data.runtime} />}
            {activeTab === "architecture" && <ArchitectureTab architecture={data.architecture} />}
            {activeTab === "walkthrough" && <WalkthroughTab items={data.walkthrough} />}
            {activeTab === "docs" && <DocsTab sessionId={data.session_id} />}
          </div>
        </div>
      )}
    </main>
  );
}

export default function AnalyzePage() {
  return (
    <Suspense fallback={<div className="max-w-5xl mx-auto px-6 py-24 font-mono text-xs text-paper-dim">loading…</div>}>
      <AnalyzeContent />
    </Suspense>
  );
}
