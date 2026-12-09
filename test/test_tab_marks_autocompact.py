"""A tab minted for a closed chat takes the saved auto-compact threshold (#49183)."""

from __future__ import annotations

from typing import Any

from channel_folders_helpers import (  # noqa: F401 -- the fixture is requested by name
    dashboard_state_fixture,
)

from kiro_crew.dashboard import channel_slots
from kiro_crew.dashboard.chat_utils import effective_session_key
from kiro_crew.dashboard.tab_marks import seed_tab_marks


def test_seed_tab_marks_carries_the_threshold_to_the_slot_and_the_session(
    dashboard_state: Any,
) -> None:
    dashboard_state.push_slots_update = lambda: None
    info = {"key": "discord:kirocrew:direct:U9", "title": "", "modified": 0.0}
    slot = channel_slots.surface_channel_session(dashboard_state, info, {}, [])
    assert slot is not None
    slot.autocompact_pct = None
    seed_tab_marks(dashboard_state, slot, {"autocompact_pct": 60.0})
    assert slot.autocompact_pct == 60.0
    dashboard_state.sessions.set_autocompact_pct.assert_called_with(
        effective_session_key(slot), 60.0
    )
