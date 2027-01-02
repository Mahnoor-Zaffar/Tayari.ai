# Development guide

Setup steps are in the [README](README.md#run-it-locally). This page covers settings, tests, benchmarks and the less obvious parts of the local environment.

## Settings

The API reads `apps/api/.env`. [`.env.example`](apps/api/.env.example) lists every variable with a working local value or a blank.

| Variable | Needed for | If it's missing |
| --- | --- | --- |
| `DATABASE_URL` | Everything | Uses the local Compose database |
| `REDIS_URL` | Revoked tokens, shared rate limits | Uses local Redis |
| `JWT_SECRET_KEY` | Signing tokens, at least 32 characters | Production won't start |
| `CORS_ORIGINS` | Browser access, as a JSON list: `["http://localhost:3000"]` | Allows local origins |
| `OPENAI_API_KEY` | Real interviews and evaluations | A mock AI answers |
| `OPENAI_BASE_URL` | OpenRouter or another compatible provider | Uses OpenAI |
| `AI_INTERVIEWER_MODEL`, `AI_EVALUATOR_MODEL` | Choosing models | Uses `openai/gpt-4o-mini`, a name for OpenRouter |
| `AI_MAX_TOKENS_PER_INTERVIEW`, `AI_COST_CAP_DOLLARS` | Budget per interview | 10,000 tokens and $0.30 |
| `DEEPGRAM_API_KEY` | Voice input | Typing still works |
| `RESEND_API_KEY` | Verification and password reset emails | Emails aren't sent |
| `STORAGE_ACCESS_KEY` and the other `STORAGE_*` values | S3-compatible file storage | Files go to `apps/api/uploads` |
| `SENTRY_DSN` | Error tracking | Turned off |

The web app reads `apps/web/.env.local`. It works without that file. [`.env.example`](apps/web/.env.example) lists the API address and feature flags.

To store uploads in MinIO, start it with `docker compose -f infrastructure/docker-compose.yml up -d minio`, then set `STORAGE_ACCESS_KEY` and `STORAGE_SECRET_KEY` to the values in that Compose file.

## Running code submissions

If Docker is running, the API expects one prebuilt image per language, named `tayari-runner-python`, `tayari-runner-javascript` and so on. Those images aren't in this repository. Without them, either build your own or turn the sandbox off for local work:

```bash
TAYARI_SANDBOX_USE_DOCKER=false pnpm dev
```

This must be a shell variable, because the API doesn't read it from `.env`. It runs code with your own permissions, so use it only for code you trust.

## Tests

The backend suite needs PostgreSQL and Redis:

```bash
docker compose -f infrastructure/docker-compose.yml up -d db redis
docker compose -f infrastructure/docker-compose.yml exec db createdb -U tayari tayari_test

cd apps/api
export DATABASE_URL=postgresql+asyncpg://tayari:tayari_dev@localhost:5432/tayari_test
export JWT_SECRET_KEY=$(openssl rand -hex 32)
export ENVIRONMENT=test
export TAYARI_SANDBOX_USE_DOCKER=false

uv run alembic upgrade head
uv run pytest --ignore=tests/test_e2e_evaluation.py
uv run pytest core/tests        # not collected by the command above
uv run ruff check .
uv run mypy .
```

`tests/test_e2e_evaluation.py` is left out of the normal run, here and in CI.

From the repository root:

```bash
pnpm --filter @tayari/web test
pnpm lint
pnpm typecheck
```

`cd apps/web && pnpm test:e2e` runs 8 Playwright tests against running servers. They aren't part of CI.

A commit hook formats changed files and runs the Python tests if any Python file changed.

## Benchmarks

[`benchmark.py`](apps/api/scripts/benchmark.py) uses the mock AI and refuses to run unless the database name ends in `_bench`.

```bash
docker compose -f infrastructure/docker-compose.yml exec db createdb -U tayari tayari_bench

cd apps/api
export DATABASE_URL=postgresql+asyncpg://tayari:tayari_dev@localhost:5432/tayari_bench
uv run alembic upgrade head
uv run python scripts/benchmark.py
```

The README numbers are the second of three runs on 31 December 2026:

- one Uvicorn worker on 2 vCPUs at 2.6 GHz, with Python 3.13 and PostgreSQL 16
- client on the same machine, so there's no network delay
- 1,000 requests for each dashboard row, from a user with 100 completed interviews
- 400 turns across 20 live interviews for the socket row

With 20 clients, the dashboard's p95 ranged from 140 ms to 200 ms across the three runs.

## Interview states

```mermaid
stateDiagram-v2
    direction LR
    [*] --> IDLE
    IDLE --> PREPARING: build the prompt
    PREPARING --> ACTIVE: opening question
    ACTIVE --> PAUSED: pause
    PAUSED --> ACTIVE: resume
    ACTIVE --> COMPLETING: limit or End
    PAUSED --> COMPLETING: End
    COMPLETING --> COMPLETED
    COMPLETED --> [*]
```

Any other move raises `InvalidTransitionError`. [`state_machine.py`](apps/api/ai/realtime/state_machine.py) also defines `TIMEOUT`, `FAILED` and `ARCHIVED`, but nothing triggers them yet.

## The architecture drawing

Edit [`architecture.py`](assets/readme/architecture.py), then run `python assets/readme/architecture.py` to redraw the light and dark versions.
