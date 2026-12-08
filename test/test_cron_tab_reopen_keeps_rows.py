"""A reopened cron tab keeps each row's own time and a repeated message."""

from kiro_crew.dashboard.cron_inject import hydrate_slot_from_history


class _Slot:
    def __init__(self):
        self.messages = []

    def append(self, role, content, cls, broadcast=True, meta=None, mint_mid=True, ts=""):
        self.messages.append({"role": role, "content": content, "ts": ts})


def test_replay_keeps_ts_and_repeats():
    slot = _Slot()
    rows = [
        {"role": "user", "content": "yes", "ts": "2026-12-01T10:00:00"},
        {"role": "assistant", "content": "ok", "ts": "2026-12-01T10:01:00"},
        {"role": "user", "content": "yes", "ts": "2026-12-02T10:00:00"},
    ]
    hydrate_slot_from_history(slot, rows)
    assert [(m["content"], m["ts"]) for m in slot.messages] == [
        ("yes", "2026-12-01T10:00:00"),
        ("ok", "2026-12-01T10:01:00"),
        ("yes", "2026-12-02T10:00:00"),
    ]
