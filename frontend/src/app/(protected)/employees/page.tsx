"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";

import { ApiError, apiGet, Department, Employee } from "@/lib/auth";
import { useAuthUser } from "@/components/workspace-shell";
import { EmployeeTable, ErrorPanel, LoadingPanel, PageHeading } from "@/components/workforce-ui";

const pageSize = 10;

export default function EmployeesPage() {
  const user = useAuthUser();
  const router = useRouter();
  const [employees, setEmployees] = useState<Employee[]>([]);
  const [departments, setDepartments] = useState<Department[]>([]);
  const [search, setSearch] = useState("");
  const [departmentId, setDepartmentId] = useState("");
  const [statusFilter, setStatusFilter] = useState("all");
  const [page, setPage] = useState(0);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    if (user.role === "EMPLOYEE") {
      setLoading(false);
      setError("Employee directory access is not available for your role.");
      return;
    }
    const controller = new AbortController();
    const params = new URLSearchParams({ offset: String(page * pageSize), limit: String(pageSize), include_inactive: "true" });
    if (search.trim()) params.set("search", search.trim());
    if (departmentId) params.set("department_id", departmentId);
    if (statusFilter !== "all") params.set("is_active", String(statusFilter === "active"));

    setLoading(true);
    setError("");
    Promise.all([
      apiGet<Employee[]>(`/employees?${params.toString()}`, { signal: controller.signal }),
      apiGet<Department[]>("/departments", { signal: controller.signal }),
    ])
      .then(([employeeResult, departmentResult]) => {
        setEmployees(employeeResult.data);
        setTotal(employeeResult.total ?? employeeResult.data.length);
        setDepartments(departmentResult.data);
      })
      .catch((reason: unknown) => {
        if (reason instanceof DOMException && reason.name === "AbortError") return;
        if (reason instanceof ApiError && reason.status === 401) router.replace("/login");
        else setError(reason instanceof Error ? reason.message : "Could not load employees.");
      })
      .finally(() => { if (!controller.signal.aborted) setLoading(false); });

    return () => controller.abort();
  }, [departmentId, page, router, search, statusFilter, user.role]);

  const pageCount = Math.max(1, Math.ceil(total / pageSize));
  const firstRecord = total === 0 ? 0 : page * pageSize + 1;
  const lastRecord = Math.min((page + 1) * pageSize, total);

  if (user.role === "EMPLOYEE") return <div className="page-content"><ErrorPanel message="Employee directory access is not available for your role." /></div>;

  return (
    <div className="page-content">
      <PageHeading eyebrow="People" title="Employee directory" description="Search and review employee records across your organization." />
      <section className="surface-card directory-card" aria-label="Employee directory">
        <div className="directory-toolbar">
          <label className="search-field"><span>Search employees</span><input type="search" value={search} onChange={(event) => { setSearch(event.target.value); setPage(0); }} placeholder="Name…" /></label>
          <label className="filter-field"><span>Department</span><select value={departmentId} onChange={(event) => { setDepartmentId(event.target.value); setPage(0); }}><option value="">All departments</option>{departments.map((department) => <option value={department.id} key={department.id}>{department.name}</option>)}</select></label>
          <label className="filter-field"><span>Employment status</span><select value={statusFilter} onChange={(event) => { setStatusFilter(event.target.value); setPage(0); }}><option value="all">All statuses</option><option value="active">Active</option><option value="inactive">Inactive</option></select></label>
        </div>
        {error ? <ErrorPanel message={error} /> : loading ? <LoadingPanel label="Loading employees…" /> : <EmployeeTable employees={employees} />}
        {!error && !loading && (
          <div className="pagination-row">
            <p>Showing {firstRecord}–{lastRecord} of {total} employees</p>
            <div><button className="secondary-button" onClick={() => setPage((value) => Math.max(0, value - 1))} disabled={page === 0}>Previous</button><span className="page-counter">Page {page + 1} of {pageCount}</span><button className="secondary-button" onClick={() => setPage((value) => Math.min(pageCount - 1, value + 1))} disabled={page + 1 >= pageCount}>Next</button></div>
          </div>
        )}
      </section>
    </div>
  );
}
