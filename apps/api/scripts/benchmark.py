"""Benchmark the API's own overhead over real HTTP and WebSocket connections.

Starts one uvicorn worker, seeds one user with completed interviews, then
measures three workloads. The AI provider is the built-in mock, so results
exclude model latency by design.

Usage (from apps/api, against a migrated, disposable database):

    DATABASE_URL=postgresql+asyncpg://tayari:tayari_dev@localhost:5432/tayari_bench \
        uv run python scripts/benchmark.py

The database name must end in ``_bench`` so real data is never touched.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import platform
import secrets
import statistics
import subprocess
import sys
import time
import uuid
from pathlib import Path

API_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(API_ROOT))

DATABASE_URL = os.environ.get("DATABASE_URL", "")
if not DATABASE_URL.split("?")[0].endswith("_bench"):
    sys.exit("Refusing to run: DATABASE_URL must point to a database whose name ends in _bench")

# Settings are read at import time, so fix them before importing the app.
os.environ.update(
    ENVIRONMENT="test",
    JWT_ALGORITHM="HS256",
    JWT_SECRET_KEY=secrets.token_hex(32),
    OPENAI_API_KEY="",
)

import httpx  # noqa: E402
import websockets  # noqa: E402

import features.auth.models  # noqa: E402, F401
import features.reports.models  # noqa: E402, F401
from core.database import async_session, engine  # noqa: E402
from features.interview.models import Interview  # noqa: E402

PORT = 8399
BASE = f"http://127.0.0.1:{PORT}"
# The session socket allows 10 messages per second per connection.
TURN_PACING_S = 0.12


def summarize(samples_ms: list[float]) -> dict[str, float]:
    ordered = sorted(samples_ms)
    cuts = statistics.quantiles(ordered, n=100, method="inclusive")
    return {
        "samples": len(ordered),
        "p50_ms": round(cuts[49], 2),
        "p95_ms": round(cuts[94], 2),
        "p99_ms": round(cuts[98], 2),
    }


async def http_load(client: httpx.AsyncClient, path: str, requests: int, concurrency: int) -> dict[str, float]:
    samples: list[float] = []
    remaining = iter(range(requests))

    async def worker() -> None:
        for _ in remaining:
            started = time.perf_counter()
            response = await client.get(path)
            samples.append((time.perf_counter() - started) * 1000)
            response.raise_for_status()

    started = time.perf_counter()
    await asyncio.gather(*(worker() for _ in range(concurrency)))
    elapsed = time.perf_counter() - started
    return {**summarize(samples), "requests_per_s": round(requests / elapsed)}


async def seed(user_id: uuid.UUID, completed: int, pending: int) -> list[str]:
    def interview(status: str) -> Interview:
        return Interview(
            user_id=user_id,
            type="behavioral",
            company="Benchmark",
            role="Backend Engineer",
            experience_level="senior",
            duration_minutes=60,
            status=status,
        )

    async with async_session() as db:
        db.add_all(interview("completed") for _ in range(completed))
        ready = [interview("pending") for _ in range(pending)]
        db.add_all(ready)
        await db.commit()
        return [str(item.id) for item in ready]


async def interview_turns(client: httpx.AsyncClient, token: str, interview_id: str, turns: int) -> list[float]:
    """Join one session and time each answer until the next question arrives."""
    response = await client.post("/api/v1/sessions", json={"interview_id": interview_id})
    response.raise_for_status()
    session_id = response.json()["data"]["session_id"]
    samples: list[float] = []
    async with websockets.connect(f"ws://127.0.0.1:{PORT}/api/v1/sessions/{session_id}/ws") as socket:
        await socket.send(json.dumps({"type": "session.join", "payload": {"token": token}}))
        while json.loads(await socket.recv())["type"] != "session.connected":
            pass
        for turn in range(turns):
            started = time.perf_counter()
            await socket.send(json.dumps({"type": "user.answer", "payload": {"text": f"Answer {turn}"}}))
            while True:
                message = json.loads(await socket.recv())
                if message["type"] == "error":
                    raise RuntimeError(f"Server error: {message}")
                if message["type"] == "ai.question":
                    break
            samples.append((time.perf_counter() - started) * 1000)
            await asyncio.sleep(TURN_PACING_S)
    return samples


async def wait_until_ready(client: httpx.AsyncClient, server: subprocess.Popen) -> None:
    for _ in range(100):
        if server.poll() is not None:
            sys.exit("The API exited during startup. Is the database migrated?")
        try:
            if (await client.get("/health")).status_code == 200:
                return
        except httpx.TransportError:
            await asyncio.sleep(0.2)
    sys.exit("The API did not become ready")


async def run(args: argparse.Namespace) -> dict:
    server = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "main:app", "--port", str(PORT), "--log-level", "warning", "--no-access-log"],
        cwd=API_ROOT,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        limits = httpx.Limits(max_connections=args.concurrency)
        async with httpx.AsyncClient(base_url=BASE, timeout=30, limits=limits, trust_env=False) as client:
            await wait_until_ready(client, server)
            name = f"bench_{uuid.uuid4().hex[:12]}"
            signup = await client.post(
                "/api/v1/auth/signup",
                json={
                    "email": f"{name}@example.com",
                    "username": name,
                    "display_name": "Bench",
                    "password": uuid.uuid4().hex,
                },
            )
            signup.raise_for_status()
            data = signup.json()["data"]
            token = data["access_token"]
            client.headers["Authorization"] = f"Bearer {token}"
            interviews = await seed(uuid.UUID(data["user"]["id"]), args.interviews, args.sessions)

            results: dict[str, dict] = {}
            for path in ("/health", "/api/v1/dashboard"):
                await http_load(client, path, 100, 1)  # warm-up
                for concurrency in (1, args.concurrency):
                    results[f"GET {path} (concurrency {concurrency})"] = await http_load(
                        client, path, args.requests, concurrency
                    )
            batches = await asyncio.gather(*(interview_turns(client, token, i, args.turns) for i in interviews))
            results[f"WebSocket answer to next question ({args.sessions} live sessions)"] = summarize(
                [sample for batch in batches for sample in batch]
            )
            return results
    finally:
        server.terminate()
        server.wait(timeout=15)
        await engine.dispose()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--requests", type=int, default=1000, help="requests per HTTP workload")
    parser.add_argument("--concurrency", type=int, default=20)
    parser.add_argument("--interviews", type=int, default=100, help="completed interviews behind the dashboard")
    parser.add_argument("--sessions", type=int, default=20, help="simultaneous live interviews")
    parser.add_argument("--turns", type=int, default=20, help="answers per interview")
    args = parser.parse_args()

    results = asyncio.run(run(args))
    print(
        json.dumps(
            {
                "environment": {
                    "python": platform.python_version(),
                    "platform": platform.platform(),
                    "cpus": os.cpu_count(),
                    "ai_provider": "mock",
                },
                "parameters": vars(args),
                "results": results,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
