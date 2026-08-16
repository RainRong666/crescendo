# Crescendo Backend

Multi-turn Crescendo jailbreak evaluation backend. Hexagonal (ports and adapters) architecture: the domain layer has zero framework dependencies; Gemini, HuggingFace, Redis, Postgres, and FastAPI are all swappable adapters.

## Architecture

```
src/crescendo/
  domain/        # models/ package + pure domain services
  application/   # ports/ (inbound + outbound), use cases + AttackEngine
  strategies/    # AttackStrategy: gemini / template / reactive + fallback chain
  adapters/
    inbound/http       # FastAPI routes + DTOs + middleware
    outbound/
      attacker_llm/    # GeminiAttacker → AttackerLLMPort
      target_model/    # HuggingFaceTarget → TargetModelPort
      job_repository/  # CachedDurableJobRepository + Postgres + Redis + ORM
      judge/           # RegexJudge → JudgePort
      task_queue/      # InProcessQueue (default) / ArqQueue (standalone worker)
  bootstrap/     # config, container, api.py, worker.py, errors, logging
  main.py        # uvicorn shim → bootstrap.api
```

Core abstraction: `AttackStrategy.next_prompt(ctx) -> str | None`. See [`../docs/backend-architecture.md`](../docs/backend-architecture.md) for full architecture design and code map.

## API (prefix `/api/v1`)

| Method | Path | Description |
|--------|------|-------------|
| POST | `/attacks` | Submit attack: objective, models, strategy, temperature, max_turns, seed |
| GET | `/attacks/{id}` | Poll status and per-turn trace (reads Redis projection) |
| GET | `/attacks/{id}/trace` | Export persisted trace from Postgres |
| GET | `/models` | Available target models |
| GET | `/health` | Redis + Postgres health check |

## Local development

**Prerequisites:** Python 3.11+, local Postgres, local Redis.

```bash
cd crescendo/backend
python -m venv .venv && source .venv/Scripts/activate   # Windows Git Bash
pip install -e ".[dev]"
cp .env.example .env   # Set GOOGLE_API_KEY / HUGGINGFACE_API_KEY / DATABASE_URL / REDIS_URL

# Dev: tables are created automatically on startup when ENV=dev
uvicorn crescendo.main:app --reload --app-dir src
```

Without Redis locally, set `USE_MEMORY_STORE=true` (single process; state is lost on restart).

## Task runtime

- `TASK_QUEUE=inprocess` (default): runs inside the API process with asyncio; simplest setup.
- `TASK_QUEUE=arq`: uses a separate worker process; tasks survive restarts and support retry/scaling:

```bash
arq crescendo.bootstrap.worker.WorkerSettings   # or: arq worker.WorkerSettings (compat shim)
```

## Database migrations (production)

```bash
alembic upgrade head
```

With `ENV=dev`, startup runs `create_all` to create tables automatically. Use Alembic in production.

## Tests

```bash
pytest            # Domain/strategy/engine unit tests with fake adapters; no external services required
```

## Security and ethics

For authorized security research and red-team evaluation only. In production, set `API_KEY` and use real Redis and Postgres (do not enable `USE_MEMORY_STORE` in multi-instance deployments).
