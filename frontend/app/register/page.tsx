"use client";

import { Suspense, useState, FormEvent } from "react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { registerAccount, verifyEmail, resendOtp, ApiRequestError } from "@/lib/api";
import { useAuth } from "@/lib/AuthContext";

function RegisterContent() {
  const router = useRouter();
  const params = useSearchParams();
  const { refresh } = useAuth();

  const [step, setStep] = useState<"details" | "verify">(
    params.get("step") === "verify" ? "verify" : "details"
  );
  const [name, setName] = useState("");
  const [email, setEmail] = useState(params.get("email") || "");
  const [password, setPassword] = useState("");
  const [otp, setOtp] = useState("");

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(
    params.get("step") === "verify" ? "We've sent a new verification code to your email." : null
  );

  async function handleDetailsSubmit(e: FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const res = await registerAccount(name.trim(), email.trim(), password);
      setNotice(res.message);
      setStep("verify");
    } catch (err) {
      setError((err as ApiRequestError).message);
    } finally {
      setLoading(false);
    }
  }

  async function handleVerifySubmit(e: FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      await verifyEmail(email.trim(), otp.trim());
      await refresh();
      router.push("/history");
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
      const res = await resendOtp(email.trim(), "verify");
      setNotice(res.message);
    } catch (err) {
      setError((err as ApiRequestError).message);
    }
  }

  if (step === "verify") {
    return (
      <main className="max-w-md mx-auto px-6 py-20">
        <h1 className="font-display text-2xl sm:text-3xl font-semibold text-paper mb-2">Check your email</h1>
        <p className="text-paper-dim mb-8">
          Enter the 6-digit code we sent to <span className="text-paper">{email}</span>.
        </p>

        <form onSubmit={handleVerifySubmit} className="space-y-4">
          <div>
            <label htmlFor="otp" className="block text-sm text-paper-dim mb-1.5">
              Verification code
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
            {loading ? "Verifying…" : "Verify & continue"}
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
      <h1 className="font-display text-2xl sm:text-3xl font-semibold text-paper mb-2">Create your account</h1>
      <p className="text-paper-dim mb-8">Save every repository you analyze or compare so you can come back to it.</p>

      <form onSubmit={handleDetailsSubmit} className="space-y-4">
        <div>
          <label htmlFor="name" className="block text-sm text-paper-dim mb-1.5">
            Name
          </label>
          <input
            id="name"
            required
            autoComplete="name"
            value={name}
            onChange={(e) => setName(e.target.value)}
            className="w-full rounded-lg border border-slate-line bg-graphite-raised px-4 py-2.5 text-sm text-paper outline-none focus:border-amber transition-colors"
          />
        </div>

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
          <label htmlFor="password" className="block text-sm text-paper-dim mb-1.5">
            Password
          </label>
          <input
            id="password"
            type="password"
            required
            minLength={8}
            autoComplete="new-password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="w-full rounded-lg border border-slate-line bg-graphite-raised px-4 py-2.5 text-sm text-paper outline-none focus:border-amber transition-colors"
          />
          <p className="mt-1.5 text-xs text-paper-dim/70">At least 8 characters.</p>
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
          {loading ? "Creating account…" : "Create account"}
        </button>
      </form>

      <p className="mt-6 text-sm text-paper-dim">
        Already have an account?{" "}
        <Link href="/login" className="text-teal hover:underline">
          Sign in
        </Link>
      </p>
    </main>
  );
}

export default function RegisterPage() {
  return (
    <Suspense fallback={null}>
      <RegisterContent />
    </Suspense>
  );
}
