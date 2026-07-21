"use client";

import { Audience } from "@/lib/types";

export default function AudienceToggle({
  value,
  onChange,
}: {
  value: Audience;
  onChange: (v: Audience) => void;
}) {
  return (
    <div className="inline-flex items-center rounded-full border border-slate-line bg-graphite-raised p-1 font-mono text-xs">
      {(["beginner", "advanced"] as Audience[]).map((opt) => (
        <button
          key={opt}
          onClick={() => onChange(opt)}
          className={`px-3 py-1.5 rounded-full transition-colors focus-ring ${
            value === opt ? "bg-amber text-graphite font-medium" : "text-paper-dim hover:text-paper"
          }`}
        >
          {opt === "beginner" ? "beginner" : "advanced"}
        </button>
      ))}
    </div>
  );
}
