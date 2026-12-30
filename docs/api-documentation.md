# API documentation

## Base URL

Local development: `http://localhost:8000/api/v1`. FastAPI's interactive docs are at `/docs`.

## Health

- `GET /health` — process health, returns `{"status":"ok","service":"workforceai-api"}`.

## Authentication

- `GET /auth/csrf` — sets the signed CSRF cookie and returns its matching token for the request header.
- `POST /auth/login` — JSON body `{ "email": "...", "password": "..." }`; requires matching CSRF cookie and `X-CSRF-Token` header. Sets an HTTP-only JWT cookie and returns only safe user fields.
- `GET /auth/me` — returns the current active user; `401` if missing or invalid session.
- `POST /auth/logout` — requires matching CSRF header/cookie and expires both cookies; returns `204`.

The auth cookie name, path, secure flag, same-site setting, and lifetime are environment-configured. Browser requests must include credentials. Password hashes and JWTs are never returned in JSON. Logout clears the browser cookie; an already copied JWT remains valid until its short expiration unless the associated account is deactivated.

## Role access

| Role | Current API access |
| --- | --- |
| ADMIN | All current employee and department endpoints |
| HR | Employee create, update, and deactivate; employee and department reads |
| MANAGER | Employee and department reads |
| EMPLOYEE | Read linked employee profile; update own first name, last name, email, and skills |

Unauthenticated requests receive `401`; authenticated users lacking permission receive `403`. All unsafe browser requests require CSRF validation.

## Employees

- `POST /employees` — create an employee with optional skills; returns `201`.
- `GET /employees?offset=0&limit=50&include_inactive=false` — paginated employee list. Limit is 1–100. Inactive employees are excluded by default.
- `GET /employees/{employee_id}` — retrieve an employee and skills; returns `404` if missing.
- `PATCH /employees/{employee_id}` — update supplied profile fields. Supplying `skills` replaces the skill list. Unique conflicts return `409`.
- `DELETE /employees/{employee_id}` — soft deactivate; returns the employee with `is_active=false`. This does not delete records.

Employee fields include `employee_number`, `first_name`, `last_name`, `email`, `job_title`, `department_id`, optional `hire_date`, and optional `skills`. The API does not return compensation or personal contact fields.

## Departments

- `GET /departments?include_inactive=false` — list active departments and active employee counts.
- `GET /departments/{department_id}` — retrieve one department and active employee count; returns `404` if missing.

## Dashboard

- `GET /dashboard/summary` — ADMIN, HR, and MANAGER only. Returns `total_employees` (all employee records), `active_employees`, `department_count` (active departments), active `distribution_by_department`, and up to five most recently created `recent_employees`.

## Directory filters and pagination

`GET /employees` keeps its existing list response and pagination parameters. Optional `search` matches employee first/last/full name, `department_id` filters to a department, and `is_active=true|false` selects a status. Without `is_active`, `include_inactive=false` keeps the existing active-only behavior. The response includes `X-Total-Count` for all rows matching the filters; browser CORS exposes this header to the frontend. Employee responses also include `department_name` in addition to the existing `department_id`.

## Validation and status codes

Pydantic validates request bodies and query bounds. Invalid input returns `422`; duplicate employee number/email/skill constraints return `409`; missing resources return `404`; successful create returns `201`, and successful reads/updates/deactivation return `200`.
