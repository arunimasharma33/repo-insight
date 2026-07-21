export type Audience = "beginner" | "advanced";

export interface RepoMeta {
  owner: string;
  name: string;
  full_name: string;
  url: string;
  default_branch: string;
  description: string | null;
  stars: number | null;
  forks: number | null;
  primary_language: string | null;
  languages: Record<string, number>;
  topics: string[];
}

export interface SummaryReport {
  tldr: string;
  purpose: string;
  technologies: string[];
  functionality: string[];
  audience: Audience;
}

export interface RuntimeFlow {
  steps: string[];
  entrypoints: string[];
  diagram_mermaid: string;
}

export interface FileNode {
  name: string;
  path: string;
  type: "dir" | "file";
  language: string | null;
  size: number | null;
  children: FileNode[] | null;
}

export interface KeyComponent {
  path: string;
  kind: "entrypoint" | "config" | "core-module" | "test" | "docs";
  reason: string;
}

export interface ArchitectureReport {
  tree: FileNode;
  key_components: KeyComponent[];
  module_map: { directory: string; file_count: number; languages: string }[];
  diagram_mermaid: string;
}

export interface CodeWalkthroughItem {
  path: string;
  symbol: string;
  kind: string;
  explanation: string;
  beginner_notes: string | null;
}

export interface AnalyzeResponse {
  session_id: string;
  meta: RepoMeta;
  summary: SummaryReport;
  runtime: RuntimeFlow;
  architecture: ArchitectureReport;
  walkthrough: CodeWalkthroughItem[];
  indexed_files: number;
  warnings: string[];
}

export interface QAResponse {
  answer: string;
  sources: string[];
}

export interface DocEnhanceResponse {
  original_readme_found: boolean;
  improved_readme_markdown: string;
  suggestions: string[];
}

export interface CompareResponse {
  session_id_a: string;
  session_id_b: string;
  summary_a: SummaryReport;
  summary_b: SummaryReport;
  comparison_markdown: string;
  verdict_table: Record<string, string>[];
}

export interface ApiError {
  error: string;
  message: string;
}

export interface AuthUser {
  id: number;
  name: string | null;
  email: string;
  avatar_url: string | null;
  is_verified: boolean;
}

export interface MeResponse {
  authenticated: boolean;
  user: AuthUser | null;
}

export interface MessageResponse {
  message: string;
}

export interface HistoryItem {
  id: number;
  session_id: string;
  repo_url: string;
  full_name: string;
  kind: "analysis" | "comparison";
  audience: Audience;
  tldr: string | null;
  created_at: string;
}
