<p align="center">
  <img src="assets/screenshots/real/landing-page.png" alt="Tayari AI" width="100%" />
</p>

<h1 align="center">Tayari.ai</h1>

<p align="center">
  <strong>AI mock interview platform for software engineers.</strong>
</p>

<p align="center">
  Live voice conversations with an AI interviewer across coding, system design, and behavioral formats — with structured evaluations, dimension scoring, and progress tracking.
</p>

<p align="center">
  <a href="https://www.mahnoorzaffar.dev/#case-tayari-ai">Case study</a>
</p>

<p align="center">
  <a href="#features"><img src="https://img.shields.io/badge/Docs-Read%20the%20docs-blue?style=flat-square" alt="Docs" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-green?style=flat-square" alt="MIT License" /></a>
  <a href="https://github.com/Mahnoor-Zaffar/Tayari.ai/actions"><img src="https://img.shields.io/github/actions/workflow/status/Mahnoor-Zaffar/Tayari.ai/ci.yml?style=flat-square&label=CI" alt="CI" /></a>
  <br />
  <img src="https://img.shields.io/badge/Python-3.13-3776AB?style=flat-square&logo=python" alt="Python" />
  <img src="https://img.shields.io/badge/FastAPI-0.115-009688?style=flat-square&logo=fastapi" alt="FastAPI" />
  <img src="https://img.shields.io/badge/Next.js-15-000?style=flat-square&logo=next.js" alt="Next.js" />
  <img src="https://img.shields.io/badge/TypeScript-5.5-3178C6?style=flat-square&logo=typescript" alt="TypeScript" />
  <img src="https://img.shields.io/badge/PostgreSQL-17-4169E1?style=flat-square&logo=postgresql" alt="PostgreSQL" />
  <img src="https://img.shields.io/badge/Docker-Compose-2496ED?style=flat-square&logo=docker" alt="Docker" />
  <img src="https://img.shields.io/badge/pnpm-9-F69220?style=flat-square&logo=pnpm" alt="pnpm" />
  <img src="https://img.shields.io/badge/Turborepo-2-EF4444?style=flat-square&logo=turborepo" alt="Turborepo" />
</p>

---

## Features

<table>
  <tr>
    <td width="50%">
      <h3>🔐 Authentication</h3>
      <p>Email/password registration and login with JWT access/refresh token rotation. Email verification and password reset flows via Resend. Role-based access control with admin and user roles.</p>
    </td>
    <td width="50%">
      <h3>🤖 AI Interview Engine</h3>
      <p>Real-time WebSocket-powered interview sessions with an AI interviewer. State-machine-managed session lifecycle: prepare → active → paused → completed. Per-interview token and cost caps.</p>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <h3>💻 Coding Interviews</h3>
      <p>Monaco editor with syntax highlighting, multiple language support (Python, JavaScript, TypeScript, Java, C++, Go, Rust), and a Docker-based code execution sandbox with isolated test case evaluation.</p>
    </td>
    <td width="50%">
      <h3>📊 AI Evaluation</h3>
      <p>Post-interview evaluation via GPT-4o with structured output. Scores across multiple dimensions (problem-solving, code quality, communication), hire verdicts, strengths/improvements, and question-level breakdowns.</p>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <h3>🎙️ Real-time Voice</h3>
      <p>Deepgram STT integration (nova-3 model) with configurable endpointing. Browser-based audio capture with live transcription and auto-submit on silence detection.</p>
    </td>
    <td width="50%">
      <h3>⚡ Session Resilience</h3>
      <p>WebSocket reconnection with jittered exponential backoff (10 max attempts), current-question replay on reconnect, heartbeat monitoring, and session records restored after a server restart.</p>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <h3>📈 Dashboard & Reports</h3>
      <p>Aggregated statistics, interview progress tracking, recent activity list, subscription status, and performance trend charts. Per-interview evaluation reports with radar charts and dimension scores.</p>
    </td>
    <td width="50%">
      <h3>📄 Resume & JD Analysis</h3>
      <p>Upload and parse resumes (PDF/DOCX) and job descriptions. Keyword-based technology extraction and language suggestion. S3-compatible storage backed by MinIO for local dev and Supabase Storage for production.</p>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <h3>⚙️ Production Features</h3>
      <p>Sentry error tracking (backend + frontend), Redis-backed JWT blacklist, structured audit logging, APScheduler background jobs, feature flags, configurable CORS, and Docker Compose infrastructure.</p>
    </td>
    <td width="50%">
      <h3>🎭 Three Interview Modalities</h3>
      <p><strong>Coding</strong> — algorithmic problem-solving with live editor<br /><strong>System Design</strong> — whiteboard-style architecture discussion<br /><strong>Behavioral</strong> — STAR-method leadership and collaboration questions</p>
    </td>
  </tr>
</table>

---

## Screenshots

> Screenshots are real captures from the running platform.

<p align="center">
  <img src="assets/screenshots/real/landing-page.png" alt="Landing Page" width="49%" />
  <img src="assets/screenshots/real/login.png" alt="Sign in" width="49%" />
</p>
<p align="center">
  <em>Landing page</em> · <em>Sign in</em>
</p>

<p align="center">
  <img src="assets/screenshots/real/dashboard.png" alt="Dashboard" width="49%" />
  <img src="assets/screenshots/real/interview-setup.png" alt="Interview Setup Wizard" width="49%" />
</p>
<p align="center">
  <em>Dashboard with stats and activity</em> · <em>Setup wizard</em>
</p>

<p align="center">
  <img src="assets/screenshots/real/analytics.png" alt="Analytics" width="49%" />
  <img src="assets/screenshots/real/reports.png" alt="Evaluation Reports" width="49%" />
</p>
<p align="center">
  <em>Progress analytics</em> · <em>Evaluation reports</em>
</p>

<p align="center">
  <img src="assets/screenshots/real/coding-interview.png" alt="Coding Interview" width="49%" />
  <img src="assets/screenshots/real/interview-behaviorl.png" alt="Live Interview Session" width="49%" />
</p>
<p align="center">
  <em>Coding interview with Monaco editor</em> · <em>Live interview session</em>
</p>

<p align="center">
  <img src="assets/screenshots/real/insights.png" alt="Evaluation Report" width="49%" />
  <img src="assets/screenshots/real/signup.png" alt="Sign up" width="49%" />
</p>
<p align="center">
  <em>Post-interview evaluation report</em> · <em>Registration</em>
</p>

---

## Architecture Overview

### System

One FastAPI process owns the live interviews. Everything that must outlive it is in PostgreSQL, Redis or object storage.

```mermaid
flowchart TB
    Browser["Browser<br/>Next.js 15"] -->|REST| API
    Browser <-->|WebSocket| WS

    subgraph Process["FastAPI modular monolith, one worker"]
        API["Feature routers<br/>auth, interview, reports, code"]
        WS["Session socket<br/>auth, ownership, rate limit"]
        Manager["Session manager<br/>state machine, in memory"]
        Orchestrator["AI orchestrator<br/>memory, token and cost caps"]
        Gateway["Model gateway<br/>routing, usage records"]
        Jobs["APScheduler<br/>evaluation jobs"]
        Judge["Code judge<br/>5 concurrent runs"]
        API --> Manager
        WS --> Manager --> Orchestrator --> Gateway
        WS --> Jobs --> Gateway
        API --> Judge
    end

    Gateway --> LLM["OpenAI / OpenRouter"]
    Judge --> Sandbox["Docker sandbox<br/>no network, read-only"]
    Process -->|records, session events, job store| DB[("PostgreSQL")]
    API --> Redis[("Redis<br/>revoked tokens, rate limits")]
    API --> S3[("S3 / MinIO")]
```

### One interview turn

```mermaid
sequenceDiagram
    participant C as Browser
    participant W as Session socket
    participant O as Orchestrator
    participant M as Model provider
    C->>W: session.join (access token)
    W->>W: verify token, check session owner
    W-->>C: session.connected
    C->>W: user.answer
    W->>W: 10 messages/s limit, strip control characters
    W->>O: process_answer
    alt caps not reached
        O->>M: chat (capped output tokens)
        M-->>O: next question
        W-->>C: ai.question
    else cap or question limit reached, or provider failed
        W-->>C: session.completing, session.completed
        W->>W: queue evaluation job in PostgreSQL
    end
```

### Interview lifecycle

Every state except `ARCHIVED` and `TIMEOUT` can also move to `FAILED`; one arrow stands in for all of them. Any other transition raises `InvalidTransitionError`.

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> PREPARING: build AI context
    PREPARING --> ACTIVE: first question ready
    ACTIVE --> PAUSED: pause
    PAUSED --> ACTIVE: resume
    ACTIVE --> COMPLETING: wrap up
    PAUSED --> COMPLETING: end
    ACTIVE --> TIMEOUT: time limit
    PAUSED --> TIMEOUT: time limit
    COMPLETING --> COMPLETED
    TIMEOUT --> COMPLETED
    COMPLETED --> ARCHIVED: evaluation stored
    ARCHIVED --> [*]
    ACTIVE --> FAILED: unrecoverable error
    FAILED --> [*]
```

### Evaluation pipeline

```mermaid
flowchart LR
    T["Transcript + code"] --> S["Sanitize<br/>redact contact details, cap length"]
    S --> E1["Evaluator for the interview type"]
    S --> E2["Communication evaluator"]
    E1 --> A["Aggregate scores"]
    E2 --> A
    A --> R["Recommendations"] --> V["Validate"] --> DB[("PostgreSQL")]
```

---

## Failure Handling

What happens when each dependency misbehaves, and where to check it.

| Failure | What the system does | Code | Test |
| --- | --- | --- | --- |
| Socket drops mid-interview | The client retries up to 10 times, waiting 1 s to 15 s with ±30% jitter. The server then replays the current question | [`session-client.ts`](apps/web/features/interview/lib/session-client.ts), [`routes.py`](apps/api/features/sessions/routes.py) | [`test_session_failures.py`](apps/api/features/sessions/tests/test_session_failures.py) |
| Model provider fails on the first question | A fixed opening question is used | [`orchestrator.py`](apps/api/ai/realtime/orchestrator.py) | |
| Model provider fails later | The interview wraps up instead of hanging, and evaluation still runs | [`orchestrator.py`](apps/api/ai/realtime/orchestrator.py) | |
| Interview reaches 10,000 tokens or $0.30 | No more model calls; the interview wraps up | [`orchestrator.py`](apps/api/ai/realtime/orchestrator.py) | [`test_orchestrator.py`](apps/api/tests/test_orchestrator.py) |
| One evaluator fails | It gets 3 attempts, then the report uses the other evaluator. If all fail, the evaluation is stored as `failed`, never as a made-up score | [`pipeline.py`](apps/api/evaluation/pipeline.py) | |
| Redis is down | Rate limits fall back to an in-process window | [`rate_limit.py`](apps/api/core/rate_limit.py) | [`test_rate_limit.py`](apps/api/core/tests/test_rate_limit.py) |
| Docker is missing in production | Code execution is refused. It never falls back to an unsandboxed process | [`sandbox.py`](apps/api/judge/sandbox.py) | |
| Server restarts | Queued evaluations survive in the PostgreSQL job store. Live sessions can be rejoined, but without their earlier conversation | [`scheduler.py`](apps/api/workers/scheduler.py), [`main.py`](apps/api/main.py) | |

**Example: refusing to run untrusted code without isolation**

```python
if settings.is_production:
    logger.error("Refusing to execute code: Docker sandbox unavailable in production ...")
    raise InternalError("Code execution is temporarily unavailable")
```

An outage of one feature is acceptable. Running a stranger's code with the API's privileges is not.

---

## Security and Reliability Decisions

| Decision | Why | Trade-off |
| --- | --- | --- |
| Live sessions stay in memory, on one worker | A turn needs no database or Redis round trip | No horizontal scaling until session state moves to Redis |
| The socket authenticates in its first message | Browsers can't set an `Authorization` header on a WebSocket, and tokens in URLs end up in logs | The socket is accepted before the client is known |
| Session ownership is checked in the service layer | REST and WebSocket calls share one check, covered by [`test_session_idor.py`](apps/api/features/sessions/tests/test_session_idor.py) | Every new operation must call it |
| Refresh tokens rotate, and reusing an old one revokes the whole family | A stolen refresh token stops working | Clients must store the newest token |
| Revoked-token checks fail open when Redis is down | A Redis outage doesn't sign everyone out | A revoked access token works until it expires or Redis returns |
| Login is limited per account and per address | Slows password guessing: 5 tries per account in 15 minutes | A user can be locked out briefly by someone else's guesses |
| Submitted code runs with no network, no capabilities, a read-only filesystem, 50 processes and a memory cap | Limits what hostile code can reach | Needs Docker access and prebuilt runner images |
| Transcripts are redacted before evaluation | Emails, phone numbers and links aren't sent to the evaluator | Pattern matching misses unusual formats |
| Startup stops on weak production settings | A default secret or a `localhost` CORS origin never reaches production | Misconfiguration means downtime, not a warning |

**Known limits**

- There is no circuit breaker around the model provider. A slow provider delays that candidate's turn.
- CI runs the code judge through its unsandboxed test fallback, so container isolation isn't tested automatically.
- Submitted transcripts can still attempt prompt injection. Redaction doesn't prevent it.

---

## Repository Layout

```
tayari.ai/
├── apps/
│   ├── api/                          # FastAPI backend
│   │   ├── ai/                       # AI provider + realtime engine
│   │   │   ├── realtime/             # Session state machine, orchestrator, memory
│   │   │   ├── openai_provider.py    # OpenAI / OpenRouter integration
│   │   │   ├── mock_provider.py      # Development mock
│   │   │   └── code_review.py        # AI code review service
│   │   ├── core/                     # Config, DB, auth, storage, errors
│   │   ├── features/                 # Domain modules
│   │   │   ├── auth/                 # JWT, guards, password hashing
│   │   │   ├── interview/            # CRUD, setup wizard, file uploads
│   │   │   ├── sessions/             # WebSocket session persistence
│   │   │   ├── reports/              # Evaluation pipeline
│   │   │   ├── billing/              # Stripe stubs
│   │   │   ├── dashboard/            # Aggregated stats
│   │   │   ├── users/                # Admin user management
│   │   │   ├── voice/                # Deepgram STT
│   │   │   ├── code/                 # Code submissions
│   │   │   └── analytics/            # Usage analytics
│   │   ├── judge/                    # Code execution sandbox
│   │   └── workers/                  # APScheduler background tasks
│   └── web/                          # Next.js 15 frontend
│       ├── app/                      # App Router pages
│       ├── features/                 # Feature-sliced UI modules
│       ├── lib/                      # API client, utilities
│       └── components/               # Shared UI components
├── packages/
│   ├── prompts/                      # AI prompt templates (Markdown)
│   ├── types/                        # Zod schemas shared web↔api
│   ├── config/                       # ESLint + TypeScript configs
│   └── ui/                           # Shared React components
├── infrastructure/                   # Docker Compose, Traefik
├── .github/workflows/                # CI/CD pipelines
└── assets/screenshots/               # Documentation images
```

---

## Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | Next.js 15 (App Router), React 19, TypeScript | SSR, client components, routing |
| **Styling** | Tailwind CSS v4, framer-motion | Utility-first CSS, animations |
| **State** | TanStack Query v5 | Server state, caching, mutations |
| **Backend** | Python 3.13, FastAPI 0.115, uvicorn | REST API + WebSocket |
| **ORM** | SQLAlchemy 2.0 (async), Alembic | Database access, migrations |
| **Database** | PostgreSQL 17 (via asyncpg) | Primary data store |
| **Cache** | Redis 7 | JWT blacklist, APScheduler job store |
| **Auth** | Custom JWT (RS256/HS256) | Token-based auth with refresh rotation |
| **AI** | OpenAI / OpenRouter (GPT-4o-mini, GPT-4o) | Interviewer + evaluator |
| **STT** | Deepgram (nova-3) | Speech-to-text |
| **Email** | Resend | Transactional email |
| **Storage** | S3-compatible (MinIO local / Supabase prod) | Resume/JD file storage |
| **Monitoring** | Sentry | Error tracking |
| **Background Jobs** | APScheduler (SQLAlchemyJobStore) | Async evaluation processing |
| **Code Execution** | Docker sandbox (subprocess fallback) | Isolated code runner (7 languages) |
| **CI/CD** | GitHub Actions | Lint, test, build, Docker |
| **Containerization** | Docker Compose, Traefik v3 | Local dev, reverse proxy |
| **Package Manager** | pnpm 9 (Node), uv (Python) | Monorepo dependency management |
| **Monorepo** | Turborepo 2 | Task orchestration |

---

## Getting Started

### Prerequisites

| Tool | Version | Purpose |
|------|---------|---------|
| Python | 3.13+ | Backend runtime |
| Node.js | 22+ | Frontend runtime |
| pnpm | 9+ | Node package manager |
| uv | Latest | Python package manager |
| Docker | 24+ | PostgreSQL, Redis, MinIO |
| Git | 2.40+ | Version control |

### Installation

```bash
# Clone the repository
git clone https://github.com/Mahnoor-Zaffar/Tayari.ai.git
cd Tayari.ai

# Start infrastructure (PostgreSQL, Redis, MinIO)
docker compose -f infrastructure/docker-compose.yml up -d

# Install Python dependencies
cd apps/api
uv sync --all-extras
uv run alembic upgrade head
uv run python scripts/seed.py
cd ../..

# Install Node dependencies
pnpm install

# Start development (API + Web concurrently)
pnpm dev
```

### Verify

| Service | URL |
|---------|-----|
| Web app | http://localhost:3000 |
| API docs | http://localhost:8000/docs |
| Health check | http://localhost:8000/health |
| MinIO Console | http://localhost:9001 (tayari / tayari_dev) |

### Environment Variables

The API requires a `.env` file at `apps/api/.env`. Copy the template:

```bash
cp apps/api/.env.example apps/api/.env
```

Required variables for full functionality:

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `DATABASE_URL` | Yes | `postgresql+asyncpg://tayari:tayari_dev@localhost:5432/tayari` | PostgreSQL connection |
| `REDIS_URL` | Yes | `redis://localhost:6379/0` | Redis connection |
| `JWT_SECRET_KEY` | Yes | `change-me-in-production` | Token signing key |
| `JWT_ALGORITHM` | Yes | `RS256` | Signing algorithm |
| `OPENAI_API_KEY` | For AI | `""` | OpenAI / OpenRouter key |
| `RESEND_API_KEY` | For email | `""` | Transactional email |
| `DEEPGRAM_API_KEY` | For voice | `""` | Speech-to-text |
| `SENTRY_DSN` | No | `""` | Error tracking |
| `STORAGE_ENDPOINT` | For uploads | `""` | S3-compatible endpoint |
| `STORAGE_ACCESS_KEY` | For uploads | `""` | S3 access key |
| `STORAGE_SECRET_KEY` | For uploads | `""` | S3 secret key |

Frontend variables go in `apps/web/.env.local`:

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `NEXT_PUBLIC_API_URL` | Yes | `http://localhost:8000/api/v1` | Backend URL |
| `NEXT_PUBLIC_SENTRY_DSN` | No | `""` | Frontend error tracking |
| `NEXT_PUBLIC_FF_*` | No | See `.env.example` | Feature flags |

### Running Specific Services

```bash
# Backend only
cd apps/api && uv run uvicorn main:app --reload --port 8000

# Frontend only
cd apps/web && pnpm dev

# Backend tests
cd apps/api && uv run pytest --ignore=tests/test_e2e_evaluation.py -v

# Frontend tests
pnpm --filter @tayari/web test

# Lint all
pnpm lint

# Typecheck all
pnpm typecheck
```

---

## API Overview

The API is organized into feature modules, each with its own router, schemas, service, and repository.

| Module | Prefix | Key Endpoints | Auth |
|--------|--------|---------------|------|
| **Auth** | `/auth` | `signup`, `login`, `logout`, `refresh`, `forgot-password`, `reset-password`, `verify-email` | No |
| **Interviews** | `/interviews` | CRUD, upload resume/JD, device check, difficulty estimate, config validation | Yes |
| **Sessions** | `/sessions` | WebSocket endpoint, pause/resume, reconnect, status | Yes |
| **Evaluations** | `/evaluations` | Trigger evaluation, list, get by interview ID | Yes |
| **Dashboard** | `/dashboard` | Aggregated stats, recent activity | Yes |
| **Users** | `/users` | Profile, admin user management | Yes |
| **Billing** | `/billing` | Stripe checkout stubs, subscription status | Yes |
| **Code** | `/code` | Code submissions, review | Yes |
| **Voice** | `/voice` | Deepgram transcription | Yes |
| **Analytics** | `/analytics` | Usage analytics | Yes |
| **Health** | `/health` | Service health check | No |

All responses follow a standard envelope:

```json
{
  "success": true,
  "data": { ... },
  "request_id": "uuid"
}
```

Error responses:

```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "...",
    "details": []
  },
  "request_id": "uuid"
}
```

---

## Core Engineering Principles

### Feature-First Architecture

Each domain (`auth`, `interview`, `reports`, `sessions`, etc.) is a self-contained package with its own models, schemas, routes, services, repositories, and tests. Cross-feature dependencies are explicit and unidirectional.

```python
# Example: features/auth/ owns EVERYTHING for auth
features/auth/
├── routes.py          # FastAPI router
├── services.py        # Business logic
├── repositories.py    # Data access
├── schemas.py         # Pydantic request/response models
├── guard.py           # Auth guards (get_current_user, RoleChecker)
├── dependencies.py    # DI wiring
├── domain/            # Domain models
├── jwt/               # JWT sub-module (config, service, blacklist)
└── password/          # Password hashing sub-module
```

### Key Patterns

<details>
<summary><strong>Repository Pattern</strong> — Data access abstraction</summary>

```python
class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def find_by_email(self, email: str) -> User | None:
        ...

    async def create_user(self, data: dict) -> User:
        ...
```
</details>

<details>
<summary><strong>Service Layer</strong> — Business logic separated from HTTP</summary>

```python
class InterviewService:
    def __init__(self, repository: InterviewRepository) -> None:
        self._repo = repository

    async def create_interview(self, user_id: UUID, request: CreateInterviewRequest) -> InterviewResponse:
        # Validates free-tier limits, deduplicates, persists snapshot
        ...
```
</details>

<details>
<summary><strong>Dependency Injection</strong> — Testable components via FastAPI Depends</summary>

```python
async def get_interview_service(
    repository: InterviewRepository = Depends(get_interview_repository),
) -> InterviewService:
    return InterviewService(repository)
```
</details>

<details>
<summary><strong>Async-First</strong> — Non-blocking I/O throughout</summary>

All database operations use SQLAlchemy async session. AI provider calls, WebSocket message handling, and background tasks all use asyncio. The code execution queue uses `asyncio.Semaphore` for concurrency control.
</details>

<details>
<summary><strong>Modular Monolith</strong> — Microservice-ready boundaries without the operational cost</summary>

Feature modules are physically separated (own directory, own dependencies) but deployed as a single process. This gives clean boundaries for future extraction into microservices without paying the operational cost today.
</details>

---

## Testing

Results from a clean checkout on 31 December 2026, using Python 3.13, Node 22, PostgreSQL 16 and Redis 7.

| Suite | Command | Result |
| --- | --- | --- |
| Backend | `uv run pytest --ignore=tests/test_e2e_evaluation.py` | 622 passed |
| Rate limiting and storage | `uv run pytest core/tests` | 7 passed |
| Frontend | `pnpm --filter @tayari/web test` | 99 passed |
| Python lint and types | `uv run ruff check .` and `uv run mypy .` | No issues |
| Browser flows | `pnpm test:e2e` | 8 Playwright tests, not part of this run |

The backend suite covers auth, session ownership, the state machine, token and cost caps, the code judge and background jobs. The [CI badge](https://github.com/Mahnoor-Zaffar/Tayari.ai/actions/workflows/ci.yml) shows the current state of `main`.

### Running tests

The backend tests need PostgreSQL and Redis:

```bash
docker compose -f infrastructure/docker-compose.yml up -d db redis

cd apps/api
export DATABASE_URL=postgresql+asyncpg://tayari:tayari_dev@localhost:5432/tayari
export REDIS_URL=redis://localhost:6379/0
export JWT_SECRET_KEY=$(openssl rand -hex 32)
export ENVIRONMENT=test
export TAYARI_SANDBOX_USE_DOCKER=false   # unsandboxed runner, tests only

uv sync --all-extras
uv run alembic upgrade head
uv run pytest --ignore=tests/test_e2e_evaluation.py
uv run pytest core/tests                 # not collected by the default run
```

From the repository root:

```bash
pnpm --filter @tayari/web test
cd apps/web && pnpm test:e2e             # needs running servers
```

### Pre-commit Hooks

On every `git commit`, the following run automatically via Husky + lint-staged:

1. **Prettier** — formats TypeScript, JavaScript, JSON, Markdown files
2. **Ruff** — lints and formats Python files (`ruff check --fix` + `ruff format`)
3. **pytest** — runs Python tests if any Python files changed

---

## Performance

These numbers measure the API itself. The AI provider is a mock, so **model latency is not included** and will dominate a real interview.

| Workload | p50 | p95 | p99 | Throughput |
| --- | ---: | ---: | ---: | ---: |
| WebSocket answer to next question, 20 live interviews | 0.73 ms | 1.25 ms | 6.09 ms | |
| `GET /api/v1/dashboard`, 1 client | 7.99 ms | 9.87 ms | 10.98 ms | 120 req/s |
| `GET /api/v1/dashboard`, 20 clients | 124.52 ms | 200.17 ms | 222.88 ms | 152 req/s |
| `GET /health`, 1 client | 1.50 ms | 1.99 ms | 2.62 ms | 643 req/s |

Second of three runs on 31 December 2026: one uvicorn worker, 2 vCPU at 2.6 GHz, Python 3.13, PostgreSQL 16, with the client on the same machine. The dashboard user had 100 completed interviews. Each HTTP row is 1,000 requests; the WebSocket row is 400 turns.

- **A turn is cheap** because live session state stays in memory.
- **The dashboard is the first bottleneck.** One worker levels off near 150 requests per second, and at 20 clients its p95 sits right at the 200 ms target in the [PRD](02_PRD.md). Across the three runs it ranged from 140 ms to 200 ms.

Reproduce it with [`apps/api/scripts/benchmark.py`](apps/api/scripts/benchmark.py). It only runs against a database whose name ends in `_bench`:

```bash
docker compose -f infrastructure/docker-compose.yml exec db createdb -U tayari tayari_bench

cd apps/api
export DATABASE_URL=postgresql+asyncpg://tayari:tayari_dev@localhost:5432/tayari_bench
uv run alembic upgrade head
uv run python scripts/benchmark.py       # JSON output, --help for options
```

---

## Docker

### Development (docker-compose)

The `infrastructure/docker-compose.yml` provides all services for local development:

| Service | Image | Ports | Purpose |
|---------|-------|-------|---------|
| `db` | postgres:17-alpine | 5432 | Primary database |
| `redis` | redis:7-alpine | 6379 | Cache + job store |
| `minio` | minio/minio | 9000 (API), 9001 (Console) | S3-compatible storage |
| `api` | Build from `apps/api/Dockerfile.dev` | 8000 | FastAPI with hot-reload |
| `web` | Build from `apps/web/Dockerfile.dev` | 3000 | Next.js with hot-reload |

Start all services:

```bash
docker compose -f infrastructure/docker-compose.yml up -d
```

### Production

Production Dockerfiles are available for both services:

| Service | Dockerfile | Base Image | Notes |
|---------|-----------|------------|-------|
| **API** | `apps/api/Dockerfile` | python:3.13-slim | Single-stage, `uv sync --no-dev`, HEALTHCHECK |
| **Web** | `apps/web/Dockerfile` | node:22-alpine | Multi-stage, Next.js build then minimal runner |

The `infrastructure/traefik/` directory contains a Traefik v3 reverse proxy configuration with automatic Let's Encrypt TLS for production deployments.

---

## CI/CD

### CI Pipeline (`.github/workflows/ci.yml`)

Triggers on push/PR to `main` and `feature/**` branches:

```mermaid
flowchart LR
    Push --> Lint[Lint & TypeCheck]
    Push --> JSTests[JS Tests]
    Push --> PyTests[Python Tests]
    Lint --> Build[Build]
    Build --> Deploy[Deploy]
    
    subgraph Lint [Lint & TypeCheck]
        Ruff[Ruff] --> ESLint[ESLint]
        ESLint --> MyPy[MyPy]
        MyPy --> TSC[TypeScript]
    end
    
    subgraph JSTests [JS Tests]
        Vitest[Vitest]
    end
    
    subgraph PyTests [Python Tests]
        Pytest[Pytest]
        Pg[PostgreSQL 17]
        Redis[Redis 7]
    end
```

| Job | Tools | Purpose |
|-----|-------|---------|
| `lint-and-typecheck` | ruff, mypy, eslint, tsc | Static analysis + type checking |
| `js-tests` | vitest | Frontend unit tests |
| `python-tests` | pytest (with PostgreSQL + Redis containers) | Backend tests |
| `build` | next build | Frontend production build + performance budget |
| `docker` | Docker Buildx | Production image build (API + Web) |

### Deployment

The stack deploys to **$0/month** hosting within provider free-tier limits and
for **personal / non-commercial use**:

- **Frontend (Next.js)** → **Vercel** Hobby (free; personal, non-commercial
  only), root directory `apps/web`
- **Backend (FastAPI + Redis + Postgres)** → **Google Cloud `e2-micro`**
  (Always Free: one instance, ≤30 GB disk, ≤1 GB egress/mo — costs accrue
  beyond these limits) via `infrastructure/docker-compose.prod.yml`
  (Traefik = TLS; embedded Redis; `postgres:17` in a volume)
- **Self-hosted (whole stack)**: **Coolify** on any 2–4 GB VPS via
  `infrastructure/docker-compose.coolify.yml` — see
  [`infrastructure/COOLIFY.md`](infrastructure/COOLIFY.md)
- **CI**: runs all checks. Its deploy job is a placeholder, so deployment is manual

---

## Roadmap

### Phase 1 ✅ (Current)

- [x] Email/password authentication with JWT refresh rotation
- [x] Three interview modalities (coding, system-design, behavioral)
- [x] Real-time AI interviewer with token streaming
- [x] Deepgram voice integration
- [x] Post-interview evaluation with dimension scoring
- [x] Dashboard with stats and activity tracking
- [x] Resume and job description upload
- [x] Session reconnection and resilience
- [x] Background evaluation via APScheduler
- [x] Docker Compose development environment
- [x] Sentry error monitoring
- [x] S3-compatible file storage
- [x] Redis-backed JWT blacklist
- [x] Admin user management
- [x] E2E test suite

### Phase 2 🔜

- [ ] Stripe billing integration
- [ ] Advanced analytics dashboard
- [ ] Interview replay (full session playback)
- [ ] Team / organization accounts
- [ ] Custom prompt management UI
- [ ] Multi-agent interview panels

### Phase 3 🚀

- [ ] Video interview support
- [ ] Real-time collaborative whiteboard
- [ ] Interview question bank with community contributions
- [ ] API for third-party integrations
- [ ] AI-powered interview question generation
- [ ] Performance benchmarking against industry standards

---

## Contributing

Contributions are welcome. Please follow these guidelines:

1. **Branch**: Create a feature branch from `main`
2. **CI**: All checks must pass before merging
3. **Commits**: Use conventional commit messages (`feat:`, `fix:`, `docs:`, `chore:`, etc.)
4. **Tests**: Add tests for new functionality
5. **Lint**: Run `pnpm lint` and fix any issues before pushing
6. **Review**: Open a pull request with a clear description of changes

### Development Workflow

```bash
# Create a feature branch
git checkout -b feature/my-feature

# Make changes, add tests, commit
git add .
git commit -m "feat: my feature description"

# Push and open a PR
git push -u origin feature/my-feature
```

### Code Style

- **Python**: Follow ruff rules (E, F, I, N, W, UP), line length 120, target Python 3.13
- **TypeScript/React**: ESLint with `@next/next` plugin, Prettier formatting
- **Imports**: Use absolute imports (`@/` for frontend, module paths for backend)
- **Typing**: Strict mode in both mypy (Python) and TypeScript

---

## License

This project is licensed under the MIT License.

---

<p align="center">
  Built with <a href="https://pnpm.io/">pnpm</a>, <a href="https://turbo.build/repo">Turborepo</a>, <a href="https://fastapi.tiangolo.com/">FastAPI</a>, and <a href="https://nextjs.org/">Next.js</a>
</p>
