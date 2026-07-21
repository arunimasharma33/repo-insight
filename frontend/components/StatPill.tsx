export default function StatPill({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="flex items-center gap-1.5 rounded-full border border-slate-line bg-graphite-raised px-3 py-1 font-mono text-xs">
      <span className="text-paper-dim">{label}</span>
      <span className="text-paper font-medium">{value}</span>
    </div>
  );
}
