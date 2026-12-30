"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { ApiError, apiGet, Department } from "@/lib/auth";
import { ErrorPanel, LoadingPanel, PageHeading } from "@/components/workforce-ui";

export default function DepartmentsPage() {
  const router = useRouter();
  const [departments, setDepartments] = useState<Department[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const controller = new AbortController();
    apiGet<Department[]>("/departments", { signal: controller.signal })
      .then(({ data }) => setDepartments(data))
      .catch((reason: unknown) => {
        if (reason instanceof DOMException && reason.name === "AbortError") return;
        if (reason instanceof ApiError && reason.status === 401) router.replace("/login");
        else setError(reason instanceof Error ? reason.message : "Could not load departments.");
      })
      .finally(() => { if (!controller.signal.aborted) setLoading(false); });
    return () => controller.abort();
  }, [router]);

  return (
    <div className="page-content">
      <PageHeading eyebrow="Organization" title="Departments" description="Explore teams and their current active employee counts." />
      {error ? <ErrorPanel message={error} /> : loading ? <LoadingPanel label="Loading departments…" /> : departments.length === 0 ? <div className="empty-panel">No active departments are available.</div> : (
        <section className="department-grid" aria-label="Departments">
          {departments.map((department) => (
            <Link className="surface-card department-card" href={`/departments/${department.id}`} key={department.id}>
              <span className="department-icon" aria-hidden="true">▤</span>
              <div className="department-card-body"><h3>{department.name}</h3><p>{department.description || "No description recorded."}</p></div>
              <div className="department-card-footer"><span><strong>{department.employee_count}</strong> active {department.employee_count === 1 ? "employee" : "employees"}</span><span className="department-arrow" aria-hidden="true">→</span></div>
            </Link>
          ))}
        </section>
      )}
    </div>
  );
}
