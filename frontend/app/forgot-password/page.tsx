"use client";

import { useState, FormEvent } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { forgotPassword, resetPassword, resendOtp, ApiRequestError } from "@/lib/api";

export default function ForgotPasswordPage() {
  const router = useRouter();

  const [step, setStep] = useState<"request" | "reset">("request");
  const [email, setEmail] = useState("");
  const [otp, setOtp] = useState("");
  const [newPassword, setNewPassword] = useState("");

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  async function handleRequestSubmit(e: FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const res = await forgotPassword(email.trim());
      setNotice(res.message);
      setStep("reset");
    } catch (err) {
      setError((err as ApiRequestError).message);
    } finally {
      setLoading(false);
    }
  }

  async function handleResetSubmit(e: FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      await resetPassword(email.trim(), otp.trim(), newPassword);
      router.push("/login");
    } catch (err) {
      setError((err as ApiRequestError).message);
    } finally {
      setLoading(false);
    }
  }

  async function handleResend() {
    setError(null);
    setNotice(null);
    try {
      const res = await resendOtp(email.trim(), "reset");
      setNotice(res.message);
    } catch (err) {
      setError((err as ApiRequestError).message);
    }
  }

  if (step === "reset") {
    return (
      <main className="max-w-md mx-auto px-6 py-20">
        <h1 className="font-display text-2xl sm:text-3xl font-semibold text-paper mb-2">Reset your password</h1>
        <p className="text-paper-dim mb-8">
          Enter the code we sent to <span className="text-paper">{email}</span> along with a new password.
        </p>

        <form onSubmit={handleResetSubmit} className="space-y-4">
          <div>
            <label htmlFor="otp" className="block text-sm text-paper-dim mb-1.5">
              Reset code
            </label>
            <input
              id="otp"
              inputMode="numeric"
              pattern="[0-9]*"
              maxLength={6}
              required
              value={otp}
              onChange={(e) => setOtp(e.target.value.replace(/\D/g, ""))}
              placeholder="123456"
              className="w-full rounded-lg border border-slate-line bg-graphite-raised px-4 py-2.5 text-center text-lg tracking-[0.3em] text-paper outline-none focus:border-amber transition-colors font-mono"
            />
          </div>

          <div>
            <label htmlFor="newPassword" className="block text-sm text-paper-dim mb-1.5">
              New password
            </label>
            <input
              id="newPassword"
              type="password"
              required
              minLength={8}
              autoComplete="new-password"
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
              className="w-full rounded-lg border border-slate-line bg-graphite-raised px-4 py-2.5 text-sm text-paper outline-none focus:border-amber transition-colors"
            />
            <p className="mt-1.5 text-xs text-paper-dim/70">At least 8 characters.</p>
          </div>

          {notice && !error && (
            <div className="rounded-lg border border-teal/40 bg-teal/10 px-4 py-3 text-sm text-paper-dim">
              {notice}
            </div>
          )}
          {error && (
            <div className="rounded-lg border border-coral/40 bg-coral/10 px-4 py-3 text-sm text-paper-dim">
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={loading || otp.length < 6}
            className="w-full rounded-lg bg-amber px-4 py-2.5 font-medium text-sm text-graphite hover:bg-amber-dim transition-colors focus-ring disabled:opacity-60"
          >
            {loading ? "Resetting…" : "Reset password"}
          </button>
        </form>

        <p className="mt-6 text-sm text-paper-dim">
          Didn't get a code?{" "}
          <button onClick={handleResend} className="text-teal hover:underline">
            Resend it
          </button>
        </p>
      </main>
    );
  }

  return (
    <main className="max-w-md mx-auto px-6 py-20">
      <h1 className="font-display text-2xl sm:text-3xl font-semibold text-paper mb-2">Forgot your password?</h1>
      <p className="text-paper-dim mb-8">
        Enter your account email and we'll send you a code to reset it.
      </p>

      <form onSubmit={handleRequestSubmit} className="space-y-4">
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
          {loading ? "Sending…" : "Send reset code"}
        </button>
      </form>

      <p className="mt-6 text-sm text-paper-dim">
        Remembered it?{" "}
        <Link href="/login" className="text-teal hover:underline">
          Sign in
        </Link>
      </p>
    </main>
  );
}
