"""update_app refuses to overwrite an install folder that is a git checkout (issue #47032)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from apps_routes_coverage_helpers import APP, _setup_env

from kiro_crew.apps.manager import APP_MANIFEST_FILENAME, app_dir, install_app, update_app


def _source(root: Path, version: str) -> Path:
    src = root / f"source-{version}" / APP
    src.mkdir(parents=True)
    manifest = {
        "name": APP,
        "version": version,
        "displayName": "Coverage Test App",
        "description": "App for update tests",
        "author": "tester",
    }
    (src / APP_MANIFEST_FILENAME).write_text(json.dumps(manifest), encoding="utf-8")
    return src


def test_update_refuses_a_git_checkout_install_folder(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _setup_env(tmp_path, monkeypatch)
    assert install_app(_source(tmp_path, "1.0.0")).ok
    git_link = app_dir(APP) / ".git"
    git_link.write_text("gitdir: /elsewhere\n", encoding="utf-8")
    (app_dir(APP) / "mine.txt").write_text("keep", encoding="utf-8")

    result = update_app(_source(tmp_path, "2.0.0"), expected_name=APP)

    assert not result.ok
    assert result.error_code == "app_update_git_checkout"
    assert git_link.exists()
    assert (app_dir(APP) / "mine.txt").read_text(encoding="utf-8") == "keep"


def test_update_still_works_without_a_git_entry(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _setup_env(tmp_path, monkeypatch)
    assert install_app(_source(tmp_path, "1.0.0")).ok
    assert update_app(_source(tmp_path, "2.0.0"), expected_name=APP).ok
