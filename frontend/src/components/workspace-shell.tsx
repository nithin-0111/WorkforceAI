"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { createContext, useContext } from "react";

import { AuthUser } from "@/lib/auth";

const AuthUserContext = createContext<AuthUser | null>(null);

export function useAuthUser(): AuthUser {
  const user = useContext(AuthUserContext);
  if (!user) throw new Error("useAuthUser must be used inside the protected workspace.");
  return user;
}

type Props = Readonly<{
  user: AuthUser;
  signingOut: boolean;
  onSignOut: () => void;
  children: React.ReactNode;
}>;

export default function WorkspaceShell({ user, signingOut, onSignOut, children }: Props) {
  const pathname = usePathname();
  const employeeOnly = user.role === "EMPLOYEE";
  const navigation = [
    { label: "Overview", href: "/" },
    ...(employeeOnly
      ? user.employee_id ? [{ label: "My profile", href: `/employees/${user.employee_id}` }] : []
      : [{ label: "Employees", href: "/employees" }, { label: "Departments", href: "/departments" }]),
  ];
  const title = pathname.startsWith("/employees/")
    ? "Employee profile"
    : pathname === "/employees"
      ? "Employee directory"
      : pathname.startsWith("/departments/")
        ? "Department details"
        : pathname === "/departments"
          ? "Departments"
          : "Workforce overview";

  return (
    <AuthUserContext.Provider value={user}>
    <div className="workspace-frame">
      <aside className="workspace-sidebar">
        <Link className="workspace-brand" href="/">
          <span className="workspace-brand-icon" aria-hidden="true">W</span>
          WorkforceAI
        </Link>
        <p className="workspace-nav-label">Workspace</p>
        <nav className="workspace-nav" aria-label="Main navigation">
          {navigation.map((item) => {
            const active = item.href === "/" ? pathname === "/" : pathname === item.href || pathname.startsWith(`${item.href}/`);
            return (
              <Link className={`workspace-nav-link${active ? " active" : ""}`} href={item.href} key={item.href} aria-current={active ? "page" : undefined}>
                <span className="nav-indicator" aria-hidden="true" />{item.label}
              </Link>
            );
          })}
        </nav>
        <div className="sidebar-account">
          <span className="account-avatar" aria-hidden="true">{user.email.slice(0, 1).toUpperCase()}</span>
          <span className="account-copy"><strong>{user.email}</strong><small>{user.role}</small></span>
        </div>
      </aside>
      <div className="workspace-main">
        <header className="workspace-topbar">
          <div><p className="topbar-kicker">Workforce management</p><h1>{title}</h1></div>
          <button className="signout-button" disabled={signingOut} onClick={onSignOut}>
            {signingOut ? "Signing out…" : "Sign out"}
          </button>
        </header>
        <main className="workspace-content">{children}</main>
      </div>
    </div>
    </AuthUserContext.Provider>
  );
}
