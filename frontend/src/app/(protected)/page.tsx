"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";

import { ApiError, apiGet, Employee } from "@/lib/auth";
import { useAuthUser } from "@/components/workspace-shell";

type DepartmentDistribution = { department_id: number; department_name: string; employee_count: number };
type WorkforceSummary = {
  total_employees: number;
  active_employees: number;
  department_count: number;
  distribution_by_department: DepartmentDistribution[];
  recent_employees: Employee[];
};

function formatDate(value: string): string {
  return new Intl.DateTimeFormat(undefined, { dateStyle: "medium" }).format(new Date(value));
}

function ProfileOverview({ employee }: { employee: Employee }) {
  return (
    <section className="profile-overview-card">
      <div className="profile-avatar" aria-hidden="true">{employee.first_name.slice(0, 1)}{employee.last_name.slice(0, 1)}</div>
      <div>
        <p className="section-kicker">Your employee profile</p>
        <h2>{employee.first_name} {employee.last_name}</h2>
        <p className="muted-copy">{employee.job_title} · {employee.department_name || `Department ${employee.department_id}`}</p>
        <Link className="text-link" href={`/employees/${employee.id}`}>View profile <span aria-hidden="true">→</span></Link>
      </div>
      <span className={`status-pill ${employee.is_active ? "status-active" : "status-inactive"}`}>
        {employee.is_active ? "Active" : "Inactive"}
      </span>
    </section>
  );
}

export default function Home() {
  const user = useAuthUser();
  const router = useRouter();
  const [summary, setSummary] = useState<WorkforceSummary | null>(null);
  const [ownProfile, setOwnProfile] = useState<Employee | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const controller = new AbortController();
    const request = user.role === "EMPLOYEE" && user.employee_id
      ? apiGet<Employee>(`/employees/${user.employee_id}`, { signal: controller.signal }).then(({ data }) => setOwnProfile(data))
      : user.role === "EMPLOYEE"
        ? Promise.resolve()
        : apiGet<WorkforceSummary>("/dashboard/summary", { signal: controller.signal }).then(({ data }) => setSummary(data));

    request.catch((reason: unknown) => {
      if (reason instanceof DOMException && reason.name === "AbortError") return;
      if (reason instanceof ApiError && reason.status === 401) router.replace("/login");
      else setError(reason instanceof Error ? reason.message : "Could not load workforce data.");
    }).finally(() => setLoading(false));
    return () => controller.abort();
  }, [router, user]);

  if (loading) return <main className="page-content"><div className="loading-panel" role="status">Loading workforce overview…</div></main>;
  if (user.role === "EMPLOYEE") {
    if (error) return <main className="page-content"><div className="error-panel" role="alert">{error}</div></main>;
    return (
      <div className="page-content">
        <div className="page-heading"><div><p className="section-kicker">Personal workspace</p><h2>Welcome back</h2><p className="muted-copy">Your workforce profile and account information.</p></div></div>
        {ownProfile ? <ProfileOverview employee={ownProfile} /> : <div className="empty-panel">Your account is not linked to an employee profile yet.</div>}
      </div>
    );
  }
  if (error) return <main className="page-content"><div className="error-panel" role="alert">{error}</div></main>;
  if (!summary) return <main className="page-content"><div className="empty-panel">No workforce summary is available.</div></main>;

  const activeShare = summary.total_employees ? Math.round(summary.active_employees / summary.total_employees * 100) : 0;
  const maxDepartmentCount = Math.max(...summary.distribution_by_department.map((item) => item.employee_count), 1);

  return (
    <div className="page-content">
      <div className="page-heading">
        <div><p className="section-kicker">People and organization</p><h2>Workforce overview</h2><p className="muted-copy">A current view of employees and department distribution.</p></div>
        <Link className="primary-link" href="/employees">View employee directory <span aria-hidden="true">→</span></Link>
      </div>
      <section className="metric-grid" aria-label="Workforce metrics">
        <article className="metric-card"><span className="metric-icon metric-blue" aria-hidden="true">P</span><p>Total employees</p><strong>{summary.total_employees.toLocaleString()}</strong><small>All employee records</small></article>
        <article className="metric-card"><span className="metric-icon metric-green" aria-hidden="true">✓</span><p>Active employees</p><strong>{summary.active_employees.toLocaleString()}</strong><small>{activeShare}% of employee records</small></article>
        <article className="metric-card"><span className="metric-icon metric-violet" aria-hidden="true">▤</span><p>Departments</p><strong>{summary.department_count.toLocaleString()}</strong><small>Active departments</small></article>
      </section>

      <section className="dashboard-grid">
        <article className="surface-card distribution-card">
          <div className="card-heading"><div><h3>Employees by department</h3><p>Active employee distribution</p></div><Link href="/departments" className="text-link">Departments <span aria-hidden="true">→</span></Link></div>
          {summary.distribution_by_department.length === 0 ? <div className="empty-inline">No departments have been added.</div> : (
            <ul className="distribution-list">
              {summary.distribution_by_department.map((item) => (
                <li key={item.department_id}>
                  <div className="distribution-label"><Link href={`/departments/${item.department_id}`}>{item.department_name}</Link><strong>{item.employee_count}</strong></div>
                  <div className="distribution-track" role="progressbar" aria-label={`${item.department_name} active employees`} aria-valuemin={0} aria-valuemax={maxDepartmentCount} aria-valuenow={item.employee_count}>
                    <span style={{ width: `${item.employee_count / maxDepartmentCount * 100}%` }} />
                  </div>
                </li>
              ))}
            </ul>
          )}
        </article>

        <article className="surface-card recent-card">
          <div className="card-heading"><div><h3>Recent additions</h3><p>Most recently created employee records</p></div><Link href="/employees" className="text-link">View all <span aria-hidden="true">→</span></Link></div>
          {summary.recent_employees.length === 0 ? <div className="empty-inline">No employee records yet.</div> : (
            <div className="recent-list">
              {summary.recent_employees.map((employee) => (
                <Link href={`/employees/${employee.id}`} className="recent-item" key={employee.id}>
                  <span className="recent-avatar" aria-hidden="true">{employee.first_name.slice(0, 1)}{employee.last_name.slice(0, 1)}</span>
                  <span className="recent-copy"><strong>{employee.first_name} {employee.last_name}</strong><small>{employee.job_title} · {employee.department_name}</small></span>
                  <time dateTime={employee.created_at}>{formatDate(employee.created_at)}</time>
                </Link>
              ))}
            </div>
          )}
        </article>
      </section>
      <p className="data-note">Overview values are calculated from current employee and department records.</p>
    </div>
  );
}
