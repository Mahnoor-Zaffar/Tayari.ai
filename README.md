<div align="center">

<img src="apps/web/public/logo.png" alt="" width="84" />

# Tayari.ai

**Practice technical interviews with an AI interviewer that asks, listens, follows up and scores you with evidence.**

[Website](https://tayariai.netlify.app/) · [Case study](https://www.mahnoorzaffar.dev/#case-tayari-ai) · [Run it locally](#run-it-locally) · [Architecture](#architecture) · [Known limits](#known-limits)

[![CI](https://github.com/Mahnoor-Zaffar/Tayari.ai/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Mahnoor-Zaffar/Tayari.ai/actions/workflows/ci.yml)
![Python 3.13](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Next.js 15](https://img.shields.io/badge/Next.js-15-000?logo=nextdotjs)
![PostgreSQL 17](https://img.shields.io/badge/PostgreSQL-17-4169E1?logo=postgresql&logoColor=white)

<img src="assets/readme/interview-room.png" alt="A live behavioral interview: the interviewer's current question, the running transcript and the answer box" width="860" />

</div>

## What it does

"Tayari" is Urdu for preparation. You pick a role, company and level, and add a résumé or job description if you have one. The interviewer builds its questions from that, reacts to your answers, and hands you a scored report at the end.

The model is the easy part. The engineering is in everything around it: keeping a live conversation going when a socket drops, capping what one interview can spend, running strangers' code safely, and never showing a score the system can't stand behind.

| Format | What you get | Status |
| --- | --- | --- |
| **Behavioral** | Typed or spoken conversation with follow-up questions, hints, pause and notes | Works from first question to report |
| **Coding** | Problem statement, editor, hidden tests in 7 languages, and a report on your last submission | No back-and-forth with the interviewer yet |
| **System design** | Opening question and whiteboard | Preview: the whiteboard isn't scored yet |

<table>
  <tr>
    <td width="50%" valign="top"><img src="assets/readme/coding-room.png" alt="Coding interview with a problem, the interviewer's question, an editor and 7 of 7 tests passing" /></td>
    <td width="50%" valign="top"><img src="assets/readme/report.png" alt="Interview report with an overall score, a hire verdict, scored dimensions, strengths and improvements" /></td>
  </tr>
  <tr>
    <td align="center"><sub>Coding room</sub></td>
    <td align="center"><sub>Scored report</sub></td>
  </tr>
</table>

<sub>Screenshots are from a local run using the built-in mock AI, so the questions and scores are sample data.</sub>

## Run it locally

You need Docker, Node.js 22, pnpm 9 and [uv](https://docs.astral.sh/uv/). **No API keys are required:** without them, a mock interviewer runs the whole flow.

```bash
git clone https://github.com/Mahnoor-Zaffar/Tayari.ai.git
cd Tayari.ai

# 1. Database and cache
docker compose -f infrastructure/docker-compose.yml up -d db redis

# 2. API
cp apps/api/.env.example apps/api/.env
cd apps/api
uv sync --all-extras
uv run alembic upgrade head
uv run python scripts/seed.py
cd ../..

# 3. Web app and API together
pnpm install
TAYARI_SANDBOX_USE_DOCKER=false pnpm dev
```

Open <http://localhost:3000>, create an account and start a behavioral interview. API docs are at <http://localhost:8000/docs>.

> [!WARNING]
> `TAYARI_SANDBOX_USE_DOCKER=false` runs submitted code directly on your machine, without isolation. Use it only for your own code. Production refuses to run code this way.

Add `OPENAI_API_KEY` to `apps/api/.env` for real interviews and `DEEPGRAM_API_KEY` for voice input. Every setting is in the [development guide](DEVELOPMENT.md).

## Architecture

One FastAPI process owns the live interviews. Anything that must outlive that process is stored in PostgreSQL, Redis or object storage.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/architecture-dark.svg" />
  <img src="assets/readme/architecture-light.svg" alt="Architecture: the browser talks to a FastAPI process over WebSocket, HTTPS and an audio stream. An interview turn goes through the session socket, session manager, orchestrator and model gateway to OpenAI or OpenRouter. Code runs in a Docker sandbox. State is stored in PostgreSQL, Redis and object storage." />
</picture>

### One interview turn

```mermaid
sequenceDiagram
    autonumber
    participant B as Browser
    participant S as Session socket
    participant O as Orchestrator
    participant M as Model

    B->>S: session.join with access token
    S->>S: verify token and session owner
    S-->>B: session.connected, current question
    B->>S: user.answer
    S->>S: rate limit, clean the text
    S->>O: process answer
    alt Budget and questions left
        O->>M: conversation so far
        M-->>O: next question
        O-->>B: ai.question
    else Limit reached or model failed
        O-->>B: session.completed
        S->>S: queue the evaluation in PostgreSQL
    end
```

### From answers to a score

```mermaid
flowchart LR
    A["Transcript"] --> C["Clean and redact<br/>emails, phones, links"]
    B["Last code submission<br/>and test results"] --> D
    C --> D["Evaluator for<br/>the interview type"]
    C --> E["Communication<br/>evaluator"]
    D --> F["Weighted score<br/>and verdict"]
    E --> F
    F --> G["Validate"] --> H[("PostgreSQL")]
    D -. "3 failed tries each" .-> X["Stored as failed,<br/>with no score"]
    E -.-> X
```

Evaluators return scores with evidence. Plain code does the weighting, verdict and recommendations, so that part is predictable and testable. If one evaluator fails, the report uses the other. If both fail, you're told the interview couldn't be scored.

## Design decisions

Each of these had a reasonable alternative.

**Live state in memory, on one worker.** A turn needs no database or Redis read to find its conversation, which keeps the code simple and the overhead under 2 ms at p95. The price is no horizontal scaling: sessions would have to move to Redis, or be pinned to a worker, before adding a second one.

**Modular monolith.** Each feature owns its routes, service, repository and tests, but they all ship as one process. One person can run and debug it. The code judge would be the first part to split out, because it has a different risk profile.

**Authentication in the first socket message.** Browsers can't set headers on a WebSocket, and a token in the URL ends up in logs. The socket is accepted first, then closed unless its first message is a valid `session.join` from the session's owner.

**Hard budget per interview.** An interview stops calling the interviewer model at 10,000 tokens or $0.30, whichever comes first, then wraps up politely. A long conversation may end early, but a runaway one can't surprise you with a bill.

**Evaluation as a stored job.** Scoring is slow and can fail, so it runs after the interview from a job kept in PostgreSQL. Queued work survives a restart of up to five minutes, though the report arrives a little later.

## When things break

| Failure | What happens |
| --- | --- |
| The connection drops | The browser retries up to 10 times with increasing, randomized waits. On return, the server sends the current question again |
| The model fails on the first question | A fixed opening question is used |
| The model fails mid-interview | The interview wraps up and still gets evaluated |
| Evaluation fails | Three tries per evaluator, then it's stored as `failed` with no score |
| Redis is down | Rate limits fall back to memory. Revoked access tokens work until they expire |
| Docker is missing in production | Code execution is refused. It never falls back to running without isolation |
| The server restarts | Evaluations still waiting in the queue run if it's back within five minutes. Live interviews can be rejoined, but lose their earlier conversation |

## Security

- **Untrusted code** runs in a container with no network, no Linux capabilities, a read-only filesystem, a 50-process limit and a memory cap.
- **Access checks** happen in the service layer, so REST and WebSocket calls share them. [Regression tests](apps/api/features/sessions/tests/test_session_idor.py) try to open other people's sessions.
- **Refresh tokens** rotate on every use. Reusing an old one revokes the whole family.
- **Login attempts** are limited to 5 per account and 20 per address in 15 minutes.
- **Startup stops** in production if the signing secret is weak or CORS allows `localhost` or `*`.
- **Secret scanning** runs in CI on every pull request that changes code.

## Measured results

The mock AI was used here, so these numbers show the platform's own overhead. In a real interview, the model's response time dominates.

| Workload | p50 | p95 | p99 |
| --- | ---: | ---: | ---: |
| Answer to next question, 20 live interviews | 0.73 ms | 1.25 ms | 6.09 ms |
| Dashboard, 1 client | 7.99 ms | 9.87 ms | 10.98 ms |
| Dashboard, 20 clients | 124.52 ms | 200.17 ms | 222.88 ms |

The dashboard is the first bottleneck: one worker levels off near 150 requests per second.

<sub>Measured 31 December 2026 on 2 vCPUs, one worker, client on the same machine. [Method and how to reproduce](DEVELOPMENT.md#benchmarks).</sub>

**Tests:** 636 backend and 101 frontend tests passed on 2 January 2027, with Ruff, mypy, ESLint and TypeScript clean. CI runs them against real PostgreSQL and Redis.

## Known limits

- **The interviewer can't be answered in coding and system design rooms.** The server supports it, but those screens have no answer box yet.
- **The clock doesn't end an interview.** It ends at the question limit, the budget limit, or when you press End.
- **Scores haven't been compared with human interviewers.** Treat them as practice feedback, not a hiring signal.
- **Sandbox images aren't in this repository.** Isolated execution needs a `tayari-runner-<language>` image for each language, and CI tests the judge without isolation.
- **Model calls have no circuit breaker or custom timeout,** so a stalled provider can hold up a candidate's turn.
- **Prompt injection is reduced, not solved.** A candidate can still try to talk the evaluator into a better score.
- **Payments aren't connected.** The billing module is a placeholder.

## Find your way around

```text
apps/
  api/                 FastAPI backend
    ai/                model gateway, audio, and the live interview engine in ai/realtime
    evaluation/        evaluators, scoring, validation
    features/          auth, interview, sessions, reports, code, voice, dashboard and more
    judge/             code execution and the sandbox
    workers/           background evaluation jobs
  web/                 Next.js front end, organized by the same features
packages/
  prompts/             interviewer and evaluator prompts, as Markdown
  types/ ui/ config/   shared schemas, components and tooling
infrastructure/        Docker Compose files, Traefik, deployment guide
```

Good places to start reading: [`orchestrator.py`](apps/api/ai/realtime/orchestrator.py) for the interview loop, [`pipeline.py`](apps/api/evaluation/pipeline.py) for scoring and [`sandbox.py`](apps/api/judge/sandbox.py) for code isolation.

**More docs:** [Development guide](DEVELOPMENT.md) · [Deploy with Coolify](infrastructure/COOLIFY.md) · [Product requirements](02_PRD.md)

---

<div align="center">

Designed and built by **Mahnoor Zaffar**, Backend & AI Engineer

[Portfolio](https://www.mahnoorzaffar.dev/) · [GitHub](https://github.com/Mahnoor-Zaffar) · [Email](mailto:mahnoor.zaffar.dev@gmail.com)

</div>
