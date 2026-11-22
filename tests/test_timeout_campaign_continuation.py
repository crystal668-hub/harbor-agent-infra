from __future__ import annotations

import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "continue_timeout_campaign",
    Path(__file__).resolve().parents[1] / "scripts/continue_timeout_campaign_after_batch.py",
)
continuation = importlib.util.module_from_spec(spec)
spec.loader.exec_module(continuation)


def test_waits_for_executor_batch_and_containers():
    assert not continuation.continuation_ready(
        executor_alive=True,
        batch_finished=True,
        active_containers=[],
    )
    assert not continuation.continuation_ready(
        executor_alive=False,
        batch_finished=False,
        active_containers=[],
    )
    assert not continuation.continuation_ready(
        executor_alive=False,
        batch_finished=True,
        active_containers=["property_calculation_basic__prop__abc__env-main-1"],
    )
    assert continuation.continuation_ready(
        executor_alive=False,
        batch_finished=True,
        active_containers=[],
    )


def test_only_batch_trial_containers_block(tmp_path):
    trial = tmp_path / "property_calculation_basic__prop__abc"
    trial.mkdir()
    (trial / "config.json").write_text("{}")
    names = [
        "property_calculation_basic__prop__abc__env-main-1",
        "property_calculation_advanced__p__other__env-main-1",
    ]
    assert continuation.active_batch_containers(tmp_path, names) == [names[0]]


def test_campaign_scan_covers_every_job(tmp_path):
    first = tmp_path / "jobs" / "job-one" / "property_calculation_basic__prop__abc"
    second = tmp_path / "jobs" / "job-two" / "property_calculation_advanced__p__xyz"
    for trial in (first, second):
        trial.mkdir(parents=True)
        (trial / "config.json").write_text("{}")
    names = ["property_calculation_advanced__p__xyz__env-main-1"]
    assert continuation.active_campaign_containers(tmp_path, names) == names


def test_process_command_treats_exited_pid_as_absent(monkeypatch):
    from types import SimpleNamespace

    def exited(*args, **kwargs):
        return SimpleNamespace(returncode=1, stdout="", stderr="")

    monkeypatch.setattr(continuation.subprocess, "run", exited)
    assert continuation.process_command(12345) is None
