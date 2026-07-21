import { CodeWalkthroughItem } from "@/lib/types";

export default function WalkthroughTab({ items }: { items: CodeWalkthroughItem[] }) {
  if (items.length === 0) {
    return <p className="text-paper-dim text-sm">No walkthrough items were generated for this repository.</p>;
  }
  return (
    <div className="space-y-4 animate-rise">
      {items.map((item) => (
        <div key={item.path} className="rounded-lg border border-slate-line bg-graphite-raised p-5">
          <div className="flex flex-wrap items-center gap-2 mb-3">
            <code className="font-mono text-xs text-teal">{item.path}</code>
            <span className="font-mono text-[10px] uppercase tracking-wide text-paper-dim border border-slate-line rounded-full px-2 py-0.5">
              {item.kind}
            </span>
            <span className="font-mono text-xs text-amber">{item.symbol}</span>
          </div>
          <p className="text-paper-dim leading-relaxed">{item.explanation}</p>
          {item.beginner_notes && (
            <p className="mt-3 text-xs text-paper-dim leading-relaxed border-l-2 border-teal/50 pl-3">
              {item.beginner_notes}
            </p>
          )}
        </div>
      ))}
    </div>
  );
}
