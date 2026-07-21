import {
  Audience,
  AnalyzeResponse,
  QAResponse,
  DocEnhanceResponse,
  CompareResponse,
  MeResponse,
  MessageResponse,
  HistoryItem,
} from "./types";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export class ApiRequestError extends Error {
  status: number;
  code: string;
  constructor(status: number, code: string, message: string) {
    super(message);
    this.status = status;
    this.code = code;
  }
}

async function handleResponse<T>(res: Response): Promise<T> {
  if (!res.ok) {
    let message = `Request failed with status ${res.status}`;
    let code = "unknown_error";
    try {
      const data = await res.json();
      message = data.message || data.detail || message;
      code = data.error || code;
    } catch {
      // response wasn't JSON, keep default message
    }
    throw new ApiRequestError(res.status, code, message);
  }
  return res.json() as Promise<T>;
}

async function post<T>(path: string, body: unknown): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    credentials: "include",
    body: JSON.stringify(body),
  });
  return handleResponse<T>(res);
}

async function get<T>(path: string): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, {
    method: "GET",
    credentials: "include",
  });
  return handleResponse<T>(res);
}

async function del<T>(path: string): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, {
    method: "DELETE",
    credentials: "include",
  });
  return handleResponse<T>(res);
}

// --- Analysis ---------------------------------------------------------

export function analyzeRepo(repo_url: string, audience: Audience, branch?: string) {
  return post<AnalyzeResponse>("/api/analyze", { repo_url, audience, branch });
}

export function askQuestion(session_id: string, question: string, audience: Audience) {
  return post<QAResponse>("/api/qa", { session_id, question, audience });
}

export function enhanceDocs(session_id: string) {
  return post<DocEnhanceResponse>("/api/docs/enhance", { session_id });
}

export function compareRepos(repo_url_a: string, repo_url_b: string, audience: Audience) {
  return post<CompareResponse>("/api/compare", { repo_url_a, repo_url_b, audience });
}

// --- Auth ---------------------------------------------------------------

export function fetchMe() {
  return get<MeResponse>("/api/auth/me");
}

export async function logout() {
  await fetch(`${API_URL}/api/auth/logout`, { method: "POST", credentials: "include" });
}

export function registerAccount(name: string, email: string, password: string) {
  return post<MessageResponse>("/api/auth/register", { name, email, password });
}

export function verifyEmail(email: string, otp: string) {
  return post<MeResponse>("/api/auth/verify-email", { email, otp });
}

export function resendOtp(email: string, purpose: "verify" | "reset") {
  return post<MessageResponse>("/api/auth/resend-otp", { email, purpose });
}

export function loginAccount(email: string, password: string) {
  return post<MeResponse>("/api/auth/login", { email, password });
}

export function forgotPassword(email: string) {
  return post<MessageResponse>("/api/auth/forgot-password", { email });
}

export function resetPassword(email: string, otp: string, new_password: string) {
  return post<MessageResponse>("/api/auth/reset-password", { email, otp, new_password });
}

// --- History ---------------------------------------------------------------

export function fetchHistory() {
  return get<HistoryItem[]>("/api/history");
}

export function fetchHistoryDetail(id: number) {
  return get<AnalyzeResponse | CompareResponse>(`/api/history/${id}`);
}

export function deleteHistoryItem(id: number) {
  return del<{ ok: boolean }>(`/api/history/${id}`);
}
