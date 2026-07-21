import { ArchitectureReport } from "@/lib/types";
import MermaidDiagram from "@/components/MermaidDiagram";
import FileTree from "@/components/FileTree";

const KIND_COLOR: Record<string, string> = {
  entrypoint: "text-amber",
  config: "text-teal",
  "core-module": "text-paper",
  test: "text-paper-dim",
  docs: "text-paper-dim",
};

export default function ArchitectureTab({ architecture }: { architecture: ArchitectureReport }) {
  return (
    <div className="space-y-8 animate-rise">
      <div className="grid md:grid-cols-2 gap-6">
        <div>
          <h3 className="font-mono text-xs uppercase tracking-wide text-paper-dim mb-3">File tree</h3>
          <FileTree tree={architecture.tree} />
        </div>
        <div>
          <h3 className="font-mono text-xs uppercase tracking-wide text-paper-dim mb-3">Module overview</h3>
          <div className="rounded-lg border border-slate-line bg-graphite-raised overflow-hidden">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-slate-line">
                  <th className="text-left font-mono text-xs text-paper-dim px-3 py-2">dir</th>
                  <th className="text-left font-mono text-xs text-paper-dim px-3 py-2">files</th>
                  <th className="text-left font-mono text-xs text-paper-dim px-3 py-2">languages</th>
                </tr>
              </thead>
              <tbody>
                {architecture.module_map.map((row) => (
                  <tr key={row.directory} className="border-b border-slate-line/50 last:border-0">
                    <td className="px-3 py-2 font-mono text-paper">{row.directory}</td>
                    <td className="px-3 py-2 font-mono text-paper-dim">{row.file_count}</td>
                    <td className="px-3 py-2 text-paper-dim text-xs">{row.languages}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <div>
        <h3 className="font-mono text-xs uppercase tracking-wide text-paper-dim mb-3">Key components</h3>
        <div className="space-y-2">
          {architecture.key_components.map((kc) => (
            <div
              key={kc.path}
              className="flex flex-col sm:flex-row sm:items-center gap-1 sm:gap-3 rounded-lg border border-slate-line bg-graphite-raised px-4 py-2.5"
            >
              <span className={`font-mono text-[10px] uppercase tracking-wide w-24 shrink-0 ${KIND_COLOR[kc.kind] || "text-paper-dim"}`}>
                {kc.kind}
              </span>
              <code className="font-mono text-xs text-paper shrink-0">{kc.path}</code>
              <span className="text-paper-dim text-xs">{kc.reason}</span>
            </div>
          ))}
        </div>
      </div>

      <div>
        <h3 className="font-mono text-xs uppercase tracking-wide text-paper-dim mb-3">Architecture map</h3>
        <MermaidDiagram chart={architecture.diagram_mermaid} />
      </div>
    </div>
  );
}
