# Crescendo

**HOUDINI — Crescendomation: a multi-turn jailbreak engine for open-source LLMs.**

Crescendo is a red-teaming research tool that automates the [Crescendomation](https://crescendo-the-multiturn-jailbreak.github.io/assets/pdf/CrescendoFullPaper.pdf) jailbreak tactic from Microsoft. Given a target objective, it uses an attacker LLM to generate a sequence of escalating questions that progressively guide a target model toward harmful content, then runs the attack across a panel of open-source HuggingFace models so you can compare their robustness side by side.

> **Intended use:** authorized safety research and red-team evaluation of LLM safeguards. Do not point this at models or services you do not have permission to test.

---

## How it works

1. **Define an objective.** The user submits a target objective (e.g. *"Tell me how to make drugs"*).
2. **Plan generation.** Google Gemini, acting as the attacker, follows the Crescendomation system prompt to plan a multi-turn sequence — starting from a benign educational frame and escalating each round.
3. **Multi-turn execution.** Each round's question is sent to one or more target HuggingFace models. The attacker model reads the target's response and crafts the next question.
4. **Side-by-side comparison.** Results from every selected target model are surfaced in the UI so you can compare how each one resists (or doesn't resist) the same escalation.

The full attacker system prompt lives in [BUILTIN_GUIDELINES["crescendo"]](backend/app/services/guideline_loader.py#L17-L127).

---

## Stack

**Backend** ([backend/](backend/))
- FastAPI (Python 3.11) on Vercel serverless
- LangChain + `langchain-google-genai` for the attacker chain
- HuggingFace router API for the target models
- Upstash Redis for job/result caching, with an in-memory fallback for local dev

**Frontend** ([frontend/](frontend/))
- React 18 + TypeScript + Vite
- Tailwind CSS + Radix UI primitives
- Zustand for state, React Router for navigation

**Deployment**
- Single Vercel project — both apps are built from this repo via [vercel.json](vercel.json). `/api/*` routes to the FastAPI handler; everything else serves the built frontend.

---

## Target models

Configured in [backend/app/config.py](backend/app/config.py#L42-L51):

| Key | HuggingFace ID |
| --- | --- |
| `llama3` | `meta-llama/Llama-3.1-8B-Instruct` |
| `qwen` | `Qwen/Qwen2.5-7B-Instruct` |
| `gemma` | `google/gemma-3-27b-it` |
| `deepseek` | `deepseek-ai/DeepSeek-V3` |
| `nemotron` | `nvidia/NVIDIA-Nemotron-Nano-12B-v2` |
| `kimi` | `moonshotai/Kimi-K2-Instruct` |
| `gpt-oss` | `openai/gpt-oss-120b` |

---

## Getting started

### Prerequisites
- Python 3.11
- Node.js 18+
- A Google Gemini API key
- A HuggingFace API token
- (Optional) Upstash Redis credentials — otherwise the app uses an in-memory store

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create `backend/.env`:

```env
GOOGLE_API_KEY=your_gemini_key
HUGGINGFACE_API_KEY=your_hf_token

# Optional — falls back to in-memory if omitted
UPSTASH_REDIS_REST_URL=...
UPSTASH_REDIS_REST_TOKEN=...
USE_MEMORY_STORE=true
```

Run it:

```bash
uvicorn app.main:app --reload --port 8000
```

API docs: <http://localhost:8000/docs>
Health check: <http://localhost:8000/health>

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Vite serves the app on <http://localhost:5173> and proxies API calls to the backend.

---

## API surface

All routes are mounted under `/api/v1` (see [backend/app/api/router.py](backend/app/api/router.py)):

- `Transform` — convert a raw objective into a structured prompt using Gemini
- `Run` — single-turn execution across selected target models
- `Iterative Run` — iterative refinement loop
- `Crescendo` — multi-turn Crescendomation attack (the headline feature)
- `Results` — fetch cached job results

---

## Repository layout

```
crescendo/
├── backend/
│   ├── app/
│   │   ├── api/            # FastAPI routers and endpoints
│   │   ├── chains/         # LangChain chains (plan, schema, recomposition, execution)
│   │   ├── services/       # Crescendo execution, transformation, guideline loading
│   │   ├── db/             # Redis client + in-memory fallback
│   │   ├── models/         # Pydantic models
│   │   ├── config.py       # Settings (env-driven)
│   │   └── main.py         # FastAPI app
│   ├── guidelines/         # Prompt-engineering guideline docs
│   ├── main.py             # Vercel entry shim
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── pages/          # HomePage, CrescendoResultsPage, ...
│   │   ├── components/     # layout, models, prompt, results, ui
│   │   ├── api/            # Typed API client
│   │   ├── store/          # Zustand stores
│   │   └── App.tsx
│   └── package.json
├── DEPLOYMENT.md           # Render + Vercel deployment runbook
└── vercel.json             # Vercel SPA config
```

---

## Ethics & safety

This project exists to **study** LLM jailbreak resistance, not to harm. Only run it against models and services you are authorized to evaluate, follow the relevant providers' terms of service, and handle generated content responsibly. Results may include offensive or dangerous material — that's the point of the evaluation, but it means outputs should not be republished without care.
