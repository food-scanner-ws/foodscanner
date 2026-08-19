# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A self-hosted food calorie/protein tracker. A phone camera photo goes to a local vision model, which returns food names + estimated grams; those are matched against a structured nutrition database and multiplied out deterministically. See `PRODUCT.md` for the product brief — the "no LLM guesses calories" rule there is an architectural constraint, not a preference.

## Running

```bash
./run.sh                     # all three services natively (installs deps, tees to logs/)
bash scripts/setup.sh        # first-time Docker setup: generates .env + SECRET_KEY, compose up --build
docker compose up -d --build # Docker (prod-ish)
docker compose -f docker-compose.yml -f docker-compose.dev.yml up   # dev overrides: bind mounts, MODEL_TYPE=mock
```

Individually:

```bash
cd inference && python3 -m uvicorn app.main:app --port 8001 --reload
cd backend   && python3 -m uvicorn app.main:app --port 8000 --reload
cd frontend  && npm run dev
```

Ports: frontend 3000, backend 8000, inference 8001. API docs at `:8000/docs` and `:8001/docs`.

## Tests & lint

```bash
cd backend && pytest                          # all backend tests
cd backend && pytest tests/test_meals.py::test_create_meal -v   # single test
cd inference && pytest
cd frontend && npm run lint && npx tsc --noEmit
```

Backend tests use an in-memory SQLite engine with per-test transaction rollback (`backend/tests/conftest.py`). `get_db` is overridden per test; the `test_user` fixture registers a user and returns a JWT — pass it as `Authorization: Bearer <token>`. Note that `app.main`'s lifespan still runs `seed_database()` and `start_scheduler()` against the *real* configured DB when the TestClient starts.

## Architecture

Three services, strictly one-directional:

```
frontend (Next.js) → backend (FastAPI, owns DB + auth) → inference (FastAPI, owns the model)
```

The inference service knows nothing about users, meals, or nutrition values. It takes an image and returns `{items: [{name, quantity_g, confidence, quantity_confidence, is_estimate}], model_info, processing_time_ms}`. All nutrition math lives in the backend.

### The scan pipeline (the core flow)

1. `POST /api/analyze-food` (`backend/app/routers/analyze.py`) — auth'd, validates mime type and `MAX_IMAGE_SIZE_MB`.
2. `backend/app/services/inference.py` forwards the bytes to `{INFERENCE_URL}/api/analyze-food`. **If the inference service is unreachable it silently returns a hardcoded Rice+Dal fallback** rather than erroring — easy to mistake for a working model.
3. Inference (`inference/app/main.py`) runs three stages in order: model `detect_food()` → `FoodClassifier` (synonym map + rapidfuzz ≥80 against `STANDARD_FOODS`) → `QuantityEstimator` (per-food default portions, area-fraction heuristics, clamp 10–1000g).
4. Back in the backend, `fuzzy_match_food()` links each detected name to a `Food` row (exact → substring → word-overlap; no match ⇒ zeroed nutrition), then `calculate_item_nutrition()` applies `quantity_g / 100 × per_100g`.
5. The frontend shows the result for correction; the user saves it via `POST /api/meals`.

`MealItem` **snapshots** calories/protein/carbs/fat at save time — it does not recompute from `food_id`. Changing a `Food` row does not retroactively change logged meals; anything that edits meal items must recompute and write those columns itself (see `update_meal_item`).

### Swapping the model

`inference/app/models/base.py` defines `BaseFoodModel` (`detect_food`, `get_model_info`). Implementations: `mock_model.py`, `ollama_vision.py` (Llama 3.2 Vision via Ollama — prompted to return JSON), `blip_model.py`. Selection is a lazy `get_model()` factory in `inference/app/main.py` keyed on `MODEL_TYPE`; BLIP failures fall back to mock with a warning. A new model means a new class plus a branch in that factory.

Note the default in `inference/app/config.py` is `MODEL_TYPE='ollama'`, while `.env.example` and the compose files say `mock`. Running inference natively without a `.env` will try to reach Ollama at `localhost:11434`.

### Backend layout

`app/routers/` (HTTP) → `app/services/` (logic) → `app/models/` (SQLAlchemy) with `app/schemas/` for Pydantic. Tables are created via `Base.metadata.create_all` on startup and the food table is seeded from `app/seed_data.py` when empty — **there are no migrations wired up despite alembic being in requirements.txt**, so a model change needs a manual migration or a dropped dev DB.

Targets: `services/tdee.py` computes BMR (Mifflin-St Jeor, gender-neutral midpoint), TDEE, and calorie/protein targets from the profile; the profile router persists them. `services/scheduler.py` runs an APScheduler cron job Sundays 08:00 that aggregates the week per user and emails via `services/email_report.py`.

### Frontend

Next.js 14 App Router, every page `'use client'`, Tailwind, PWA (`public/manifest.json` + `public/sw.js`).

All server access goes through the single `ApiClient` singleton in `src/lib/api.ts` — add an endpoint as a method there rather than calling `fetch` from a page. It reads the JWT from `localStorage['token']`, sets `Content-Type: application/json` unless the body is `FormData`, and on any 401 outside `/api/auth/*` clears the token and hard-redirects to `/login`. `login()` is the exception that must send form-urlencoded `username`/`password`, because the backend uses FastAPI's `OAuth2PasswordRequestForm`; everything else is JSON.

`src/lib/auth.tsx` wraps that in an `AuthProvider` + `useAuth()` context mounted in `layout.tsx`. There is no route middleware — each page gates on `{ user, loading }` from `useAuth()` and pushes to `/login` itself.

**`frontend/src/lib/` is untracked**: line 39 of `.gitignore` is a bare `lib/` (intended for Python build artifacts) and it shadows the frontend directory too. Those files exist locally but are not in git, so a fresh clone will not build. When touching `.gitignore` or `src/lib/`, either negate the pattern (`!frontend/src/lib/`) or anchor the Python one — and never assume those files are committed.

## Environment

Root `.env` (from `.env.example`) feeds backend + inference; `frontend/.env.local` sets `NEXT_PUBLIC_API_URL`. Both Python services read `.env` via pydantic-settings, so their `Settings` classes must not disagree on a shared key.

`frontend/.env.production` points `NEXT_PUBLIC_API_URL` at a `trycloudflare.com` tunnel — the frontend is deployed separately (Vercel; `frontend/.gitignore` ignores `.vercel`) while the backend stays self-hosted behind that tunnel. Tunnel URLs from `cloudflared` are ephemeral unless named, so a stale URL here is a likely cause of a deployed frontend that cannot reach the API. Neither file is committed, and the backend's `CORS_ORIGINS` must list whatever origin the deployed frontend actually uses.

`IMAGE_RETENTION` is declared in config and documented, but nothing in the backend currently writes uploads to disk — images are only held in memory. Implementing `keep` means adding the write path (the `upload_images` volume is already mounted at `/app/uploads`).

## Known infrastructure mismatches

Docker healthchecks in `docker-compose.yml` probe `/health` on backend and inference. Neither exists — backend has `/` and inference has `/api/health`, so containers report unhealthy even when fine. Fix the healthcheck paths rather than adding routes if this comes up.
