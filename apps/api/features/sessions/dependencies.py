"""Session feature dependency injection.

Wires the runtime modules (session manager, event dispatcher,
heartbeat monitor) into the service layer.
"""

from __future__ import annotations

import logging
from uuid import UUID

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ai.gateway import get_model_gateway
from ai.realtime.event_dispatcher import (
    EVENT_SESSION_COMPLETED,
    EVENT_SESSION_COMPLETING,
    EVENT_SESSION_CREATED,
    EVENT_SESSION_FAILED,
    EVENT_SESSION_PAUSED,
    EVENT_SESSION_RESUMED,
    EVENT_SESSION_STARTED,
    EventDispatcher,
)
from ai.realtime.heartbeat import HeartbeatMonitor
from ai.realtime.prompt_builder import PromptBuilder
from ai.realtime.session_manager import SessionManager
from core.database import async_session, get_db
from features.interview.repository import InterviewRepository
from features.sessions.repository import SessionRepository
from features.sessions.service import SessionService

logger = logging.getLogger(__name__)

PERSISTED_EVENTS = (
    EVENT_SESSION_CREATED,
    EVENT_SESSION_STARTED,
    EVENT_SESSION_PAUSED,
    EVENT_SESSION_RESUMED,
    EVENT_SESSION_COMPLETING,
    EVENT_SESSION_COMPLETED,
    EVENT_SESSION_FAILED,
)

# ── Singleton instances ──────────────────────────────────────────────────────

_dispatcher: EventDispatcher | None = None
_heartbeat: HeartbeatMonitor | None = None
_session_manager: SessionManager | None = None


def get_event_dispatcher() -> EventDispatcher:
    global _dispatcher
    if _dispatcher is None:
        _dispatcher = EventDispatcher()
        for event_type in PERSISTED_EVENTS:
            _dispatcher.subscribe(event_type, persist_event)
    return _dispatcher


async def persist_event(session_id: str, event_type: str, payload: dict) -> None:
    """Store one lifecycle event in its own short database transaction.

    The dispatcher outlives every request, so this must never hold a
    request-scoped database session: one captured here is never returned to
    the pool.
    """
    session = get_session_manager().get_session(session_id)
    if session is None:
        return
    try:
        async with async_session() as db:
            repo = SessionRepository(db)
            await repo.create_event(
                session_id=session_id,
                interview_id=UUID(session.interview_id),
                event_type=event_type,
                payload=payload,
                sequence=await repo.get_latest_sequence(session_id) + 1,
            )
            await db.commit()
    except Exception as exc:
        logger.error("Failed to persist event: %s (session=%s)", exc, session_id[:8])


def get_heartbeat_monitor() -> HeartbeatMonitor:
    global _heartbeat
    if _heartbeat is None:
        dispatcher = get_event_dispatcher()
        _heartbeat = HeartbeatMonitor(dispatcher)
        _heartbeat.start()
    return _heartbeat


def get_session_manager() -> SessionManager:
    global _session_manager
    if _session_manager is None:
        dispatcher = get_event_dispatcher()
        heartbeat = get_heartbeat_monitor()
        prompt_builder = PromptBuilder()

        ai_provider = get_model_gateway()
        _session_manager = SessionManager(
            dispatcher=dispatcher,
            heartbeat_monitor=heartbeat,
            prompt_builder=prompt_builder,
            ai_provider=ai_provider,
        )
    return _session_manager


# ── Request-scoped dependencies ──────────────────────────────────────────────


async def get_session_service(
    db: AsyncSession = Depends(get_db),
) -> SessionService:
    """Request-scoped SessionService with singleton runtime."""
    manager = get_session_manager()
    dispatcher = get_event_dispatcher()
    session_repo = SessionRepository(db)
    interview_repo = InterviewRepository(db)
    return SessionService(
        session_manager=manager,
        event_dispatcher=dispatcher,
        session_repo=session_repo,
        interview_repo=interview_repo,
    )
