# ExpenseIntel — Claude session handoff

A live progress tracker so any new Claude session can pick up cold without losing context. **Update this file as work progresses.** Last-updated dates and statuses below.

## Quick context

- **What this is:** Phase 1 demo of ExpenseIntel — an AI-powered receipt parser + expense-policy engine. FastAPI backend wraps Anthropic SDK; React/Vite frontend lets a user paste receipt text and see structured fields + policy flags.
- **Why it exists right now:** Job-interview demo for Tenzing PE / Webexpenses. Speed matters — get a clean public URL working end-to-end.
- **Repo:** https://github.com/mrussum/ExpenseIntel.git (branch: `main`)
- **Local path:** `C:\Users\Michael\Documents\expenseintel`
- **Owner:** Michael Russum (matdavcam@gmail.com)

## Architecture

```
┌─────────────────────┐         ┌──────────────────────────┐         ┌─────────────────┐
│  Vercel             │         │  Fly.io (region: lhr)    │         │  Anthropic API  │
│  Vite/React static  │ ──API── │  FastAPI / Uvicorn :8000 │ ──────▶ │  Claude Sonnet  │
│  VITE_API_URL → Fly │         │  /api/analyse · /policy  │         └─────────────────┘
└─────────────────────┘         │  /api/health             │
                                │  Secret: ANTHROPIC_API_KEY│
                                │  Secret: CORS_ORIGINS    │
                                └──────────────────────────┘
```

- Frontend: hosted on Vercel. Root directory = `frontend/`. Build = `npm run build`. Output = `dist`.
- Backend: hosted on Fly.io as a Docker app. Internal port 8000. Health check at `/api/health`.
- The frontend's `useAnalyse` hook reads `import.meta.env.VITE_API_URL` at build time. That env var must be set in Vercel → the Fly app's public URL (`https://expenseintel-api.fly.dev` once deployed).
- The backend's `CORS_ORIGINS` secret on Fly must include the Vercel production URL (and any preview URL pattern needed).

## Deploy progress

Date format: YYYY-MM-DD.

| Step | Owner | Status | Notes |
|------|-------|--------|-------|
| Repo cleanup (merge conflicts, dupe files) | Claude | ✅ done 2026-04-27 | README.md/docker-compose.yml conflicts resolved. Duplicate root files (App.tsx, __init__ (N).py, etc.) removed. `*.docx` added to `.gitignore`. |
| `backend/fly.toml` created | Claude | ✅ done 2026-04-27 | App name `expenseintel-api`, region `lhr`, port 8000, health check on /api/health, 512mb shared VM. |
| `fly auth login` | Michael | ✅ done | Confirmed signed in. |
| `fly launch --copy-config --no-deploy` | Michael | ⬜ pending | From `backend/`. Will create the Fly app from existing fly.toml. |
| Set Fly secrets | Michael | ⬜ pending | `fly secrets set ANTHROPIC_API_KEY=sk-ant-... CORS_ORIGINS="https://*.vercel.app,http://localhost:5173" -a expenseintel-api` |
| `fly deploy` | Michael | ⬜ pending | From `backend/`. Smoke-test: `curl https://expenseintel-api.fly.dev/api/health` → `{"status":"ok",...}` |
| Vercel: import GitHub repo | Michael | ⬜ pending | Import `mrussum/ExpenseIntel`. Set Root Directory = `frontend`. Framework auto-detected as Vite. |
| Vercel env var | Michael | ⬜ pending | `VITE_API_URL = https://expenseintel-api.fly.dev` (Production scope). |
| Vercel deploy | Vercel | ⬜ pending | Auto-deploys on push to main once connected. |
| Lock down CORS | Claude+Michael | ⬜ pending | Once Vercel prod URL known, run `fly secrets set CORS_ORIGINS="https://<vercel-url>"` and redeploy. |
| End-to-end smoke test | Michael | ⬜ pending | Open Vercel URL, paste a receipt sample, confirm flags render. |

## Decisions made (so far)

- **Backend on Fly, frontend on Vercel.** Best fit per service: Fly runs the FastAPI Docker container as a long-running process; Vercel handles static Vite output with zero config.
- **Region `lhr`.** UK demo audience.
- **App name `expenseintel-api`.** If taken, `fly launch` will prompt for an alternative — update `app = ` in `backend/fly.toml` and the `VITE_API_URL` in Vercel accordingly.
- **No vercel.json.** Vercel auto-detects Vite. Root Directory is set in the Vercel dashboard.
- **`*.docx` is gitignored.** The local `ExpenseIntel-Engineering-Spec (1).docx` lives at repo root for reference but is never committed.

## Commands cheat sheet (Windows PowerShell)

```powershell
# --- Backend / Fly ---
cd C:\Users\Michael\Documents\expenseintel\backend

# First-time only
fly auth whoami                                    # confirm signed in
fly launch --copy-config --no-deploy               # creates the app from existing fly.toml
fly secrets set ANTHROPIC_API_KEY=sk-ant-... CORS_ORIGINS="https://*.vercel.app,http://localhost:5173" -a expenseintel-api

# Each deploy
fly deploy

# Check logs / status
fly status -a expenseintel-api
fly logs -a expenseintel-api
curl https://expenseintel-api.fly.dev/api/health

# --- Frontend / Vercel ---
# Done in the Vercel web UI:
#   1. Import GitHub repo mrussum/ExpenseIntel
#   2. Project Settings → Root Directory = frontend
#   3. Project Settings → Environment Variables → VITE_API_URL = https://expenseintel-api.fly.dev (Production)
#   4. Click Deploy
```

## Known constraints / gotchas

- **`ANTHROPIC_API_KEY` must NEVER be committed.** Verify with `git log -p | grep ANTHROPIC` before each push.
- **CORS will fail silently from the browser** if `CORS_ORIGINS` doesn't match the Vercel URL exactly. After the first Vercel deploy, copy the exact production URL into the Fly secret and redeploy.
- **`VITE_API_URL` is baked in at build time.** Changing it requires redeploying the Vercel project, not just an env-var change at runtime.
- **Fly autoscale to zero.** With `auto_stop_machines = "stop"` and `min_machines_running = 0`, the first request after idle has a cold-start of a few seconds. Acceptable for a demo. Set `min_machines_running = 1` if interview latency matters.
- **`fly launch` may want to overwrite `fly.toml`.** Use `--copy-config` to keep the pre-baked one. If it asks about Postgres/Redis, answer no.

## File layout reminders

- Backend Docker entrypoint: `backend/app/main.py` exports `app`. Dockerfile runs `uvicorn app.main:app --host 0.0.0.0 --port 8000`.
- Frontend API base: `frontend/src/hooks/useAnalyse.ts` reads `import.meta.env.VITE_API_URL` (empty string fallback).
- Health endpoint: `GET /api/health` in `backend/app/routes/analyse.py`.
- Policy config: `backend/app/config/policy.json` (loaded at startup, change → restart).

## How to update this file

When you hit a new step or finish one: tick the table row above, add a date, and write a one-liner under "Decisions made" if the choice was non-obvious. Don't overwrite history — strike through outdated rows and add new ones underneath.
