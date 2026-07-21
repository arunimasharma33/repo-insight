import { RuntimeFlow } from "@/lib/types";
import MermaidDiagram from "@/components/MermaidDiagram";

export default function RuntimeTab({ runtime }: { runtime: RuntimeFlow }) {
  return (
    <div className="space-y-8 animate-rise">
      {runtime.entrypoints.length > 0 && (
        <div>
          <h3 className="font-mono text-xs uppercase tracking-wide text-paper-dim mb-3">Detected entrypoints</h3>
          <div className="flex flex-wrap gap-2">
            {runtime.entrypoints.map((e) => (
              <code key={e} className="font-mono text-xs rounded bg-slate px-2.5 py-1 text-teal">
                {e}
              </code>
            ))}
          </div>
        </div>
      )}

      <div>
        <h3 className="font-mono text-xs uppercase tracking-wide text-paper-dim mb-3">What happens when it runs</h3>
        <div className="commit-rail pl-1">
          {runtime.steps.map((step, i) => (
            <div key={i} className="flex gap-4 py-2.5">
              <div className="commit-dot mt-1" />
              <p className="text-paper-dim leading-relaxed">{step}</p>
            </div>
          ))}
        </div>
      </div>

      <div>
        <h3 className="font-mono text-xs uppercase tracking-wide text-paper-dim mb-3">Flow diagram</h3>
        <MermaidDiagram chart={runtime.diagram_mermaid} />
      </div>
    </div>
  );
}
