"use client";

import { useState, FormEvent } from "react";
import { useRouter } from "next/navigation";
import GitGraphBackdrop from "@/components/GitGraphBackdrop";
import AudienceToggle from "@/components/AudienceToggle";
import { Audience } from "@/lib/types";

export default function HomePage() {
  const router = useRouter();
  const [url, setUrl] = useState("");
  const [audience, setAudience] = useState<Audience>("beginner");

  function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (!url.trim()) return;
    router.push(`/analyze?url=${encodeURIComponent(url.trim())}&audience=${audience}`);
  }

  return (
    <main className="relative overflow-hidden">
      <div className="absolute inset-x-0 top-0 h-[520px]">
        <GitGraphBackdrop />
      </div>

      <div className="relative max-w-4xl mx-auto px-6 pt-24 pb-16">
        <div className="inline-flex items-center gap-2 rounded-full border border-slate-line bg-graphite-raised px-3 py-1 font-mono text-xs text-teal mb-6">
          <span className="w-1.5 h-1.5 rounded-full bg-teal inline-block" />
          new · instant repository insights
        </div>

        <h1 className="font-display text-4xl sm:text-5xl font-semibold leading-[1.1] text-paper max-w-2xl">
          Understand any GitHub repo before you clone it.
        </h1>
        <p className="mt-4 text-paper-dim max-w-xl leading-relaxed text-lg">
          Paste a public repository link and get a clear summary, a map of how
          it's put together, a walkthrough of what happens when it runs, and
          a place to ask follow-up questions — in plain language, at your level.
        </p>

        <form onSubmit={handleSubmit} className="mt-10 max-w-xl">
          <label htmlFor="repo-url" className="block text-sm text-paper-dim mb-2">
            Repository URL
          </label>
          <div className="flex items-center gap-0 rounded-xl border border-slate-line bg-graphite-raised focus-within:border-amber transition-colors overflow-hidden shadow-lg shadow-black/10">
            <input
              id="repo-url"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              placeholder="https://github.com/owner/repository"
              className="flex-1 bg-transparent text-sm py-4 px-5 outline-none text-paper placeholder:text-paper-dim/60"
              autoComplete="off"
              spellCheck={false}
            />
            <button
              type="submit"
              className="m-1.5 shrink-0 rounded-lg bg-amber px-5 py-2.5 text-sm font-medium text-graphite hover:bg-amber-dim transition-colors focus-ring"
            >
              Analyze →
            </button>
          </div>

          <div className="mt-5 flex items-center justify-between">
            <span className="text-sm text-paper-dim">Explain results for</span>
            <AudienceToggle value={audience} onChange={setAudience} />
          </div>
        </form>

        {/* Compare CTA — a real card, not a text link */}
        <a
          href="/compare"
          className="group mt-6 max-w-xl flex items-center justify-between gap-4 rounded-xl border border-slate-line bg-graphite-raised px-6 py-5 hover:border-teal/50 hover:bg-graphite-raised/70 transition-colors"
        >
          <div>
            <p className="font-display text-base text-paper mb-1">Comparing two projects?</p>
            <p className="text-sm text-paper-dim">Put any two repositories side by side and see how they stack up.</p>
          </div>
          <span className="shrink-0 rounded-full border border-teal/40 text-teal w-10 h-10 flex items-center justify-center group-hover:bg-teal/10 transition-colors">
            →
          </span>
        </a>

        <section className="mt-24 grid sm:grid-cols-3 gap-6">
          {[
            {
              title: "See the big picture",
              body: "A plain-language summary of what the project does, the technologies it uses, and how it's organized.",
            },
            {
              title: "Follow what happens at runtime",
              body: "A step-by-step walkthrough of what actually happens when the project starts up and runs.",
            },
            {
              title: "Ask anything",
              body: "Open a conversation grounded in the real source code — get answers with the files they came from.",
            },
          ].map((f) => (
            <div key={f.title} className="rounded-xl border border-slate-line bg-graphite-raised p-5">
              <h3 className="font-display text-base text-paper mb-2">{f.title}</h3>
              <p className="text-sm text-paper-dim leading-relaxed">{f.body}</p>
            </div>
          ))}
        </section>
      </div>
    </main>
  );
}
