"""A tab minted for a closed chat keeps its mute, colour and project (#49399, #49416, #49387, #49458)."""

from __future__ import annotations

from typing import Any

from channel_folders_helpers import (  # noqa: F401 -- the fixture is requested by name
    dashboard_state_fixture,
)

from kiro_crew.dashboard import channel_slots
from kiro_crew.dashboard.tab_marks import seed_tab_marks

_LINE = {
    "muted": True,
    "mutes_opened": True,
    "color_index": 3,
    "color_hex": "#aabbcc",
    "project": "/work/repo",
    "project_picked": True,
}


def _fresh_slot(state: Any, key: str = "discord:kirocrew:direct:U9") -> Any:
    state.push_slots_update = lambda: None
    slot = channel_slots.surface_channel_session(
        state, {"key": key, "title": "", "modified": 0.0}, {}, []
    )
    assert slot is not None
    return slot


def test_seed_tab_marks_carries_mute_colour_and_project(dashboard_state: Any) -> None:
    slot = _fresh_slot(dashboard_state)
    seed_tab_marks(dashboard_state, slot, _LINE)
    assert slot.muted and slot.mutes_opened
    assert (slot.color_index, slot.color_hex) == (3, "#aabbcc")
    assert slot.project == "/work/repo" and slot._project_picked


def test_a_line_without_the_marks_leaves_the_defaults(dashboard_state: Any) -> None:
    slot = _fresh_slot(dashboard_state)
    seed_tab_marks(dashboard_state, slot, {})
    assert not slot.muted and not slot.mutes_opened
    assert slot.color_index is None and not slot.project


def test_surfacing_a_channel_conversation_keeps_its_mute_and_colour(dashboard_state: Any) -> None:
    dashboard_state.push_slots_update = lambda: None
    info = {"key": "slack:T1:C1:thread9", "title": "", "modified": 0.0}
    slot = channel_slots.surface_channel_session(dashboard_state, info, dict(_LINE), [])
    assert slot is not None
    assert slot.muted and slot.mutes_opened
    assert (slot.color_index, slot.color_hex) == (3, "#aabbcc")
