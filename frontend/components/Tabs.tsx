"use client";

export interface TabDef {
  id: string;
  label: string;
}

export default function Tabs({
  tabs,
  active,
  onChange,
}: {
  tabs: TabDef[];
  active: string;
  onChange: (id: string) => void;
}) {
  return (
    <div className="flex gap-1 overflow-x-auto border-b border-slate-line pb-px">
      {tabs.map((tab) => (
        <button
          key={tab.id}
          onClick={() => onChange(tab.id)}
          className={`shrink-0 px-4 py-2.5 font-mono text-xs uppercase tracking-wide rounded-t-md transition-colors focus-ring border-b-2 -mb-px ${
            active === tab.id
              ? "text-amber border-amber"
              : "text-paper-dim border-transparent hover:text-paper"
          }`}
        >
          {tab.label}
        </button>
      ))}
    </div>
  );
}
