import { SummaryReport } from "@/lib/types";

export default function SummaryTab({ summary }: { summary: SummaryReport }) {
  return (
    <div className="space-y-8 animate-rise">
      <div className="rounded-lg border border-amber/30 bg-amber/[0.06] px-5 py-4">
        <p className="font-mono text-xs text-amber mb-2">tl;dr</p>
        <p className="text-paper leading-relaxed">{summary.tldr}</p>
      </div>

      <div>
        <h3 className="font-mono text-xs uppercase tracking-wide text-paper-dim mb-2">Purpose</h3>
        <p className="text-paper-dim leading-relaxed">{summary.purpose}</p>
      </div>

      <div>
        <h3 className="font-mono text-xs uppercase tracking-wide text-paper-dim mb-3">Technologies</h3>
        <div className="flex flex-wrap gap-2">
          {summary.technologies.map((t) => (
            <span
              key={t}
              className="font-mono text-xs rounded-full border border-slate-line bg-graphite-raised px-3 py-1 text-teal"
            >
              {t}
            </span>
          ))}
        </div>
      </div>

      <div>
        <h3 className="font-mono text-xs uppercase tracking-wide text-paper-dim mb-3">What it does</h3>
        <ul className="space-y-2">
          {summary.functionality.map((f, i) => (
            <li key={i} className="flex gap-3 text-paper-dim leading-relaxed">
              <span className="text-amber font-mono text-xs mt-1">→</span>
              <span>{f}</span>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}
