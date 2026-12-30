"use client";

import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { ApiError, apiGet, Employee } from "@/lib/auth";
import { ErrorPanel, LoadingPanel, PageHeading, StatusBadge } from "@/components/workforce-ui";

export default function EmployeeProfilePage() {
  const { id } = useParams<{ id: string }>();
  const router = useRouter();
  const [employee, setEmployee] = useState<Employee | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const controller = new AbortController();
    setLoading(true);
    setError("");
    apiGet<Employee>(`/employees/${encodeURIComponent(id)}`, { signal: controller.signal })
      .then(({ data }) => setEmployee(data))
      .catch((reason: unknown) => {
        if (reason instanceof DOMException && reason.name === "AbortError") return;
        if (reason instanceof ApiError && reason.status === 401) router.replace("/login");
        else setError(reason instanceof Error ? reason.message : "Could not load this employee profile.");
      })
      .finally(() => { if (!controller.signal.aborted) setLoading(false); });
    return () => controller.abort();
  }, [id, router]);

  if (loading) return <div className="page-content"><LoadingPanel label="Loading employee profile…" /></div>;
  if (error) return <div className="page-content"><ErrorPanel message={error} /></div>;
  if (!employee) return <div className="page-content"><div className="empty-panel">Employee record not found.</div></div>;

  return (
    <div className="page-content">
      <PageHeading eyebrow="Employee record" title={`${employee.first_name} ${employee.last_name}`} description={employee.job_title} action={<Link className="secondary-link" href="/employees">← Back to directory</Link>} />
      <section className="surface-card profile-card" aria-label="Employee details">
        <div className="profile-card-heading">
          <span className="profile-avatar large" aria-hidden="true">{employee.first_name.slice(0, 1)}{employee.last_name.slice(0, 1)}</span>
          <div><p className="section-kicker">Employee profile</p><h3>{employee.first_name} {employee.last_name}</h3><p className="muted-copy">{employee.job_title}</p></div>
          <StatusBadge active={employee.is_active} />
        </div>
        <dl className="profile-details">
          <div><dt>Employee ID</dt><dd>{employee.employee_number}</dd></div>
          <div><dt>Email</dt><dd><a href={`mailto:${employee.email}`}>{employee.email}</a></dd></div>
          <div><dt>Department</dt><dd>{employee.department_name || `Department ${employee.department_id}`}</dd></div>
          <div><dt>Job title</dt><dd>{employee.job_title}</dd></div>
          <div><dt>Employment status</dt><dd><StatusBadge active={employee.is_active} /></dd></div>
          <div><dt>Hire date</dt><dd>{employee.hire_date ? new Intl.DateTimeFormat(undefined, { dateStyle: "medium", timeZone: "UTC" }).format(new Date(`${employee.hire_date}T00:00:00Z`)) : "Not recorded"}</dd></div>
        </dl>
      </section>
      <section className="surface-card skills-card">
        <div className="card-heading"><div><h3>Skills</h3><p>Skills recorded for this employee</p></div></div>
        {employee.skills.length === 0 ? <div className="empty-inline">No skills are recorded for this employee.</div> : (
          <ul className="skill-list">{employee.skills.map((skill) => <li key={skill.id}><strong>{skill.skill_name}</strong><span>{skill.years_experience} {skill.years_experience === 1 ? "year" : "years"} experience</span></li>)}</ul>
        )}
      </section>
    </div>
  );
}
