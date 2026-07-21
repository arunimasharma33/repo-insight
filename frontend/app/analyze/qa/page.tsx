"use client";

import { Suspense, useState, FormEvent, useRef, useEffect } from "react";
import { useSearchParams, useRouter } from "next/navigation";
import { askQuestion, ApiRequestError } from "@/lib/api";
import { Audience } from "@/lib/types";
import AudienceToggle from "@/components/AudienceToggle";
import ErrorBanner from "@/components/ErrorBanner";
import Markdown from "@/components/Markdown";

interface Turn {
  question: string;
  answer?: string;
  sources?: string[];
  error?: { message: string; code?: string };
  loading?: boolean;
}

const SUGGESTIONS = [
  "How is the project structured?",
  "Where does execution start?",
  "How would I add a new feature here?",
  "What are the main dependencies and why are they used?",
];

function QAContent() {
  const params = useSearchParams();
  const router = useRouter();
  const sessionId = params.get("session") || "";
  const repo = params.get("repo") || "this repository";
  const backUrl = params.get("url") || "";

  const [audience, setAudience] = useState<Audience>((params.get("audience") as Audience) || "beginner");
  const [question, setQuestion] = useState("");
  const [turns, setTurns] = useState<Turn[]>([]);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [turns]);

  async function ask(q: string) {
    if (!q.trim() || !sessionId) return;
    const index = turns.length;
    setTurns((prev) => [...prev, { question: q, loading: true }]);
    setQuestion("");
    try {
      const res = await askQuestion(sessionId, q, audience);
      setTurns((prev) => {
        const next = [...prev];
        next[index] = { question: q, answer: res.answer, sources: res.sources };
        return next;
      });
    } catch (e) {
      const err = e as ApiRequestError;
      setTurns((prev) => {
        const next = [...prev];
        next[index] = { question: q, error: { message: err.message, code: err.code } };
        return next;
      });
    }
  }

  function handleSubmit(e: FormEvent) {
    e.preventDefault();
    ask(question);
  }

  if (!sessionId) {
    return (
      <div className="max-w-lg mx-auto px-6 py-24 text-center">
        <p className="text-paper-dim mb-4">
          This Q&A session has expired or wasn't started from an analysis. Analyze a repository first.
        </p>
        <button onClick={() => router.push("/")} className="text-teal text-sm hover:underline">
          ← back to home
        </button>
      </div>
    );
  }

  return (
    <main className="max-w-3xl mx-auto px-6 py-10 flex flex-col min-h-[calc(100vh-4rem)]">
      <button
        onClick={() => (backUrl ? router.push(`/analyze?url=${encodeURIComponent(backUrl)}`) : router.back())}
        className="font-mono text-xs text-paper-dim hover:text-teal transition-colors mb-6 focus-ring rounded self-start"
      >
        ← back to analysis
      </button>

      <div className="flex flex-wrap items-center justify-between gap-4 mb-8">
        <div>
          <p className="font-mono text-xs text-paper-dim mb-1">ask anything about</p>
          <h1 className="font-display text-2xl font-semibold text-paper">{repo}</h1>
        </div>
        <AudienceToggle value={audience} onChange={setAudience} />
      </div>

      <div className="flex-1">
        {turns.length === 0 && (
          <div className="mb-6">
            <p className="text-paper-dim text-sm mb-3">Try one of these:</p>
            <div className="flex flex-wrap gap-2">
              {SUGGESTIONS.map((s) => (
                <button
                  key={s}
                  onClick={() => ask(s)}
                  className="font-mono text-xs rounded-full border border-slate-line bg-graphite-raised px-3 py-1.5 text-paper-dim hover:text-teal hover:border-teal/40 transition-colors focus-ring"
                >
                  {s}
                </button>
              ))}
            </div>
          </div>
        )}

        <div className="space-y-6 mb-6">
          {turns.map((t, i) => (
            <div key={i} className="space-y-2">
              <div className="flex justify-end">
                <p className="max-w-[85%] rounded-2xl rounded-tr-sm bg-amber/10 border border-amber/20 px-4 py-2.5 text-paper text-sm">
                  {t.question}
                </p>
              </div>
              {t.loading && <p className="font-mono text-xs text-paper-dim animate-blink">thinking…</p>}
              {t.error && <ErrorBanner message={t.error.message} code={t.error.code} />}
              {t.answer && (
                <div className="rounded-2xl rounded-tl-sm border border-slate-line bg-graphite-raised px-5 py-4 max-w-[92%]">
                  <Markdown>{t.answer}</Markdown>
                  {t.sources && t.sources.length > 0 && (
                    <div className="mt-3 flex flex-wrap gap-1.5 pt-3 border-t border-slate-line">
                      {t.sources.map((s) => (
                        <code key={s} className="font-mono text-[10px] text-teal bg-slate px-1.5 py-0.5 rounded">
                          {s}
                        </code>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </div>
          ))}
          <div ref={bottomRef} />
        </div>
      </div>

      <form onSubmit={handleSubmit} className="sticky bottom-6 flex items-center gap-2 mt-4">
        <div className="flex-1 flex items-center rounded-full border border-slate-line bg-graphite-raised focus-within:border-amber transition-colors shadow-lg shadow-black/20">
          <input
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask a question about this repository…"
            className="flex-1 bg-transparent text-sm py-3.5 px-5 outline-none text-paper placeholder:text-paper-dim/60"
          />
        </div>
        <button
          type="submit"
          className="shrink-0 rounded-full bg-amber w-11 h-11 flex items-center justify-center text-graphite hover:bg-amber-dim transition-colors focus-ring"
          aria-label="Ask"
        >
          →
        </button>
      </form>
    </main>
  );
}

export default function QAPage() {
  return (
    <Suspense fallback={<div className="max-w-3xl mx-auto px-6 py-24 font-mono text-xs text-paper-dim">loading…</div>}>
      <QAContent />
    </Suspense>
  );
}
