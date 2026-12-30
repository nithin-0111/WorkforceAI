# Architecture

## Current foundation (Milestone 1)

WorkforceAI uses a modular monolith. The Next.js App Router frontend lives in `frontend/`; the FastAPI application lives in `backend/`. The browser and frontend communicate with the backend over HTTP using the configured API base URL. The backend owns business logic and will own data access in later milestones.

The backend currently contains configuration and a versioned health route only. No database, authentication, employee operations, or AI code is present. Future modules should keep routes, services, schemas, repositories, and AI tools in separate packages as they are approved and implemented.

## Request flow

```text
Browser -> Next.js frontend -> FastAPI /api/v1 routes -> (future service/repository modules)
```

The LLM, when added in its approved milestone, must call allowlisted backend tools; it must not connect to the database or execute arbitrary SQL.
