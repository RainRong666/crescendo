# Crescendo Frontend

React + Vite + TypeScript UI for the rewritten Crescendo backend (`/api/v1`).
Multi-turn crescendo jailbreak evaluation against open-source LLMs.

## Stack

- React 18 + React Router 6
- Vite 5 + TypeScript (strict)
- Tailwind CSS (terminal "red hacker" theme)
- Zustand (form/submission state)
- Axios (API client)
- Radix UI + lucide/heroicons + motion

## Architecture

```
src/
  api/                 # wire contract + axios client
    types.ts           #   DTOs mirroring the FastAPI schemas (lowercase enums)
    http.ts            #   axios instance + error normalization
    attacks.ts         #   submitAttack / getAttack / getAttackTrace / getModels
  features/attack/
    useAttackStore.ts  # lean zustand store: form + submit only
    useAttackPolling.ts# hook: bounded-backoff polling of GET /attacks/{id}
  components/
    attack/AttackComposer.tsx  # objective input + model multiselect + advanced options
    results/                   # verdict.ts (shared styling), MetricsBar, ModelRunCard, TurnTimeline
    layout/Layout.tsx
    ui/                        # shadcn-style primitives (button, textarea, dropdown-menu)
  pages/
    HomePage.tsx       # compose + launch
    ResultsPage.tsx    # poll job, per-model cards, expandable per-turn trace
    TracePage.tsx      # durable audit snapshot (/trace) with JSON export
```

State is intentionally split: the store only owns the submission form, while
result reads live in the `useAttackPolling` hook. This avoids the monolithic
"god store" of the previous version.

## Backend contract

- `POST /api/v1/attacks` `{ objective, models[], strategy, temperature, max_turns, seed? }`
- `GET /api/v1/attacks/{id}` -> live job projection (polled)
- `GET /api/v1/attacks/{id}/trace` -> durable Postgres snapshot
- `GET /api/v1/models`
- Auth: `X-API-Key` header (only when the backend sets `API_KEY`)

## Setup

```bash
cp .env.example .env   # set VITE_API_BASE_URL / VITE_API_KEY
npm install
npm run dev            # http://localhost:5173 (proxies /api -> :8000)
```

### Environment

| Variable             | Description                                                    |
| -------------------- | -------------------------------------------------------------- |
| `VITE_API_BASE_URL`  | Backend origin (no trailing slash, no `/api/v1`). Optional.    |
| `VITE_API_KEY`       | Must match backend `API_KEY`; sent as `X-API-Key`. Optional.   |

If `VITE_API_BASE_URL` is unset, requests go to the same-origin `/api/v1`
(works behind the Vite dev proxy or a bundled deploy).

## Scripts

- `npm run dev` - dev server
- `npm run build` - typecheck + production build
- `npm run lint` - eslint
- `npm run preview` - preview the production build
