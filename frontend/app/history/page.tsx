"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useAuth } from "@/lib/AuthContext";
import { fetchHistory, deleteHistoryItem } from "@/lib/api";
import { HistoryItem } from "@/lib/types";

function timeAgo(iso: string): string {
  const diffMs = Date.now() - new Date(iso).getTime();
  const mins = Math.floor(diffMs / 60000);
  if (mins < 1) return "just now";
  if (mins < 60) return `${mins}m ago`;
  const hours = Math.floor(mins / 60);
  if (hours < 24) return `${hours}h ago`;
  const days = Math.floor(hours / 24);
  if (days < 30) return `${days}d ago`;
  return new Date(iso).toLocaleDateString();
}

export default function HistoryPage() {
  const { user, loading: authLoading } = useAuth();
  const [items, setItems] = useState<HistoryItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!user) return;
    fetchHistory()
      .then(setItems)
      .finally(() => setLoading(false));
  }, [user]);

  async function remove(id: number) {
    setItems((prev) => prev.filter((i) => i.id !== id));
    try {
      await deleteHistoryItem(id);
    } catch {
      // ignore — list already reflects the intended state
    }
  }

  if (authLoading) return null;

  if (!user) {
    return (
      <main className="max-w-lg mx-auto px-6 py-24 text-center">
        <h1 className="font-display text-2xl font-semibold text-paper mb-3">Sign in to see your history</h1>
        <p className="text-paper-dim mb-8">
          Every repository you analyze or compare while signed in is saved here so you can come back to it later.
        </p>
        <div className="flex flex-col gap-3 max-w-xs mx-auto">
          <Link
            href="/login"
            className="rounded-lg bg-amber px-4 py-2.5 font-medium text-sm text-graphite hover:bg-amber-dim transition-colors"
          >
            Sign in
          </Link>
          <Link
            href="/register"
            className="rounded-lg border border-slate-line bg-graphite-raised px-4 py-2.5 text-sm text-paper hover:border-teal/50 transition-colors"
          >
            Create an account
          </Link>
        </div>
      </main>
    );
  }

  return (
    <main className="max-w-4xl mx-auto px-6 py-12">
      <h1 className="font-display text-2xl sm:text-3xl font-semibold text-paper mb-2">Your history</h1>
      <p className="text-paper-dim mb-8">Repositories you've analyzed and compared.</p>

      {loading && <p className="font-mono text-xs text-paper-dim">loading…</p>}

      {!loading && items.length === 0 && (
        <div className="rounded-lg border border-slate-line bg-graphite-raised px-6 py-12 text-center">
          <p className="text-paper-dim mb-4">Nothing here yet.</p>
          <Link href="/" className="text-teal text-sm hover:underline">
            Analyze your first repository →
          </Link>
        </div>
      )}

      <div className="space-y-3">
        {items.map((item) => (
          <div
            key={item.id}
            className="group flex items-start gap-4 rounded-lg border border-slate-line bg-graphite-raised px-5 py-4 hover:border-teal/40 transition-colors"
          >
            <span
              className={`shrink-0 mt-1 font-mono text-[10px] uppercase tracking-wide rounded-full px-2 py-0.5 ${
                item.kind === "comparison" ? "bg-amber/10 text-amber" : "bg-teal/10 text-teal"
              }`}
            >
              {item.kind === "comparison" ? "compare" : "analysis"}
            </span>

            <Link
              href={
                item.kind === "comparison"
                  ? `/compare?historyId=${item.id}`
                  : `/analyze?historyId=${item.id}&url=${encodeURIComponent(item.repo_url)}`
              }
              className="flex-1 min-w-0"
            >
              <p className="font-medium text-paper truncate">{item.full_name}</p>
              {item.tldr && <p className="text-sm text-paper-dim mt-1 line-clamp-2">{item.tldr}</p>}
              <p className="font-mono text-[11px] text-paper-dim/70 mt-2">{timeAgo(item.created_at)}</p>
            </Link>

            <button
              onClick={() => remove(item.id)}
              className="shrink-0 opacity-0 group-hover:opacity-100 text-paper-dim hover:text-coral transition-all text-xs font-mono"
              aria-label="Delete"
            >
              remove
            </button>
          </div>
        ))}
      </div>
    </main>
  );
}
