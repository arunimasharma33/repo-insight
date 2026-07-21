"use client";

import { useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useAuth } from "@/lib/AuthContext";

function Logo() {
  return (
    <span className="flex items-center gap-2 font-display font-semibold text-paper text-[15px]">
      <svg width="22" height="22" viewBox="0 0 22 22" fill="none">
        <circle cx="5" cy="5" r="3" stroke="#4FB6A8" strokeWidth="1.6" />
        <circle cx="17" cy="5" r="3" stroke="#E8A33D" strokeWidth="1.6" />
        <circle cx="11" cy="17" r="3" stroke="#4FB6A8" strokeWidth="1.6" />
        <path d="M7.5 6.5L14.5 6.5M6.5 7.7L10 14.5M15.5 7.7L12 14.5" stroke="#333947" strokeWidth="1.4" />
      </svg>
      Repo Insight
    </span>
  );
}

export default function Navbar() {
  const { user, loading, logout } = useAuth();
  const pathname = usePathname();
  const [menuOpen, setMenuOpen] = useState(false);

  const navLink = (href: string, label: string) => (
    <Link
      href={href}
      className={`text-sm transition-colors focus-ring rounded px-1 ${
        pathname === href ? "text-paper" : "text-paper-dim hover:text-paper"
      }`}
    >
      {label}
    </Link>
  );

  return (
    <header className="sticky top-0 z-40 border-b border-slate-line/70 bg-graphite/85 backdrop-blur">
      <div className="max-w-6xl mx-auto px-6 h-16 flex items-center justify-between">
        <Link href="/" className="focus-ring rounded">
          <Logo />
        </Link>

        <nav className="hidden sm:flex items-center gap-6">
          {navLink("/compare", "Compare")}
          {user && navLink("/history", "History")}
        </nav>

        <div className="relative">
          {loading ? (
            <div className="w-8 h-8 rounded-full bg-slate animate-pulse" />
          ) : user ? (
            <button
              onClick={() => setMenuOpen((v) => !v)}
              className="flex items-center gap-2 rounded-full border border-slate-line pl-1 pr-3 py-1 hover:border-teal/50 transition-colors focus-ring"
            >
              {user.avatar_url ? (
                <img src={user.avatar_url} alt="" className="w-7 h-7 rounded-full" />
              ) : (
                <div className="w-7 h-7 rounded-full bg-teal/20 text-teal flex items-center justify-center text-xs font-medium">
                  {(user.name || "U")[0]}
                </div>
              )}
              <span className="text-sm text-paper hidden sm:inline">{user.name || user.email}</span>
            </button>
          ) : (
            <Link
              href="/login"
              className="rounded-full bg-amber px-4 py-2 font-medium text-sm text-graphite hover:bg-amber-dim transition-colors focus-ring"
            >
              Sign in
            </Link>
          )}

          {menuOpen && user && (
            <>
              <div className="fixed inset-0 z-40" onClick={() => setMenuOpen(false)} />
              <div className="absolute right-0 mt-2 w-56 rounded-lg border border-slate-line bg-graphite-raised shadow-xl z-50 overflow-hidden animate-rise">
                <Link
                  href="/history"
                  onClick={() => setMenuOpen(false)}
                  className="block px-4 py-3 text-sm text-paper-dim hover:text-paper hover:bg-slate/60 sm:hidden"
                >
                  History
                </Link>
                <button
                  onClick={async () => {
                    setMenuOpen(false);
                    await logout();
                  }}
                  className="w-full text-left px-4 py-3 text-sm text-coral hover:bg-slate/60 transition-colors"
                >
                  Sign out
                </button>
              </div>
            </>
          )}
        </div>
      </div>
    </header>
  );
}
