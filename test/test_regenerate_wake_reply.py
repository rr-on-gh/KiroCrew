"""Regenerate on the reply to a monitor wake or sub-agent result re-runs nothing (#49261)."""

from __future__ import annotations

import copy
from unittest.mock import AsyncMock, patch

import pytest
from aiohttp.test_utils import TestClient, TestServer
from chat_test_helpers import _make_app, _make_state


@pytest.mark.asyncio
@pytest.mark.parametrize("role", ["nudge", "subagent"])
async def test_regenerate_refuses_the_reply_to_a_wake_and_keeps_every_row(
    tmp_path, monkeypatch, role
) -> None:
    monkeypatch.setattr("kiro_crew.dashboard.state.config_dir", lambda: tmp_path)
    state = _make_state(tmp_path)
    slot = state.get_or_create_slot("s1")
    slot.append("user", "watch PR 812 and tell me when CI is green")
    slot.append("assistant", "Watching it.")
    slot.append(role, "wake", "msg msg-sys")
    slot.append("assistant", "CI is still running.")
    slot.drain()
    before = copy.deepcopy(slot.messages)
    run_chat = AsyncMock()

    with patch("kiro_crew.dashboard.chat_regenerate._run_chat", new=run_chat):
        async with TestClient(TestServer(_make_app(state))) as client:
            resp = await client.post("/api/chat/slots/s1/regenerate")
            body = await resp.json()

    assert resp.status == 400, body
    assert body["code"] == "automated_turn_reply"
    run_chat.assert_not_called()
    assert slot.messages == before
