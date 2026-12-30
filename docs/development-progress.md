# Development progress

## Current milestone

Milestone 3B — Workforce Dashboard. Dashboard, employee directory/profile, and department views are implemented using authenticated backend data. No database schema migration or frontend dependency was required.

## Completed

- Added an aggregate dashboard API for total/active employees, active department count, active employee distribution, and recent employee additions.
- Extended employee listing with server-side name search, department and status filters, pagination totals via `X-Total-Count`, preserving its list response format.
- Added department name to employee responses for profile rendering without changing employee-role access to department list endpoints.
- Replaced the project shell landing content with a live workforce overview and role-aware personal profile view.
- Added employee directory, profile detail, department list, and department detail pages with loading, error, empty, filter, and pagination states.
- Added shared workspace navigation and table/status/loading components. No fake records or hardcoded metric values are used.

## Files created or modified

- Backend: `backend/app/api/routes/dashboard.py`, `backend/app/repositories/dashboard.py`, `backend/app/services/dashboard.py`, `backend/app/schemas/dashboard.py`, `backend/app/main.py`, `backend/app/api/routes/employees.py`, `backend/app/repositories/employees.py`, `backend/app/services/employees.py`, `backend/app/models/employee.py`, `backend/app/schemas/employee.py`, `backend/tests/test_auth.py`, `backend/tests/test_employees_api.py`
- Frontend: `frontend/src/lib/auth.ts`, `frontend/src/components/auth-gate.tsx`, `frontend/src/components/workspace-shell.tsx`, `frontend/src/components/workforce-ui.tsx`, `frontend/src/app/(protected)/page.tsx`, `frontend/src/app/(protected)/employees/page.tsx`, `frontend/src/app/(protected)/employees/[id]/page.tsx`, `frontend/src/app/(protected)/departments/page.tsx`, `frontend/src/app/(protected)/departments/[id]/page.tsx`, `frontend/src/app/globals.css`
- Docs: `README.md`, `docs/architecture.md`, `docs/api-documentation.md`, `docs/development-progress.md`, `docs/learning-log.md`

## Checks

- `python -m pytest -q -p no:cacheprovider`: 17 passed, including existing authentication/employee tests and new dashboard/filter tests.
- `npm.cmd run lint`: passed.
- `npm.cmd run build`: passed. Routes built: `/`, `/employees`, `/employees/[id]`, `/departments`, `/departments/[id]`, and `/login`.
- The database-backed API behavior was tested using isolated in-memory SQLite. Browser end-to-end interaction against the configured API was not run.

## Backend API changes

- Added `GET /api/v1/dashboard/summary`, restricted to ADMIN, HR, and MANAGER.
- Extended `GET /api/v1/employees` with `search`, `department_id`, and `is_active` query filters plus `X-Total-Count`.
- Added `department_name` to employee responses. Existing response bodies and routes remain available.

## Exact next steps

1. Start the backend and frontend using the local setup commands in `README.md`.
2. Sign in with an account provisioned through `scripts.create_user` and review dashboard counts against the database.
3. Verify employee search, department/status filters, pagination, profile details, and department employee lists in the browser.
4. Stop at Milestone 3B; do not add attendance, leave, or AI features here.
