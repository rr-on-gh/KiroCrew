"""Replace restore must move a core database's -wal/-shm aside with it (issue #46762)."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest
from pinned_staging_helpers import UNPINNED_OK

from kiro_crew import snapshot


@pytest.mark.parametrize("pinned", [True, False])
def test_replace_does_not_replay_old_wal_over_restored_db(tmp_path: Path, pinned: bool) -> None:
    snap = tmp_path / "payload"
    snap.mkdir()
    db = sqlite3.connect(snap / "memory.db")
    db.execute("create table t(x)")
    db.executemany("insert into t values (?)", [(i,) for i in range(50)])
    db.commit()
    db.close()

    mc = tmp_path / "home"
    mc.mkdir()
    backup = mc / "backup"
    backup.mkdir()
    (mc / "memory.db").write_bytes(b"old")
    (mc / "memory.db-wal").write_bytes(b"stale-wal")
    (mc / "memory.db-shm").write_bytes(b"stale-shm")

    extra = {} if pinned else UNPINNED_OK
    snapshot._backup_and_copy(mc, backup, snap, "memory", **extra)

    assert not (mc / "memory.db-wal").exists()
    assert not (mc / "memory.db-shm").exists()
    assert (backup / "memory.db-wal").read_bytes() == b"stale-wal"
    assert (backup / "memory.db-shm").read_bytes() == b"stale-shm"
    con = sqlite3.connect(mc / "memory.db")
    assert con.execute("select count(*) from t").fetchone()[0] == 50
    con.close()
