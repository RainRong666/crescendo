# Deployment

This project is deployed as **two pieces**:

- **Backend** (FastAPI + Postgres + Redis) on **Render** — needs a long-lived process to run multi-turn jobs to completion.
- **Frontend** (Vite/React) on **Vercel** — static SPA, talks to the backend over HTTPS.

That split exists because the crescendo job runs 5–10 turns × N models, each turn 5–30s, which is too long for Vercel's serverless function limits. Render gives you a real always-on process.

---

## 1. Deploy the backend on Render

You'll create **three services manually** in the Render dashboard, in this order:
Postgres → Key Value (Redis) → Web Service. Doing the data services first means
you can paste their connection strings into the web service on first create
instead of editing env vars later.

Push the repo to GitHub before starting.

### 1a. Create the Postgres database

1. Render dashboard → **New +** → **PostgreSQL**.
2. Fill in:
   - **Name**: `crescendo-db`
   - **Database**: `crescendo`
   - **User**: `crescendo`
   - **Region**: pick one (e.g. Oregon) — use the **same region** for all three services.
   - **PostgreSQL Version**: 16 (latest is fine)
   - **Plan**: Free (or Basic for real load)
3. Click **Create Database**.
4. Once it's "Available", open the service → **Info** tab and copy the **Internal Database URL**. It looks like:
   `postgres://crescendo:****@dpg-xxx-a.oregon-postgres.render.com/crescendo`
   Use the **Internal** URL, not External — it stays inside Render's network and doesn't count against egress.

> The app normalizes the `postgres://` prefix to the async asyncpg DSN automatically in [database.py:`_normalize_dsn`](backend/app/db/database.py) — paste the URL as-is.

### 1b. Create the Redis (Key Value) instance

1. **New +** → **Key Value** (Render's Redis-compatible service).
2. Fill in:
   - **Name**: `crescendo-redis`
   - **Region**: same as the Postgres service.
   - **Plan**: Free
   - **Maxmemory Policy**: `allkeys-lru` (default is fine).
3. Click **Create Key Value**.
4. Open the service → **Info** tab and copy the **Internal Redis URL**. Looks like:
   `redis://red-xxx:6379`

### 1c. Create the web service (FastAPI backend)

1. **New +** → **Web Service** → connect this GitHub repo.
2. Fill in:
   - **Name**: `crescendo-api`
   - **Region**: same as Postgres + Redis.
   - **Branch**: `main`
   - **Root Directory**: `backend`
   - **Runtime**: Python 3
   - **Build Command**: `pip install --upgrade pip && pip install -r requirements.txt`
   - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT --workers 1`
   - **Instance Type**: Free for testing, **Starter ($7/mo)** to avoid 15-min idle sleeps.
   - **Health Check Path**: `/health`
   - **Auto-Deploy**: On
3. **Environment Variables** — click **Advanced → Add Environment Variable** for each:

   | Key | Value |
   | --- | --- |
   | `PYTHON_VERSION` | `3.11.9` |
   | `DATABASE_URL` | The Internal Database URL you copied in step 1a |
   | `REDIS_URL` | The Internal Redis URL you copied in step 1b |
   | `USE_MEMORY_STORE` | `false` |
   | `TRANSFORMATION_PROVIDER` | `gemini` |
   | `MODEL_PROVIDER` | `huggingface` |
   | `GOOGLE_API_KEY` | Your Gemini API key |
   | `HUGGINGFACE_API_KEY` | Your HF token (must have access to the models in [config.py](backend/app/config.py)) |
   | `API_KEY` | A long random string — required on every `/api/v1/*` request (`X-API-Key` header). Generate with `openssl rand -hex 32`. |
   | `ALLOWED_ORIGINS` | Initially `["http://localhost:5173"]`. After Vercel is set up, append your Vercel URL — see step 2d. |
   | `ALLOWED_ORIGIN_REGEX` | `^https://.*\.vercel\.app$` (lets Vercel preview deployments work) |

4. Click **Create Web Service**. First build takes ~3–5 min.

### 1d. Verify

Once the service shows "Live", hit the health endpoint:

```bash
curl https://crescendo-api.onrender.com/health
```

Expected:

```json
{
  "status": "healthy",
  "redis": "connected",
  "redis_client": "LocalRedisClient",
  "database": "connected",
  ...
}
```

Tables are created automatically on first startup by [init_db()](backend/app/db/database.py).

Common first-deploy failures:

- **`status: degraded`, `database: disconnected`** — `DATABASE_URL` is missing or wrong region. Internal URLs only resolve inside Render's network and only between services in the same region.
- **`redis: disconnected`** — same: check `REDIS_URL` and region.
- **Service fails to boot with "Redis connection failed at startup"** — this is intentional: the app refuses to silently use an in-memory dict in production. Verify `REDIS_URL`, or set `USE_MEMORY_STORE=true` to opt into the dict (only for local dev — state is per-process and lost on restart).
- **CORS errors from the frontend** — `ALLOWED_ORIGINS` must include the production Vercel URL exactly (scheme + host, no path).

### 1e. Notes / gotchas

- **Free plan cold start.** Render's free web service sleeps after 15 min of inactivity; first request after sleep takes ~30s. Starter plan removes this.
- **One worker.** `--workers 1` keeps `BackgroundTasks` in the same process that received the request. If you scale beyond one instance, move execution to a Render **Background Worker** service and enqueue via Redis/Postgres.
- **Updating env vars.** Render restarts the web service after any env change — expect 30–60s of downtime per save. Edit all vars in one go and click Save Changes once.

---

## 2. Deploy the frontend on Vercel

### 2a. Import the project

1. In Vercel → **Add New… → Project** → import this repo.
2. **Root Directory**: set to `frontend`.
3. **Framework Preset**: Vite (auto-detected).
4. **Build Command** / **Output Directory**: leave defaults (`npm run build` / `dist`).

The [vercel.json](vercel.json) at the repo root tells Vercel to build from `frontend/` and serve `frontend/dist`, with an SPA rewrite so deep links resolve.

### 2b. Set environment variables

In **Project Settings → Environment Variables**, add for all envs (Production + Preview + Development):

| Key | Value |
| --- | --- |
| `VITE_API_BASE_URL` | `https://crescendo-api.onrender.com` (your Render service URL — no trailing `/api/v1`, the client appends it) |
| `VITE_API_KEY` | The same value you set as `API_KEY` on Render |

Trigger a redeploy after saving (Vite needs to rebuild — these are build-time env vars).

### 2c. Verify

1. Open your Vercel URL.
2. Submit an objective with at least one model selected.
3. Watch the network tab — calls should go to `https://crescendo-api.onrender.com/api/v1/crescendo/execute` with header `X-API-Key: …`.
4. Backend logs (Render → Logs) should show plan generation, then per-step HF calls.

### 2d. Connecting the two sides — checklist

- [ ] Render `ALLOWED_ORIGINS` contains the production Vercel URL.
- [ ] Render `ALLOWED_ORIGIN_REGEX` is `^https://.*\.vercel\.app$` (so Vercel previews work).
- [ ] Vercel `VITE_API_BASE_URL` is the Render URL (no trailing slash, no `/api/v1`).
- [ ] `API_KEY` on Render === `VITE_API_KEY` on Vercel.

---

## 3. Local development

Backend:

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Fill in GOOGLE_API_KEY, HUGGINGFACE_API_KEY. Leave API_KEY blank for no auth.
# Leave DATABASE_URL / REDIS_URL blank and set USE_MEMORY_STORE=true to skip
# Postgres + Redis locally.
uvicorn app.main:app --reload --port 8000
```

Frontend:

```bash
cd frontend
npm install
cp .env.example .env
# Set VITE_API_BASE_URL=http://localhost:8000
npm run dev
```

When `API_KEY` is unset on the backend, the auth middleware is bypassed entirely — convenient for local dev.

---

## 4. Operational notes

- **Schema migrations.** Right now [init_db()](backend/app/db/database.py) calls `metadata.create_all` on startup — fine for the current schema, but as soon as you change a column add Alembic.
- **Job retention.** Redis TTL is 24h (cache only). Postgres is durable; rows live until you delete them. If you want to expire old jobs, add a periodic job (Render Cron) that `DELETE FROM crescendo_jobs WHERE completed_at < now() - interval '30 days'`.
- **Rate limiting.** API-key auth is in place. If you expect public abuse, layer SlowAPI or put Cloudflare in front of the Render URL.
- **Scaling.** A single Render web instance handles modest load. For real concurrency: move execution out of `BackgroundTasks` into a Render Worker (separate service type) and have the web service enqueue jobs into Postgres or Redis Streams. The executor code in [crescendo_execution.py](backend/app/services/crescendo_execution.py) is already isolated enough to be called from either context.
