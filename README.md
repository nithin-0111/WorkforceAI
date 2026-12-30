# WorkforceAI

WorkforceAI is a workforce management application. The current foundation includes a Next.js frontend, a FastAPI backend, PostgreSQL-backed employee/department APIs, and cookie-based authentication with role authorization. Attendance, leave workflows, and AI functionality are not implemented yet.

## Prerequisites

- Node.js 20.9 or newer and npm
- Python 3.11 or newer

## Local setup

1. Copy `.env.example` to `.env` and set a local `POSTGRES_PASSWORD`.
2. Copy `backend/.env.example` to `backend/.env`; use the same `POSTGRES_DB`, `POSTGRES_USER`, and `POSTGRES_PASSWORD` values as the root `.env`. Replace `JWT_SECRET` with a random secret of at least 32 characters (for example, generate one with `python -c "import secrets; print(secrets.token_urlsafe(48))"`). Keep `AUTH_COOKIE_SECURE=false` only for local HTTP development; use `true` in production.
3. Copy `frontend/.env.example` to `frontend/.env.local`.
4. Start PostgreSQL (Docker Desktop with Compose v2 required):

   ```powershell
   docker compose up -d db
   ```

5. Install backend dependencies, apply the schema migration, and seed fictional data:

   ```powershell
   cd backend
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -e ".[test]"
   python -m alembic upgrade head
   python -m scripts.seed_data
   python -m scripts.create_user --email admin@company.example.com --role ADMIN
   ```

   The user command prompts for a password without placing it in shell history. Use `--role EMPLOYEE --employee-id <id>` to link an employee account to an existing employee record.

6. Start the backend in another terminal:

   ```powershell
   cd backend
   .\.venv\Scripts\Activate.ps1
   python -m uvicorn app.main:app --reload
   ```

7. Start the frontend:

   ```powershell
   cd frontend
   npm.cmd install
   npm.cmd run dev
   ```

The frontend is served at `http://localhost:3000`. The API health endpoint is `http://localhost:8000/api/v1/health`; interactive API docs are available at `http://localhost:8000/docs`.

After signing in, the protected workspace provides the workforce overview at `/`, employee search/filter/pagination at `/employees`, employee profiles at `/employees/{id}`, department counts at `/departments`, and department employee lists at `/departments/{id}`. Dashboard counts and lists are read from the authenticated backend APIs.

The backend reads environment variables from `backend/.env` or the process environment. Next.js reads `frontend/.env.local`. `.env.example` files contain local setup placeholders; replace the database password before starting Compose.

Authentication uses a short-lived JWT in an HTTP-only cookie. The frontend never writes tokens to Web Storage. Configure the frontend and API on the same site so the configured `SameSite=Lax` cookie can be sent with credentialed API requests. The API validates roles and a signed CSRF header/cookie pair for writes.

The database container uses the persistent `workforceai_postgres_data` volume. Stop it with `docker compose down`; use `docker compose down -v` only when you intend to delete the local database volume and its data.

Run backend tests (they use an isolated in-memory SQLite database and do not need Docker):

```powershell
cd backend
python -m pytest
```

## Project layout

```text
backend/   FastAPI application and Python package metadata
frontend/  Next.js App Router application
docs/      Architecture, decisions, API, and progress documentation
```

## Documentation

- [Architecture](docs/architecture.md)
- [Database design](docs/database-design.md)
- [Technology decisions](docs/tech-stack-decisions.md)
- [API documentation](docs/api-documentation.md)
- [AI workflow](docs/ai-workflow.md)
- [Development progress](docs/development-progress.md)
- [Learning log](docs/learning-log.md)
