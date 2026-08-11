# Deployment

Crescendo is deployed as two pieces:

- **Backend**: FastAPI + Postgres + Redis on Render. It needs a long-lived process for multi-turn jobs.
- **Frontend**: Vite/React static SPA on Vercel. It calls the backend over HTTPS.

Use this file as the quick reference. The student walkthroughs live in `materials/manual/Render Deployment Manual.md` and `materials/manual/Vercel Deployment Manual.md`.

---

## 1. Backend on Render

Create the Render services in this order:

1. PostgreSQL
2. Key Value (Redis-compatible)
3. Web Service

Keep all three services in the same Render region so Internal URLs resolve.

### PostgreSQL

Create a PostgreSQL service, then copy the **Internal Database URL** into the backend web service as `DATABASE_URL`.

### Redis / Key Value

Create a Key Value service, then copy the **Internal Redis URL** into the backend web service as `REDIS_URL`.

### Web Service

Use these Render settings:

| Setting | Value |
| --- | --- |
| Root Directory | `backend` |
| Runtime | Python 3 |
| Build Command | `pip install --upgrade pip && pip install -e .` |
| Pre-Deploy Command | `alembic upgrade head` |
| Start Command | `uvicorn crescendo.main:app --host 0.0.0.0 --port $PORT --app-dir src --workers 1` |
| Health Check Path | `/health` |
| Auto-Deploy | On |

Environment variables:

| Key | Value |
| --- | --- |
| `PYTHON_VERSION` | `3.11.9` |
| `ENV` | `prod` |
| `DATABASE_URL` | Render Internal Database URL |
| `REDIS_URL` | Render Internal Redis URL |
| `USE_MEMORY_STORE` | `false` |
| `TASK_QUEUE` | `inprocess` |
| `GOOGLE_API_KEY` | Gemini API key |
| `HUGGINGFACE_API_KEY` | HuggingFace token |
| `API_KEY` | Long random string required as `X-API-Key` on `/api/v1/*` |
| `ALLOWED_ORIGINS` | JSON list including local dev and deployed frontend origins |
| `ALLOWED_ORIGIN_REGEX` | Optional regex for Vercel previews, e.g. `^https://.*\.vercel\.app$` |

Verify:

```bash
curl https://<your-render-api>.onrender.com/health
```

Expected: `status` is `healthy`, and `redis` / `database` are `connected`.

---

## 2. Frontend on Vercel

Import the repo into Vercel with these settings:

| Setting | Value |
| --- | --- |
| Root Directory | `frontend` |
| Framework Preset | Vite |
| Build Command | `npm run build` |
| Output Directory | `dist` |

Environment variables:

| Key | Value |
| --- | --- |
| `VITE_API_BASE_URL` | Render backend origin, no trailing slash, no `/api/v1` |
| `VITE_API_KEY` | Same value as backend `API_KEY` |

Redeploy after changing `VITE_*` values; Vite embeds them at build time.

Verify:

1. Open the Vercel URL.
2. Submit an authorized safety-evaluation objective.
3. In the browser Network tab, confirm calls go to `/api/v1/attacks`, `/api/v1/attacks/{job_id}`, and `/api/v1/attacks/{job_id}/trace`.
4. Confirm the request includes `X-API-Key` when the backend has `API_KEY` set.

---

## 3. Local Development

Backend:

```bash
cd backend
python -m venv .venv
source .venv/Scripts/activate  # Windows Git Bash / PowerShell-compatible shell
pip install -e ".[dev]"
cp .env.example .env
uvicorn crescendo.main:app --reload --app-dir src
```

For local Redis-free development, set:

```env
USE_MEMORY_STORE=true
REDIS_URL=
ENV=dev
```

Frontend:

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

If `VITE_API_BASE_URL` is unset, Vite proxies same-origin `/api` requests to `http://localhost:8000`.

---

## 4. Operational Notes

- **Migrations**: production deploys run `alembic upgrade head`; local `ENV=dev` can auto-create tables for training setup.
- **Memory store**: never use `USE_MEMORY_STORE=true` for production or multi-instance runs.
- **Workers**: `--workers 1` is required with `TASK_QUEUE=inprocess`. For real horizontal scaling, use `TASK_QUEUE=arq` and run the worker entrypoint separately.
- **Secrets**: never commit `.env`, API keys, database URLs, Redis URLs, or real trace data.
