"""A Telegram turn that raised writes the person's message and the error row."""

import asyncio
from types import SimpleNamespace
from unittest.mock import MagicMock

from kiro_crew.telegram.dispatch import turn_engine


def test_failed_turn_writes_user_partial_and_error_rows():
    conv_log = MagicMock()
    conv_log.atomic_appends.return_value.__enter__ = lambda *a: None
    conv_log.atomic_appends.return_value.__exit__ = lambda *a: False
    me = SimpleNamespace(
        conv_log=conv_log,
        dashboard_state=None,
        _session_restricted=lambda key: asyncio.sleep(0, result=False),
    )
    me._persist_turn = lambda *a, **k: turn_engine._persist_turn(me, *a, **k)
    asyncio.run(
        turn_engine._record_failed_turn(me, "k", "hello", "half", "boom", False, None, [])
    )
    rows = [(c.args[1], c.args[2]) for c in conv_log.append.call_args_list]
    assert rows == [("user", "hello"), ("assistant", "half"), ("error", "boom")]
