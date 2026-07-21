"use client";

import { useState, FormEvent } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { loginAccount, ApiRequestError } from "@/lib/api";
import { useAuth } from "@/lib/AuthContext";

export default function LoginPage() {
  const router = useRouter();
  const { refresh } = useAuth();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      await loginAccount(email.trim(), password);
      await refresh();
      router.push("/history");
    } catch (err) {
      const e2 = err as ApiRequestError;
      if (e2.status === 403) {
        // Backend already sent a fresh verification code for this case.
        router.push(`/register?email=${encodeURIComponent(email.trim())}&step=verify`);
        return;
      }
      setError(e2.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="max-w-md mx-auto px-6 py-20">
      <h1 className="font-display text-2xl sm:text-3xl font-semibold text-paper mb-2">Welcome back</h1>
      <p className="text-paper-dim mb-8">Sign in to see your saved analyses and comparisons.</p>

      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label htmlFor="email" className="block text-sm text-paper-dim mb-1.5">
            Email
          </label>
          <input
            id="email"
            type="email"
            required
            autoComplete="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="w-full rounded-lg border border-slate-line bg-graphite-raised px-4 py-2.5 text-sm text-paper outline-none focus:border-amber transition-colors"
          />
        </div>

        <div>
          <div className="flex items-center justify-between mb-1.5">
            <label htmlFor="password" className="block text-sm text-paper-dim">
              Password
            </label>
            <Link href="/forgot-password" className="text-xs text-teal hover:underline">
              Forgot password?
            </Link>
          </div>
          <input
            id="password"
            type="password"
            required
            autoComplete="current-password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="w-full rounded-lg border border-slate-line bg-graphite-raised px-4 py-2.5 text-sm text-paper outline-none focus:border-amber transition-colors"
          />
        </div>

        {error && (
          <div className="rounded-lg border border-coral/40 bg-coral/10 px-4 py-3 text-sm text-paper-dim">
            {error}
          </div>
        )}

        <button
          type="submit"
          disabled={loading}
          className="w-full rounded-lg bg-amber px-4 py-2.5 font-medium text-sm text-graphite hover:bg-amber-dim transition-colors focus-ring disabled:opacity-60"
        >
          {loading ? "Signing in…" : "Sign in"}
        </button>
      </form>

      <p className="mt-6 text-sm text-paper-dim">
        Don't have an account?{" "}
        <Link href="/register" className="text-teal hover:underline">
          Create one
        </Link>
      </p>
    </main>
  );
}
