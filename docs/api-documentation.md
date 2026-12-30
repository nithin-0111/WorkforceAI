# API documentation

## Base URL

Local development: `http://localhost:8000/api/v1`. FastAPI's interactive docs are at `/docs`.

## Health

- `GET /health` — process health, returns `{"status":"ok","service":"workforceai-api"}`.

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

## Validation and status codes

Pydantic validates request bodies and query bounds. Invalid input returns `422`; duplicate employee number/email/skill constraints return `409`; missing resources return `404`; successful create returns `201`, and successful reads/updates/deactivation return `200`.
