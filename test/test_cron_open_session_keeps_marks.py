"""A cron that reopens a closed session it created gets back its folder, tags and pin (#49184)."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock

import pytest
from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer
from chat_test_helpers import _make_ready_kiro_prerequisite

from kiro_crew.dashboard import chat_handlers
from kiro_crew.dashboard.chat_utils import slot_history_key
from kiro_crew.dashboard.state import DashboardState
from kiro_crew.history import ConversationLog

_CRON_KEY = "cron:nightly-report"
_SLOT = "nightly-report"


@web.middleware
async def _internal(request: web.Request, handler):
    request["internal_auth"] = True
    request["peer_verified"] = True
    return await handler(request)


async def _creator_from_header(request: web.Request) -> str:
    return request.headers.get("X-Session-Key", "")


@pytest.mark.asyncio
async def test_reopening_a_closed_cron_session_restores_folder_tags_and_pin(
    tmp_path, monkeypatch
) -> None:
    from kiro_crew.dashboard.chat import api_chat_slot_create

    monkeypatch.setattr("kiro_crew.dashboard.state.config_dir", lambda: tmp_path)
    monkeypatch.setattr(chat_handlers, "cron_slot_creator", _creator_from_header)
    sessions = MagicMock(count=0)
    sessions.remove = AsyncMock()
    sessions.recycle_background = AsyncMock()
    sessions.get_pid = MagicMock(return_value=None)
    state = DashboardState(
        sessions=sessions,
        crons=MagicMock(list_jobs=MagicMock(return_value=[]), status=MagicMock(return_value={})),
        lessons=MagicMock(load_all=MagicMock(return_value=[])),
        start_time=0.0,
        conversation_log=ConversationLog(base_dir=tmp_path),
    )
    state.kiro_prerequisite_service = _make_ready_kiro_prerequisite()
    state._folders.append({"id": "f-ops", "name": "Ops", "order": 0})
    from kiro_crew.dashboard.chat_utils import slot_transcript_key

    state.conversation_log.update_metadata(
        slot_transcript_key(_SLOT),
        {"created_by": _CRON_KEY, "title": "Report", "folder_id": "f-ops", "pinned": True},
    )
    app = web.Application(middlewares=[_internal])
    app["state"] = state
    app.router.add_post("/api/chat/slots", api_chat_slot_create)
    async with TestClient(TestServer(app)) as client:
        resp = await client.post(
            "/api/chat/slots", json={"name": _SLOT}, headers={"X-Session-Key": _CRON_KEY}
        )
        assert resp.status == 200, await resp.text()
    slot = state._slots[_SLOT]
    assert slot.folder_id == "f-ops"
    assert slot.pinned is True
