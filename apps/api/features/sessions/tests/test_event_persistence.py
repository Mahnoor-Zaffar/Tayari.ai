"""Lifecycle events must not tie up request-scoped database sessions."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from ai.realtime.event_dispatcher import EVENT_SESSION_CREATED
from features.sessions import dependencies


@pytest.fixture
def dispatcher(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(dependencies, "_dispatcher", None)
    monkeypatch.setattr(dependencies, "get_session_manager", MagicMock())
    return dependencies.get_event_dispatcher()


@pytest.mark.asyncio
async def test_requests_do_not_add_event_subscribers(dispatcher) -> None:
    for _ in range(50):
        await dependencies.get_session_service(db=MagicMock())

    for event_type in dependencies.PERSISTED_EVENTS:
        assert dispatcher._subscribers[event_type] == [dependencies.persist_event]


@pytest.mark.asyncio
async def test_each_event_uses_and_closes_its_own_database_session(dispatcher, monkeypatch) -> None:
    dependencies.get_session_manager.return_value.get_session.return_value.interview_id = str(uuid4())
    opened: list[AsyncMock] = []

    def open_session() -> AsyncMock:
        db = AsyncMock()
        db.add = MagicMock()
        db.execute.return_value = MagicMock(scalar_one_or_none=MagicMock(return_value=None))
        db.__aenter__.return_value = db
        opened.append(db)
        return db

    monkeypatch.setattr(dependencies, "async_session", open_session)
    await dispatcher.emit("session-1", EVENT_SESSION_CREATED)
    await dispatcher.emit("session-1", EVENT_SESSION_CREATED)

    assert len(opened) == 2
    for db in opened:
        db.add.assert_called_once()
        db.commit.assert_awaited_once()
        db.__aexit__.assert_awaited_once()
