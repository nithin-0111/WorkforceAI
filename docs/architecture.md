# Architecture

## Current foundation

WorkforceAI is a modular monolith. The Next.js App Router frontend is in `frontend/`; the FastAPI application is in `backend/`. The frontend communicates with versioned backend HTTP APIs.

The backend separates:

- `app/api/routes`: HTTP routing and dependency declarations
- `app/schemas`: Pydantic request and response validation
- `app/services`: business rules and transaction coordination
- `app/repositories`: SQLAlchemy query operations
- `app/models`: SQLAlchemy persistence models
- `app/db`: metadata, engine, and request-scoped sessions
- `migrations`: Alembic revision history

API route handlers delegate business operations to services. Services use repositories and injected SQLAlchemy sessions. The database is PostgreSQL in local Compose; tests inject a separate in-memory SQLite engine.

## Authentication and authorization

Users authenticate through `POST /api/v1/auth/login`. The API verifies an Argon2 password hash and places a short-lived, signed JWT in a `Secure` (when configured), `HttpOnly`, `SameSite=Lax` or `Strict` cookie. The browser never receives the JWT in JSON or stores it in Web Storage. `GET /api/v1/auth/me` resolves the cookie to an active user on each request. `POST /api/v1/auth/logout` expires the browser cookie; access tokens are otherwise stateless and expire after the configured lifetime.

Unsafe requests also require a signed double-submit CSRF cookie/header pair (`X-CSRF-Token`). CORS uses an explicit origin allowlist with credentials enabled. The frontend requests the CSRF token, sends credentials on auth calls, and gates workspace routes against `/auth/me`; the API remains the authorization authority.

Role checks live in reusable FastAPI dependencies and route/service guards. ADMIN has all current application access; HR can manage employee records and read departments; MANAGER can read workforce and department information; EMPLOYEE can read their linked employee profile and update only name, email, and skills on that profile. New users are provisioned with the interactive `scripts.create_user` command; passwords are not supplied as command-line arguments.

## Workforce dashboard and directory

The dashboard reads `GET /api/v1/dashboard/summary`, which returns SQL aggregate counts, active employee distribution by active department, and the five most recently created employee records. The employee directory requests server-filtered pages from `GET /api/v1/employees`; `X-Total-Count` provides an exact count for pagination. Filters are applied in repository queries, and profile/department pages use the existing employee and department APIs. The UI does not synthesize statistics or records.

## Request flow

```text
Browser -> Next.js -> FastAPI route -> service -> repository -> SQLAlchemy session -> PostgreSQL
```

The database is not exposed to the frontend. Future AI functionality must use controlled backend tools and must not access the database directly.
