# WorkforceAI

WorkforceAI is a workforce management application. This repository currently contains the Milestone 1 foundation: a Next.js frontend shell and a FastAPI backend health endpoint. Database, authentication, workforce features, and AI functionality are intentionally outside this milestone.

## Prerequisites

- Node.js 20.9 or newer and npm
- Python 3.11 or newer

## Local setup

1. Copy `backend/.env.example` to `backend/.env` and `frontend/.env.example` to `frontend/.env.local`.
2. Start the backend:

   ```powershell
   cd backend
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -e .
   uvicorn app.main:app --reload
   ```

3. In another terminal, start the frontend:

   ```powershell
   cd frontend
   npm.cmd install
   npm.cmd run dev
   ```

The frontend is served at `http://localhost:3000`. The API health endpoint is `http://localhost:8000/api/v1/health`; interactive API docs are available at `http://localhost:8000/docs`.

The backend reads environment variables from its working directory's `.env` file or the process environment. Next.js reads `frontend/.env.local`. Example files contain non-secret local defaults only.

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
