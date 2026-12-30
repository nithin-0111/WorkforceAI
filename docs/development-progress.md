# Development progress

## Current milestone

Milestone 2 — Database and Backend. Implementation and automated API/database tests are complete. PostgreSQL runtime setup, real migration application, and seeding against PostgreSQL are pending because Docker is not installed or available on PATH in the current environment.

## Completed

- Added Docker Compose PostgreSQL 16 service with required environment interpolation, health check, and persistent named volume.
- Added environment-based database settings, SQLAlchemy session dependency, and PostgreSQL Psycopg driver.
- Added Department, Employee, and EmployeeSkill SQLAlchemy models and initial Alembic migration.
- Added Pydantic schemas, repository/service layers, employee CRUD/deactivation routes, and department retrieval routes.
- Added idempotent seed script for 5 departments and 40 fictional employees with 80 skills.
- Added isolated SQLite-backed API/database tests.
- Updated README and architecture, database design, and API documentation.

## Files created or modified

- Root: `.env.example`, `docker-compose.yml`, `README.md`
- Backend config: `backend/.env.example`, `backend/pyproject.toml`, `backend/alembic.ini`
- Backend application: `backend/app/main.py`, `backend/app/core/config.py`, `backend/app/db/*`, `backend/app/models/*`, `backend/app/schemas/*`, `backend/app/repositories/*`, `backend/app/services/*`, `backend/app/api/routes/departments.py`, `backend/app/api/routes/employees.py`
- Migrations and seed: `backend/migrations/env.py`, `backend/migrations/script.py.mako`, `backend/migrations/versions/0001_initial_schema.py`, `backend/scripts/seed_data.py`
- Tests: `backend/tests/conftest.py`, `backend/tests/test_employees_api.py`
- Docs: `docs/architecture.md`, `docs/database-design.md`, `docs/api-documentation.md`, `docs/development-progress.md`

## Checks and known issues

- Installed backend editable package and dependencies: SQLAlchemy, Alembic, Psycopg binary, Pydantic Settings, email-validator, and pytest extras.
- `python -m pytest -q -p no:cacheprovider`: 7 tests pass using in-memory SQLite.
- Alembic offline SQL rendering passed for PostgreSQL dialect and initial migration.
- Docker Compose YAML parsing passed; its PostgreSQL service references the persistent named volume.
- Docker is not available in this environment. The PostgreSQL container was not started; no live PostgreSQL migration or database seed run was possible.
- The environment blocks ordinary test temporary-file/socket setup; the passing test command required permission to use local test sockets and temp files.

## Database tables

`departments`, `employees`, and `employee_skills`, with unique constraints, foreign keys, check constraint, and lookup indexes defined by revision `0001_initial_schema`.

## Exact next steps

1. Install/start Docker Desktop with Compose v2.
2. Copy `.env.example` to `.env`, set a local password, and copy `backend/.env.example` to `backend/.env` with matching database values.
3. From the repository root run `docker compose up -d db`.
4. From `backend/` run `python -m alembic upgrade head` and `python -m scripts.seed_data`.
5. Start FastAPI and verify `/api/v1/health`, `/api/v1/departments`, and employee CRUD against PostgreSQL.
6. Stop at Milestone 2; do not implement authentication or later milestones without approval.
