# krish-ai

Monorepo scaffold for Demand Intelligence + Market Action Platform.

## Structure

- `backend/` - FastAPI backend, service layers, engines, tasks, integrations, and tests.
- `frontend/` - React + TypeScript frontend with feature-based architecture.
- `mysql/` - Database initialization, migrations, and seed assets.
- `infra/` - Docker, Nginx, monitoring, and deployment scripts.
- `docs/` - Architecture, API, DB, and product documentation.
- `data/` - Sample data and fixtures.

## Run locally

1. Start the stack:

```bash
docker compose up --build
```

2. Backend API:

- `http://localhost:8000/`
- `http://localhost:8000/api/v1/auth/login`
- `http://localhost:8000/api/v1/dashboard/summary`
- `http://localhost:8000/api/v1/demand/region/{region_id}`
- `http://localhost:8000/api/v1/gaps`
- `http://localhost:8000/api/v1/insights`
- `http://localhost:8000/api/v1/actions`

3. Frontend UI:

- `http://localhost:5173`

## Notes

- Database schema design is not finalized yet.
- This scaffold is ready for building the production-level architecture you described.
- The backend is built with FastAPI, SQLAlchemy, and MySQL.
- The frontend is built with Vite, React, TypeScript, and React Router.
