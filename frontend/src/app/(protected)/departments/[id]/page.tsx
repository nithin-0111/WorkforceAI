"use client";

import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { ApiError, apiGet, Department, Employee } from "@/lib/auth";
import { EmployeeTable, ErrorPanel, LoadingPanel, PageHeading } from "@/components/workforce-ui";

const pageSize = 10;

export default function DepartmentDetailsPage() {
  const { id } = useParams<{ id: string }>();
  const router = useRouter();
  const [department, setDepartment] = useState<Department | null>(null);
  const [employees, setEmployees] = useState<Employee[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const controller = new AbortController();
    const params = new URLSearchParams({
      department_id: id,
      offset: String(page * pageSize),
      limit: String(pageSize),
      include_inactive: "true",
    });
    setLoading(true);
    setError("");
    Promise.all([
      apiGet<Department>(`/departments/${encodeURIComponent(id)}`, { signal: controller.signal }),
      apiGet<Employee[]>(`/employees?${params.toString()}`, { signal: controller.signal }),
    ])
      .then(([departmentResult, employeeResult]) => {
        setDepartment(departmentResult.data);
        setEmployees(employeeResult.data);
        setTotal(employeeResult.total ?? employeeResult.data.length);
      })
      .catch((reason: unknown) => {
        if (reason instanceof DOMException && reason.name === "AbortError") return;
        if (reason instanceof ApiError && reason.status === 401) router.replace("/login");
        else setError(reason instanceof Error ? reason.message : "Could not load department details.");
      })
      .finally(() => { if (!controller.signal.aborted) setLoading(false); });
    return () => controller.abort();
  }, [id, page, router]);

  if (loading) return <div className="page-content"><LoadingPanel label="Loading department…" /></div>;
  if (error) return <div className="page-content"><ErrorPanel message={error} /></div>;
  if (!department) return <div className="page-content"><div className="empty-panel">Department not found.</div></div>;

  const pageCount = Math.max(1, Math.ceil(total / pageSize));
  return (
    <div className="page-content">
      <PageHeading eyebrow="Department" title={department.name} description={department.description || "No description recorded."} action={<Link className="secondary-link" href="/departments">← All departments</Link>} />
      <section className="metric-grid department-summary-grid" aria-label="Department summary">
        <article className="metric-card"><span className="metric-icon metric-blue" aria-hidden="true">P</span><p>Active employees</p><strong>{department.employee_count.toLocaleString()}</strong><small>Current active records in this department</small></article>
      </section>
      <section className="surface-card directory-card">
        <div className="card-heading"><div><h3>Department employees</h3><p>{total} employee records</p></div></div>
        <EmployeeTable employees={employees} emptyMessage="No employee records belong to this department." />
        {total > pageSize && <div className="pagination-row"><p>Page {page + 1} of {pageCount}</p><div><button className="secondary-button" onClick={() => setPage((value) => Math.max(0, value - 1))} disabled={page === 0}>Previous</button><button className="secondary-button" onClick={() => setPage((value) => Math.min(pageCount - 1, value + 1))} disabled={page + 1 >= pageCount}>Next</button></div></div>}
      </section>
    </div>
  );
}
