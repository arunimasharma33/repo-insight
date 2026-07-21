"use client";

import { useEffect, useRef, useState } from "react";

let renderCounter = 0;

export default function MermaidDiagram({ chart }: { chart: string }) {
  const ref = useRef<HTMLDivElement>(null);
  const [status, setStatus] = useState<"loading" | "ok" | "error">("loading");

  useEffect(() => {
    let cancelled = false;
    setStatus("loading");

    async function render() {
      try {
        const mod = await import("mermaid");
        const mermaid = mod.default;
        mermaid.initialize({
          startOnLoad: false,
          theme: "base",
          themeVariables: {
            background: "#12141A",
            primaryColor: "#181B23",
            primaryTextColor: "#EDEEF0",
            primaryBorderColor: "#4FB6A8",
            lineColor: "#4FB6A8",
            secondaryColor: "#2A2E38",
            tertiaryColor: "#181B23",
            fontFamily: "IBM Plex Mono, monospace",
            fontSize: "13px",
          },
          securityLevel: "loose",
        });

        renderCounter += 1;
        const id = `mmd-${Date.now()}-${renderCounter}`;
        const { svg } = await mermaid.render(id, chart.trim());

        if (!cancelled && ref.current) {
          ref.current.innerHTML = svg;
          setStatus("ok");
        }
      } catch (err) {
        console.error("Mermaid render failed:", err);
        if (!cancelled) setStatus("error");
      }
    }

    if (chart && chart.trim()) {
      render();
    } else {
      setStatus("error");
    }

    return () => {
      cancelled = true;
    };
  }, [chart]);

  if (status === "error") {
    return (
      <div className="rounded-lg border border-slate-line bg-graphite-raised p-6 text-center">
        <p className="text-sm text-paper-dim">A visual diagram isn't available for this view — see the details above instead.</p>
      </div>
    );
  }

  return (
    <div className="overflow-x-auto rounded-lg border border-slate-line bg-graphite-raised p-4 min-h-[160px] flex items-center">
      {status === "loading" && <p className="w-full text-center font-mono text-xs text-paper-dim animate-blink">rendering diagram…</p>}
      <div ref={ref} className={`min-w-[280px] w-full flex justify-center ${status === "loading" ? "hidden" : ""}`} />
    </div>
  );
}
