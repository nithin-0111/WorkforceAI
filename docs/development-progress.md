# Development progress

## Current milestone

Milestone 3A — Authentication and Authorization. Backend auth, RBAC, frontend sign-in/out, protected workspace route, migration, and tests are implemented. The additive migration was applied successfully to the configured PostgreSQL database.

## Completed

- Added `users` model with role constraint and optional one-to-one employee link.
- Added additive Alembic revision `0002_users_auth`; it creates only the users table and does not modify employee, department, skill, or seed records.
- Added Argon2 password hashing/verification, HS256 JWT issue/validation, configurable cookie settings, CSRF protection, and account provisioning CLI.
- Added login, current-user, CSRF bootstrap, and logout endpoints.
- Enforced role permissions on employee and department APIs; employee self-service is limited to their own profile fields.
- Added responsive frontend login, cookie credential handling, session loading/errors, protected workspace gate, and logout.
- Updated docs and setup instructions.

## Files created or modified

- Backend: `backend/pyproject.toml`, `backend/.env.example`, `backend/app/core/config.py`, `backend/app/core/security.py`, `backend/app/main.py`, `backend/app/api/dependencies.py`, `backend/app/api/routes/auth.py`, `backend/app/api/routes/employees.py`, `backend/app/api/routes/departments.py`, `backend/app/models/__init__.py`, `backend/app/models/employee.py`, `backend/app/models/user.py`, `backend/app/repositories/users.py`, `backend/app/services/auth.py`, `backend/app/schemas/auth.py`, `backend/migrations/versions/0002_users_auth.py`, `backend/scripts/create_user.py`, `backend/tests/conftest.py`, `backend/tests/test_auth.py`
- Frontend: `frontend/eslint.config.mjs`, `frontend/src/lib/auth.ts`, `frontend/src/components/auth-gate.tsx`, `frontend/src/components/login-form.tsx`, `frontend/src/app/login/page.tsx`, `frontend/src/app/(protected)/layout.tsx`, `frontend/src/app/(protected)/page.tsx`, `frontend/src/app/page.tsx` (removed), `frontend/src/app/globals.css`
- Docs: `README.md`, `docs/architecture.md`, `docs/database-design.md`, `docs/api-documentation.md`, `docs/development-progress.md`, `docs/learning-log.md`

## Checks

- Backend: 14 Pytest tests pass on SQLAlchemy 2.0.x with isolated in-memory SQLite.
- Frontend: `npm.cmd run lint` passes; `npm.cmd run build` completes successfully.
- Auth migration: offline PostgreSQL SQL rendering and live `alembic upgrade head` both succeeded. Alembic reported upgrade `0001_initial_schema -> 0002_users_auth`.
- Docker is not available in this environment; the configured PostgreSQL service was already reachable and used for the migration.

## Environment variables

Required additions to `backend/.env`: `JWT_SECRET` (at least 32 random characters). Auth behavior is configured with `ACCESS_TOKEN_EXPIRE_MINUTES`, `AUTH_COOKIE_NAME`, `AUTH_CSRF_COOKIE_NAME`, `AUTH_COOKIE_PATH`, `AUTH_COOKIE_SECURE`, and `AUTH_COOKIE_SAMESITE`. Use `AUTH_COOKIE_SECURE=true` in production and keep frontend/API origins same-site for SameSite cookies.

## Exact next steps

1. Add a generated `JWT_SECRET` and auth cookie settings to the local ignored `backend/.env`.
2. Confirm `python -m alembic current` reports `0002_users_auth` (the migration has already been applied to the configured database).
3. Provision an initial administrator with `python -m scripts.create_user --email admin@company.example.com --role ADMIN`; the command prompts for a password.
4. Start API/frontend and verify login, `/auth/me`, role access, and logout in the browser.
5. Stop after Milestone 3A; do not add attendance, leave, or AI features here.
