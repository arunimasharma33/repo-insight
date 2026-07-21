const STAGES = [
  "reading the repository",
  "mapping the file structure",
  "understanding the code",
  "writing the summary",
  "tracing the architecture",
  "working out the runtime flow",
  "drafting code walkthroughs",
];

export default function AnalyzingState({ label }: { label?: string }) {
  return (
    <div className="rounded-lg border border-slate-line bg-graphite-raised p-6">
      <div className="commit-rail pl-1">
        {STAGES.map((stage, i) => (
          <div key={stage} className="flex items-center gap-3 py-2" style={{ animationDelay: `${i * 120}ms` }}>
            <div className="commit-dot animate-blink" style={{ animationDelay: `${i * 200}ms` }} />
            <span className="font-mono text-xs text-paper-dim">{stage}</span>
          </div>
        ))}
      </div>
      <p className="mt-4 font-mono text-xs text-teal">{label || "this can take up to a minute for larger repos…"}</p>
    </div>
  );
}
