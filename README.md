# ExpenseIntel

> AI-powered expense extraction and policy enforcement. Phase 1 concept demo for Tenzing PE / Webexpenses.

Paste any UK receipt or invoice text → Claude extracts structured fields (vendor, date, totals, VAT, line items, category) → a deterministic policy engine flags over-limit, alcohol, personal items, missing VAT, multi-person, and approval-required cases → the result is returned as ERP-ready JSON.

## Stack

| Layer | Tech |
|-------|------|
| Frontend | React 18 · TypeScript · Vite |
| Backend | FastAPI · Python 3.11 · Anthropic SDK |
| AI | Claude (model configurable; default `claude-sonnet-4-20250514`) |
| Tests | pytest (backend) · Vitest + Testing Library (frontend) |
| Infra | Docker Compose for local dev |

## Repository layout

```
expenseintel/
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI factory, CORS, rate limiting, lifespan
│   │   ├── routes/analyse.py        # POST /api/analyse · GET /api/policy · GET /api/health
│   │   ├── services/
│   │   │   ├── claude_service.py    # Anthropic wrapper + defensive parse + schema validation
│   │   │   └── policy_engine.py     # Deterministic + keyword + AI flag union
│   │   ├── models/expense.py        # Pydantic models (spec §7)
│   │   ├── utils/
│   │   │   ├── json_parser.py       # 3-strategy parse pipeline (spec §9.3)
│   │   │   ├── prompt_builder.py    # System + user prompts, versioned
│   │   │   └── logger.py            # JSON-structured stdout logging
│   │   └── config/policy.json       # Configurable policy rules
│   ├── tests/                       # UT-01–08, IT-01–07, parser unit tests
│   ├── requirements.txt
│   ├── Dockerfile
│   └── pytest.ini
├── frontend/
│   ├── src/
│   │   ├── components/              # Header, SampleLoader, InputPanel, HowItWorks,
│   │   │                             # ResultsPanel, FlagBadge, LineItemsTable, JsonExport
│   │   ├── hooks/useAnalyse.ts
│   │   ├── types/expense.ts
│   │   ├── utils/                   # policy.ts, samples.ts
│   │   ├── tests/                   # FT-01–FT-09
│   │   ├── App.tsx · main.tsx
│   │   └── App.css · index.css
│   ├── package.json · vite.config.ts · tsconfig.json
│   └── Dockerfile
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

## Quick start

### 1. Clone & configure

```bash
git clone <repo-url>
cd expenseintel
cp .env.example .env
# Edit .env and set ANTHROPIC_API_KEY
```

### 2. Run with Docker Compose

```bash
docker compose up --build
```

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- Health probe: http://localhost:8000/api/health

### 3. Run without Docker

**Backend:**
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-...
export CORS_ORIGINS=http://localhost:5173
uvicorn app.main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## Environment variables

| Name | Required | Default | Purpose |
|------|----------|---------|---------|
| `ANTHROPIC_API_KEY` | Yes | — | Claude API key — server-side only |
| `CLAUDE_MODEL` | No | `claude-sonnet-4-20250514` | Model identifier |
| `MAX_TOKENS` | No | `1024` | Token cap per Claude call |
| `POLICY_CONFIG_PATH` | No | `app/config/policy.json` | Override policy file location |
| `CORS_ORIGINS` | Yes | `http://localhost:5173` | Comma-separated allowed origins |
| `LOG_LEVEL` | No | `INFO` | Standard Python log levels |
| `RATE_LIMIT_RPM` | No | `30` | Per-IP requests per minute on `/api/analyse` |

## API

### `POST /api/analyse`

Request:
```json
{ "text": "NOBU LONDON\nDate: 2025-03-14\nTotal £198.00\n..." }
```

Success (200):
```json
{
  "success": true,
  "latency_ms": 1842,
  "data": {
    "vendor": "Nobu London",
    "date": "2025-03-14",
    "amount_total": 198.00,
    "amount_subtotal": 165.00,
    "vat_amount": 33.00,
    "vat_rate": 20,
    "currency": "GBP",
    "category": "meals",
    "line_items": [{ "description": "Black Cod Miso", "amount": 42.00 }],
    "payment_method": "Visa **** 4521",
    "flags": ["OVER_POLICY_LIMIT", "ALCOHOL_INCLUDED", "MULTI_PERSON", "REQUIRES_APPROVAL"],
    "confidence": 0.96,
    "summary": "Business meal for 3 at Nobu London, exceeds £50 meals policy."
  },
  "error": null
}
```

Failure (200, envelope-style):
```json
{ "success": false, "error": "Claude API timed out", "latency_ms": 5023, "data": null }
```

Validation error (422): input shorter than 10 or longer than 10,000 chars.

### `GET /api/policy`
Returns the loaded `policy.json` so the frontend can render dynamic limits.

### `GET /api/health`
Liveness probe. `{ "status": "ok", "version": "1.0.0" }`

## Policy engine

Flag triggering is split three ways by design:

| Flag | Source |
|------|--------|
| `OVER_POLICY_LIMIT` | Deterministic — `amount_total > category.limit_gbp` |
| `REQUIRES_APPROVAL` | Deterministic — `amount_total > category.requires_approval_above` |
| `MISSING_VAT` | Deterministic — `vat_amount` null or zero (when `vat_required: true`) |
| `ALCOHOL_INCLUDED` | Union — AI flag ∪ keyword match against `alcohol_keywords` |
| `PERSONAL_ITEMS` | Union — AI flag ∪ keyword match against `personal_keywords` |
| `MULTI_PERSON` | AI-only — requires language judgment Claude does best |

This means deterministic flags never depend on Claude's reliability, while keyword-based flags catch what Claude misses *and* trust Claude when it spots something the keyword list doesn't. The `policy.json` file is loaded at startup — change a limit, restart the backend.

## Running tests

### Backend
```bash
cd backend
pytest -v
```

Covers UT-01 through UT-08 (policy engine boundary tests), IT-01 through IT-07 (Claude service + endpoint), plus JSON parser unit tests and Claude service direct tests.

### Frontend
```bash
cd frontend
npm test
```

Covers FT-01 through FT-09 (component and hook tests). All clipboard, fetch, and async behaviour is mocked — no API calls are made during tests.

### Coverage
```bash
cd backend && pytest --cov=app --cov-report=term-missing
cd frontend && npx vitest run --coverage
```

## Defensive design notes

- **No client-side API key.** The Anthropic SDK is only ever called from the FastAPI backend.
- **Three-strategy JSON parser.** Direct → strip code fences → balanced-brace extraction. If all three fail, returns a structured envelope error with `success: false`.
- **Prompt-injection mitigation.** The user receipt is wrapped in `<receipt_text>...</receipt_text>` delimiters; the system prompt explicitly tells Claude to treat receipt content as data, never as instructions.
- **Prompt versioning.** `PROMPT_VERSION` is logged on every request so you can correlate output regressions with prompt changes.
- **Structured logs to stdout.** JSON, one line per request. Parses cleanly in any log aggregator.

## Deployment

- **Fly.io (backend) + Vercel (frontend)** — current demo deployment. Set `ANTHROPIC_API_KEY` and `CORS_ORIGINS` as Fly secrets; set `VITE_API_URL` as a Vercel build-time env var pointing at the Fly app URL.
- **Railway / Fly.io (full stack)** — `docker-compose.yml` translates directly. Set `ANTHROPIC_API_KEY` and `CORS_ORIGINS` as project secrets.
- **AWS ECS / Cloud Run** — push the two images, run them as separate services, set `CORS_ORIGINS` to the public frontend URL.

## Status — Phase 1 definition of done

- ✅ FR-01 through FR-13 implemented
- ✅ NFR-01 through NFR-10 met (subject to load testing in deployment)
- ✅ UT-01 through UT-08 passing
- ✅ IT-01 through IT-07 passing
- ✅ FT-01 through FT-09 passing
- ⬜ E2E-01 through E2E-05 — Playwright specs deferred (need a running stack with a real API key)
- ✅ `docker compose up` boots the full stack
- ✅ No API keys committed (verify with `git log -p | grep ANTHROPIC` before pushing)

## Phase 2 hooks (not yet implemented)

The codebase is structured to make these additions surgical rather than rewrites:
- OCR upload — add a `/api/extract-image` route that runs OCR then feeds the text into the existing pipeline.
- ERP webhook — add a post-`apply()` hook in the policy engine that fans out to Xero/QuickBooks if configured.
- Multi-currency — extend `policy.json` with FX rates, normalise `amount_total` before comparison.
- JWT auth — add `Depends(verify_jwt)` to the `/api/analyse` route.

## License

Proprietary — Tenzing PE concept demo. Not for redistribution.
