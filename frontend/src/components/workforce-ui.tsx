import Link from "next/link";

import { Employee } from "@/lib/auth";

export function PageHeading({ eyebrow, title, description, action }: {
  eyebrow?: string;
  title: string;
  description: string;
  action?: React.ReactNode;
}) {
  return (
    <div className="page-heading">
      <div>{eyebrow && <p className="section-kicker">{eyebrow}</p>}<h2>{title}</h2><p className="muted-copy">{description}</p></div>
      {action}
    </div>
  );
}

export function StatusBadge({ active }: { active: boolean }) {
  return <span className={`status-pill ${active ? "status-active" : "status-inactive"}`}><span aria-hidden="true" />{active ? "Active" : "Inactive"}</span>;
}

export function EmployeeTable({ employees, emptyMessage = "No employees match these filters." }: {
  employees: Employee[];
  emptyMessage?: string;
}) {
  if (employees.length === 0) return <div className="empty-panel">{emptyMessage}</div>;
  return (
    <div className="table-scroll">
      <table className="employee-table">
        <caption className="sr-only">Employee directory results</caption>
        <thead><tr><th scope="col">Employee</th><th scope="col">Employee ID</th><th scope="col">Department</th><th scope="col">Job title</th><th scope="col">Status</th></tr></thead>
        <tbody>
          {employees.map((employee) => (
            <tr key={employee.id}>
              <td><Link className="employee-name-link" href={`/employees/${employee.id}`}><span className="table-avatar" aria-hidden="true">{employee.first_name.slice(0, 1)}{employee.last_name.slice(0, 1)}</span><span><strong>{employee.first_name} {employee.last_name}</strong><small>{employee.email}</small></span></Link></td>
              <td className="secondary-cell">{employee.employee_number}</td>
              <td>{employee.department_name || `Department ${employee.department_id}`}</td>
              <td>{employee.job_title}</td>
              <td><StatusBadge active={employee.is_active} /></td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export function LoadingPanel({ label = "Loading records…" }: { label?: string }) {
  return <div className="loading-panel" role="status"><span className="loading-spinner" aria-hidden="true" />{label}</div>;
}

export function ErrorPanel({ message, onRetry }: { message: string; onRetry?: () => void }) {
  return <div className="error-panel" role="alert"><span>{message}</span>{onRetry && <button className="secondary-button" onClick={onRetry}>Try again</button>}</div>;
}
