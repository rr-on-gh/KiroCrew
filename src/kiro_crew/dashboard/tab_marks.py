"""What a new tab of a closed chat takes from that chat's saved line as its own.

The metadata line holds the pin, the tags, the colour and the auto-compact threshold as
the tab's own settings, not the conversation's: across live tabs on one conversation they stay per tab. A
binder that mints a tab for a closed chat and reads its line by hand, instead of
through the codec's restore (the workflow result tab, a re-minted cron tab), seeds
them here, or the tab's first full save writes the line without them.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from kiro_crew.dashboard.chat_utils import effective_session_key
from kiro_crew.dashboard.slot_persistence import metadata_codec as codec

#: The codec readers of the tab's own marks, which validate each value as a restore does.
_MARK_READERS = (
    codec._read_pinned,
    codec._read_tags,
    codec._read_color_index,
    codec._read_color_hex,
    codec._read_autocompact_pct,
)


def seed_tab_marks(state: Any, slot: Any, meta: Mapping[str, Any]) -> None:
    """Give the just-minted *slot* the marks (and threshold) of the READABLE line *meta*."""
    purpose = codec.Restore(name=slot.key)
    line = dict(meta)
    read = codec._Read(
        state=state,
        slot=slot,
        meta=line,
        purpose=purpose,
        applied=codec.AppliedMeta(state=state, slot=slot, purpose=purpose, meta=line),
    )
    for reader in _MARK_READERS:
        reader(read)
    if slot.autocompact_pct is not None and getattr(state, "sessions", None):
        # The session manager's override, as the codec's restore sets it at the end.
        state.sessions.set_autocompact_pct(effective_session_key(slot), slot.autocompact_pct)
