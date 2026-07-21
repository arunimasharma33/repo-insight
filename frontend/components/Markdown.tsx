"use client";

import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

export default function Markdown({ children }: { children: string }) {
  return (
    <div className="prose-repo">
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        components={{
          h1: (p) => <h1 className="font-display text-2xl font-semibold text-paper mt-6 mb-3" {...p} />,
          h2: (p) => <h2 className="font-display text-xl font-semibold text-paper mt-6 mb-3" {...p} />,
          h3: (p) => <h3 className="font-display text-lg font-semibold text-paper mt-5 mb-2" {...p} />,
          p: (p) => <p className="text-paper-dim leading-relaxed mb-3" {...p} />,
          ul: (p) => <ul className="list-disc pl-5 space-y-1.5 text-paper-dim mb-3" {...p} />,
          ol: (p) => <ol className="list-decimal pl-5 space-y-1.5 text-paper-dim mb-3" {...p} />,
          li: (p) => <li {...p} />,
          a: (p) => <a className="text-teal underline decoration-teal/40 hover:decoration-teal" {...p} />,
          strong: (p) => <strong className="text-paper font-semibold" {...p} />,
          code: ({ className, children, ...rest }: any) => {
            const isBlock = /language-/.test(className || "");
            if (isBlock) {
              return (
                <code className="block font-mono text-xs text-amber whitespace-pre" {...rest}>
                  {children}
                </code>
              );
            }
            return (
              <code className="font-mono text-[0.85em] bg-slate px-1.5 py-0.5 rounded text-teal" {...rest}>
                {children}
              </code>
            );
          },
          pre: (p) => (
            <pre className="bg-graphite-raised border border-slate-line rounded-lg p-4 overflow-x-auto mb-4" {...p} />
          ),
          table: (p) => (
            <div className="overflow-x-auto mb-4">
              <table className="w-full text-sm border-collapse" {...p} />
            </div>
          ),
          th: (p) => (
            <th className="text-left font-mono text-xs uppercase tracking-wide text-paper-dim border-b border-slate-line py-2 pr-4" {...p} />
          ),
          td: (p) => <td className="py-2 pr-4 border-b border-slate-line/60 text-paper-dim" {...p} />,
          blockquote: (p) => (
            <blockquote className="border-l-2 border-amber pl-4 italic text-paper-dim mb-3" {...p} />
          ),
        }}
      >
        {children}
      </ReactMarkdown>
    </div>
  );
}
