# Technology stack decisions

## Milestone 1 choices

- **Frontend:** Next.js App Router, React, and TypeScript. The starter uses CSS and Tailwind's CSS import, with a small responsive shell and no component-library dependency yet.
- **Backend:** FastAPI with Pydantic settings and Uvicorn. Python package metadata is in `backend/pyproject.toml`.
- **Configuration:** environment variables; `.env` files are ignored and `.env.example` contains non-secret local defaults.
- **Architecture:** one repository and one backend application, with frontend/backend directories. No database or service infrastructure is introduced in this milestone.

## Deferred choices

PostgreSQL, SQLAlchemy, Alembic, JWT, shadcn/ui components, charts, OpenAI integration, embeddings, LangGraph, and MCP remain deferred until their roadmap milestones. Dependency versions are pinned in `frontend/package.json`; Python dependencies use bounded compatible ranges in `backend/pyproject.toml`.
