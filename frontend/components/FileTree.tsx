"use client";

import { useState } from "react";
import { FileNode } from "@/lib/types";

function Node({ node, depth }: { node: FileNode; depth: number }) {
  const [open, setOpen] = useState(depth < 1);
  const isDir = node.type === "dir";

  if (!isDir) {
    return (
      <div
        className="flex items-center gap-2 py-1 text-sm font-mono text-paper-dim hover:text-paper"
        style={{ paddingLeft: depth * 16 + 8 }}
      >
        <span className="text-slate-line">·</span>
        <span>{node.name}</span>
        {node.language && (
          <span className="text-[10px] uppercase tracking-wide text-teal/70">{node.language}</span>
        )}
      </div>
    );
  }

  return (
    <div>
      <button
        onClick={() => setOpen(!open)}
        className="w-full flex items-center gap-2 py-1 text-sm font-mono text-paper hover:text-amber transition-colors focus-ring rounded"
        style={{ paddingLeft: depth * 16 + 8 }}
      >
        <span className="text-amber w-3 inline-block">{open ? "▾" : "▸"}</span>
        <span>{node.name || "/"}</span>
      </button>
      {open &&
        node.children?.map((child) => (
          <Node key={child.path || child.name} node={child} depth={depth + 1} />
        ))}
    </div>
  );
}

export default function FileTree({ tree }: { tree: FileNode }) {
  return (
    <div className="rounded-lg border border-slate-line bg-graphite-raised py-2 max-h-[420px] overflow-y-auto">
      <Node node={tree} depth={0} />
    </div>
  );
}
