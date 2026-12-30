"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";

import { AuthUser, getCurrentUser, logout } from "@/lib/auth";

export default function AuthGate({ children }: Readonly<{ children: React.ReactNode }>) {
  const router = useRouter();
  const [user, setUser] = useState<AuthUser | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [signingOut, setSigningOut] = useState(false);

  useEffect(() => {
    let active = true;
    getCurrentUser()
      .then((currentUser) => {
        if (!active) return;
        if (!currentUser) router.replace("/login");
        else setUser(currentUser);
      })
      .catch((reason: unknown) => {
        if (active) setError(reason instanceof Error ? reason.message : "Could not verify your session.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => { active = false; };
  }, [router]);

  async function signOut() {
    setSigningOut(true);
    setError("");
    try {
      await logout();
      router.replace("/login");
      router.refresh();
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Could not sign out.");
      setSigningOut(false);
    }
  }

  if (loading) return <main className="auth-loading" role="status">Checking your session…</main>;
  if (!user) {
    return <main className="auth-loading" role="alert">{error || "Redirecting to sign in…"}</main>;
  }

  return (
    <>
      <div className="session-strip">
        <span>{user.email}<span className="session-role">{user.role}</span></span>
        <button className="signout-button" disabled={signingOut} onClick={signOut}>
          {signingOut ? "Signing out…" : "Sign out"}
        </button>
      </div>
      {error && <p className="session-error" role="alert">{error}</p>}
      {children}
    </>
  );
}
