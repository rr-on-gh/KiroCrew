"""A fresh cron tab's History copy owns the pictures it shows (#49390)."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import pytest
from chat_test_helpers import _make_state

from kiro_crew.chat_attachments import attachments_dir
from kiro_crew.cron import CronJob
from kiro_crew.dashboard import cron_inject
from kiro_crew.history import _safe_key

JOB_ID = "pic-job"
KEY = f"cron:{JOB_ID}"


@pytest.mark.asyncio
async def test_the_history_copy_survives_the_jobs_chat_delete(
    tmp_path: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    state = _make_state(tmp_path)
    state.push_slots_update = lambda: None  # type: ignore[method-assign]
    monkeypatch.setattr(cron_inject, "cron_tab_workspace", lambda job: "")
    monkeypatch.setattr("kiro_crew.history._sessions_dir", lambda: tmp_path)
    own = attachments_dir(tmp_path, _safe_key(KEY))
    own.mkdir()
    (own / "abc-chart.png").write_bytes(b"\x89PNG\r\n\x1a\nchart")
    rows = [
        {"role": "user", "content": "go", "ts": "2026-11-01T00:00:01"},
        {
            "role": "assistant",
            "content": f"![chart]({own / 'abc-chart.png'})",
            "ts": "2026-11-01T00:00:02",
        },
    ]
    meta = {
        "_type": "metadata",
        "created_at": "2026-11-01T00:00:00",
        "closed": True,
        "closed_id": "c1",
        "person_close_id": "c1",
    }
    (tmp_path / f"{_safe_key(KEY)}.jsonl").write_text(
        "\n".join(json.dumps(x) for x in [meta, *rows]) + "\n", encoding="utf-8"
    )

    job = CronJob(id=JOB_ID, name="pics", message="go", on_tab_close="fresh")
    await cron_inject.ensure_cron_slot(state, job)

    log = state.conversation_log
    (copy_file,) = tmp_path.glob(f"{_safe_key(KEY)}_*.jsonl")
    copy_key = copy_file.stem
    copy_rows = log.read_messages(copy_key)
    shown = re.search(r"\]\(([^)]+)\)", copy_rows[-1]["content"])
    assert shown is not None
    path = shown.group(1)
    assert str(own) not in path, "the copy still points into the job's own folder"
    assert Path(path).exists()
