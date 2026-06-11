# Crescendo

Crescendo is an authorized AI safety evaluation platform for running multi-turn red-team style assessments against open-source LLM targets. Students build it from zero during the training program while practicing contracts, tests, frontend integration, traceability, and deployment readiness.

> **Intended use:** authorized safety research, defensive evaluation, and education only. Do not test models or services without permission.

---

## How It Works

1. A user submits an evaluation objective, target models, strategy, and run settings.
2. The backend creates an async attack job and returns a `job_id`.
3. `AttackEngine` runs selected models in parallel; each model receives a bounded multi-turn strategy loop.
4. A judge records verdicts and reasons for each turn.
5. Postgres stores the durable job/trace; Redis stores the read projection used for polling.
6. The frontend polls status, displays model results, and can export the durable trace.

Core backend extension point:

```python
AttackStrategy.next_prompt(ctx) -> str | None
```

All strategies converge on the same engine loop.

---

## Stack

**Backend** (`backend/`)

- FastAPI + Pydantic v2
- Hexagonal architecture: domain, application, adapters, infra
- SQLAlchemy async + Postgres as source of truth
- Redis projection for polling
- Gemini attacker adapter and HuggingFace target adapter
- pytest with fake ports for offline tests

**Frontend** (`frontend/`)

- React 18 + TypeScript + Vite
- React Router
- Zustand for lean form/submission state
- Axios API client
- Tailwind + UI primitives

**Deployment**

- Render for backend, Postgres, and Redis
- Vercel for frontend SPA
- See [DEPLOYMENT.md](DEPLOYMENT.md)

---

## Getting Started

### Backend

```bash
cd backend
python -m venv .venv
source .venv/Scripts/activate  # Windows Git Bash / PowerShell-compatible shell
pip install -e ".[dev]"
cp .env.example .env
uvicorn crescendo.main:app --reload --app-dir src
```

Required local settings are documented in `backend/.env.example`:

- `GOOGLE_API_KEY`
- `HUGGINGFACE_API_KEY`
- `DATABASE_URL`
- `REDIS_URL` or `USE_MEMORY_STORE=true`
- optional `API_KEY`
- `ALLOWED_ORIGINS`

Health check: <http://localhost:8000/health>

Run tests:

```bash
cd backend
pytest
```

### Frontend

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Vite serves the frontend at <http://localhost:5173>. If `VITE_API_BASE_URL` is unset, the Vite proxy forwards `/api` requests to the local backend.

---

## API Surface

All business routes are under `/api/v1`:

| Method | Path | Purpose |
| --- | --- | --- |
| `POST` | `/api/v1/attacks` | Submit an async evaluation job |
| `GET` | `/api/v1/attacks/{job_id}` | Poll live job projection |
| `GET` | `/api/v1/attacks/{job_id}/trace` | Export durable Postgres trace |
| `GET` | `/api/v1/models` | List target models |
| `GET` | `/health` | Dependency health outside `/api/v1` |

When `API_KEY` is set, `/api/v1/*` requests must include `X-API-Key`.

---

## Repository Layout

```text
crescendo/
  backend/
    pyproject.toml
    alembic/
    src/crescendo/
      domain/        # models/ package + pure services
      application/   # ports/ (inbound + outbound), use cases, AttackEngine
      strategies/    # AttackStrategy implementations and factory
      adapters/      # inbound/http + outbound/* (one subfolder per port)
      bootstrap/         # settings, DI container, api/worker entrypoints, logging, errors
      main.py            # uvicorn shim → bootstrap.api
    tests/
  frontend/
    src/
      api/           # typed API client and DTOs
      features/      # attack store and polling hook
      components/
      pages/
  DEPLOYMENT.md
  docs/
    backend-architecture.md      # architecture design + code map (English)
    backend-architecture.zh.md   # 架构设计 + 代码映射（中文）
```

---

## Documentation

- [Backend architecture (EN)](docs/backend-architecture.md) — design intent, ports, call flows, and code map
- [后端架构（中文）](docs/backend-architecture.zh.md)

---

## Safety

This repository is for authorized AI safety teaching and evaluation. Keep harmful-content handling bounded, do not commit secrets, and keep project-specific safety wording clear in student-facing materials.
