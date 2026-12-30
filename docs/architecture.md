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

## Request flow

```text
Browser -> Next.js -> FastAPI route -> service -> repository -> SQLAlchemy session -> PostgreSQL
```

The database is not exposed to the frontend. Future AI functionality must use controlled backend tools and must not access the database directly.
