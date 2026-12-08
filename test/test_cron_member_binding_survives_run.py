"""A Bot schedule keeps its Bot and its time zone through a run and an update.

Upstream kirodotdev/KiroCrew#48777: a job made to run as a Bot, on a weekly
schedule in a named zone, read back after one manual run (and an approval-mode
update) with ``member_id`` empty and the zone stamped ``UTC``. It then ran as
the plain ``kirocrew`` agent at the wrong hour and left the Bot's Schedules tab.

This pins the gateway's own write paths: create, a manual run that finishes,
an update and a fresh load from disk must all leave the Bot and the zone as
they were saved.
"""

from __future__ import annotations

import argparse

import pytest

from kiro_crew.cli_commands import _cron
from kiro_crew.config.loader import KiroCrewAgentConfig, KiroCrewConfig, config_dir
from kiro_crew.cron import CronJob, CronService
from kiro_crew.memory_stores import provision_member_memory

_ZONE = "America/Sao_Paulo"


def _ns(**overrides) -> argparse.Namespace:
    base = dict(
        cron_action="add",
        name="Daily epics check",
        message="say hi",
        every=None,
        cron_expr="0 10 * * 1-5",
        at=None,
        timezone=_ZONE,
        channel=None,
        agent="SampleBot",
        script="",
        shell_command="",
        timeout=None,
        timeout_secs=None,
        model="",
        persistent_session=True,
        minimal_context=False,
        hide_in_chat=False,
        silent=False,
        folder="",
        approval_mode="",
    )
    base.update(overrides)
    return argparse.Namespace(**base)


@pytest.fixture
def bot(tmp_path, monkeypatch) -> str:
    """A crew member under a real config home; returns its member id."""
    monkeypatch.setenv("KIROCREW_HOME", str(tmp_path / "home"))
    (config_dir() / "crons").mkdir(parents=True)
    cfg = KiroCrewConfig.load()
    cfg.agents["SampleBot"] = KiroCrewAgentConfig(kiro_agent="sample-bot-agent", triggers="x")
    provision_member_memory(cfg, "SampleBot")
    cfg.save()
    return KiroCrewConfig.load().agents["SampleBot"].member_id


def _reloaded() -> CronJob:
    jobs = CronService(base_dir=config_dir()).list_jobs(include_disabled=True)
    assert len(jobs) == 1
    return jobs[0]


def _assert_bound(job: CronJob, member_id: str) -> None:
    assert job.member_id == member_id
    assert job.timezone == _ZONE
    assert job.execution_context is not None


@pytest.mark.asyncio
async def test_bot_schedule_keeps_member_and_zone_through_run_and_update(bot):
    _cron(_ns())
    job_id = _reloaded().id
    _assert_bound(_reloaded(), bot)

    ran: list[str] = []

    async def on_job(job: CronJob) -> None:
        ran.append(job.id)

    service = CronService(base_dir=config_dir(), on_job=on_job)
    await service.start()
    try:
        assert await service.run_job(job_id)
        assert ran == [job_id]
        _assert_bound(_reloaded(), bot)

        await service.update_job_async(job_id, approval_mode="auto")
        _assert_bound(_reloaded(), bot)

        assert await service.run_job(job_id)
        assert ran == [job_id, job_id]
    finally:
        await service.stop()

    job = _reloaded()
    _assert_bound(job, bot)
    assert job.approval_mode == "auto"
