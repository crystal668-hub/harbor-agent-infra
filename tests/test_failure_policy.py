from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import pytest

from harbor_agent_infra.contracts.failure_types import FailureCategory
from harbor_agent_infra.contracts.run_category import RunCategory
from harbor_agent_infra.recovery.classifier import classify_failure
from harbor_agent_infra.recovery.decision import DispositionAction, resolve_disposition
from harbor_agent_infra.recovery.ledger import LedgerError, attempts, finish, reserve
from harbor_agent_infra.recovery.manifest import RecoveryManifest, RecoverySlot


def test_phase_precedes_network_text_for_scoring_errors():
    result = classify_failure(
        "VgbVerifierError",
        "connection timeout while scoring",
        phase="scoring",
    )
    assert result.category == FailureCategory.PENDING_REVIEW
    assert result.phase == "scoring"
    assert result.review_required is True


def test_network_setup_can_be_engineering_but_oom_stays_pending():
    setup = classify_failure("RuntimeError", "connection refused", phase="agent_setup")
    oom = classify_failure("RuntimeError", "container OOM killed", phase="agent_execution")
    assert setup.category == FailureCategory.ENGINEERING
    assert oom.category == FailureCategory.PENDING_REVIEW


def test_timeout_and_budget_exhaustion_are_terminal_protocol_zero():
    timeout = resolve_disposition(
        FailureCategory.CAPABILITY,
        exception_type="AgentTimeoutError",
    )
    engineering = resolve_disposition(
        FailureCategory.ENGINEERING,
        engineering_used=2,
    )
    scoring = resolve_disposition(
        FailureCategory.PENDING_REVIEW,
        phase="scoring",
        scoring_used=2,
    )
    assert all(
        item.action == DispositionAction.PROTOCOL_ZERO for item in (timeout, engineering, scoring)
    )
    assert all(item.closed and item.score == 0.0 for item in (timeout, engineering, scoring))


def test_manifest_rejects_non_two_substitution_budget_on_dispatch():
    slot = RecoverySlot(
        "job",
        "task",
        "trial",
        classify_failure("ImagePullError", "pull failed"),
        max_substitutions=3,
    )
    manifest = RecoveryManifest("run", None, datetime.now(), [slot])
    manifest.approve_slot(slot.slot_id)
    with pytest.raises(ValueError, match="max_substitutions"):
        manifest.validate_for_dispatch()


def test_formal_auto_approval_source_is_rejected():
    slot = RecoverySlot(
        "job",
        "task",
        "trial",
        classify_failure("ImagePullError", "pull failed"),
    )
    manifest = RecoveryManifest("run", RunCategory.FORMAL, datetime.now(), [slot])
    manifest.metadata.update(
        {
            "approval_schema_version": "recovery-approval.v2",
            "approval_source": "auto_test",
        }
    )
    manifest.approve_slot(slot.slot_id)
    manifest.metadata["approval_source"] = "auto_test"
    with pytest.raises(ValueError, match="approval_source=human"):
        manifest.validate_for_dispatch()


def test_scoring_ledger_is_bounded_and_atomic(tmp_path):
    path = tmp_path / "attempt-ledger.json"
    first = reserve(path, "scoring", trial_id="trial")
    second = reserve(path, "scoring", trial_id="trial-repair-2")
    finish(path, first["reservation_id"], status="failed")
    finish(path, second["reservation_id"], status="failed")
    assert len(attempts(path, "scoring")) == 2
    with pytest.raises(LedgerError, match="exhausted"):
        reserve(path, "scoring", trial_id="trial")
    payload = json.loads(path.read_text())
    assert payload["schema_version"] == "attempt-ledger.v1"


def test_duplicate_claim_across_snapshot_directories(tmp_path):
    import shutil
    from concurrent.futures import ThreadPoolExecutor
    from copy import deepcopy

    from recovery_helpers import approve_fixture

    from harbor_agent_infra.recovery.claims import claim_approval

    first = tmp_path / "formal" / "source"
    slot = RecoverySlot(
        "job", "task", "original", classify_failure("NetworkError", "fault"), approved=True
    )
    manifest = RecoveryManifest("run", RunCategory.FORMAL, datetime.now(), [slot])
    approve_fixture(manifest, first)
    copied = tmp_path / "formal" / "copied-view"
    shutil.copytree(first, copied)
    duplicate = deepcopy(manifest)
    duplicate.metadata["run_dir"] = str(copied)
    decision = duplicate.metadata["approvals"][0]
    decision["result_path"] = str(copied / Path(decision["result_path"]).relative_to(first))
    decision["approval_id"] = "another-id-cannot-renew-the-same-ordinal"

    def claim(item):
        try:
            return claim_approval(item, item.slots[0])
        except ValueError:
            return None

    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = list(pool.map(claim, [manifest, duplicate]))
    assert sum(item is not None for item in outcomes) == 1


def test_scoring_first_plus_two_repairs_across_callers(tmp_path):
    import asyncio

    from recovery_helpers import approve_score

    from harbor_agent_infra.recovery.scoring import score_output
    from harbor_agent_infra.resume.io import write_object

    path = tmp_path / "result.json"
    trial = {
        "id": "trial",
        "task_name": "track__one",
        "config": {},
        "finished_at": "2026-11-16T00:00:00Z",
    }
    write_object(path, trial)
    calls = []

    async def fail(*args, **kwargs):
        calls.append(kwargs["response"])
        raise RuntimeError("fixture scorer unavailable")

    with pytest.raises(RuntimeError):
        asyncio.run(
            score_output(path, "42", object(), evaluate=fail, timeout=1, allow_initial=True)
        )
    # Changing from the resume first-call path to repair cannot auto-authorize retries.
    with pytest.raises(ValueError, match="pending human review"):
        asyncio.run(score_output(path, "42", object(), evaluate=fail, timeout=1))
    approve_score(path)
    original = path.read_bytes()
    with pytest.raises(ValueError, match="new current-budget approval"):
        asyncio.run(score_output(path, "42", object(), evaluate=fail, timeout=1))
    assert len(calls) == 2
    approve_score(path, used=1)
    domain = asyncio.run(score_output(path, "42", object(), evaluate=fail, timeout=1))
    assert len(calls) == 3  # one initial call + two repairs
    assert domain["scoring_source"] == "protocol_zero"
    assert path.read_bytes() == original
    assert "verifier_result" not in json.loads(original)
    assert asyncio.run(score_output(path, "42", object(), evaluate=fail, timeout=1)) == domain
    assert len(calls) == 3


def test_invalid_ledger_is_not_converted_to_zero(tmp_path):
    import asyncio

    from harbor_agent_infra.recovery.scoring import score_output
    from harbor_agent_infra.resume.io import write_object

    path = tmp_path / "result.json"
    write_object(path, {"id": "trial", "task_name": "track__one", "config": {}})
    write_object(tmp_path / "attempt-ledger.json", {"schema_version": "broken"})
    with pytest.raises(ValueError, match="Invalid attempt ledger"):
        asyncio.run(score_output(path, "42", object(), evaluate=None, timeout=1))
    assert not (tmp_path / "protocol-zero.json").exists()


def test_legacy_scoring_is_read_as_pending_without_mutating_source(tmp_path):
    from harbor_agent_infra.resume.io import write_object

    path = tmp_path / "manifest.json"
    slot = RecoverySlot(
        "job", "task", "trial", classify_failure("VerifierTimeoutError", "timed out")
    )
    payload = RecoveryManifest("run", None, datetime.now(), [slot]).to_dict()
    payload["slots"][0]["failure_classification"]["category"] = "scoring"
    write_object(path, payload)
    before = path.read_bytes()
    loaded = RecoveryManifest.load(path)
    assert loaded.slots[0].failure_classification.category == FailureCategory.PENDING_REVIEW
    assert path.read_bytes() == before


def test_score_repair_dry_run_requires_bound_review_and_never_loads_runtime(tmp_path, monkeypatch):
    from recovery_helpers import approve_score

    from harbor_agent_infra.cli import main
    from harbor_agent_infra.resume.io import write_object

    path = tmp_path / "result.json"
    trial = {
        "id": "trial",
        "task_name": "track__one",
        "config": {"agent": {"name": "codex"}},
        "finished_at": "2026-11-16T00:00:00Z",
    }
    write_object(path, trial)
    log = tmp_path / "agent/codex.txt"
    log.parent.mkdir()
    log.write_text(
        "\n".join(
            json.dumps(row)
            for row in [
                {"type": "item.completed", "item": {"type": "agent_message", "text": "42"}},
                {"type": "turn.completed"},
            ]
        )
    )
    from integrations.vgb.runtime import VgbRuntime

    monkeypatch.setattr(VgbRuntime, "from_environment", lambda: pytest.fail("dry run loaded VGB"))
    assert main(["score-repair", str(path), "--dry-run"]) == 1
    approve_score(path)
    before = {p: p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}
    assert main(["score-repair", str(path), "--dry-run"]) == 0
    assert before == {p: p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}


def test_source_changed_after_approval_is_rejected(tmp_path):
    from recovery_helpers import approve_fixture

    from harbor_agent_infra.recovery.claims import claim_approval

    slot = RecoverySlot(
        "job", "task", "trial", classify_failure("NetworkError", "fault"), approved=True
    )
    manifest = RecoveryManifest("run", RunCategory.FORMAL, datetime.now(), [slot])
    approve_fixture(manifest, tmp_path / "formal/run")
    path = Path(manifest.metadata["approvals"][0]["result_path"])
    data = json.loads(path.read_text())
    data["exception_info"]["exception_message"] = "new evidence"
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="Review must bind"):
        claim_approval(manifest, slot)


def test_formal_identity_survives_moving_directory(tmp_path):
    from harbor_agent_infra.resume.io import write_object

    root = tmp_path / "temporary" / "moved-formal"
    write_object(root / "protocol.json", {"schema_version": "formal-protocol.v1"})
    manifest = RecoveryManifest(
        "run", RunCategory.TEMPORARY, datetime.now(), [], metadata={"run_dir": str(root)}
    )
    with pytest.raises(ValueError, match="automatic approval is disabled"):
        manifest.approve_all_substitutable()


def test_same_scoring_trial_cannot_renew_budget_in_copied_directory(tmp_path):
    import asyncio
    import shutil

    from recovery_helpers import approve_score

    from harbor_agent_infra.recovery.scoring import score_output
    from harbor_agent_infra.resume.io import write_object

    directory = tmp_path / "first"
    path = directory / "result.json"
    write_object(path, {"id": "trial", "task_name": "track__one", "config": {}})
    approve_score(path)
    copied = tmp_path / "copied"
    shutil.copytree(directory, copied)
    calls = []

    async def fail(*args, **kwargs):
        calls.append(1)
        raise RuntimeError("fixture failure")

    with pytest.raises(ValueError, match="new current-budget approval"):
        asyncio.run(score_output(path, "42", None, evaluate=fail, timeout=1))
    with pytest.raises(ValueError, match="Review must bind"):
        asyncio.run(score_output(copied / "result.json", "42", None, evaluate=fail, timeout=1))
    assert len(calls) == 1
    approve_score(path, used=1)
    first = asyncio.run(score_output(path, "42", None, evaluate=fail, timeout=1))
    second = asyncio.run(score_output(copied / "result.json", "42", None, evaluate=fail, timeout=1))
    assert first == second
    assert len(calls) == 2


def test_engineering_budget_exhaustion_keeps_category_and_native_results(tmp_path):
    import shutil
    from uuid import uuid4

    from test_native_merge import fixture_run, write

    from harbor_agent_infra.recovery.native_plan import plan_native_merge

    original, first = fixture_run(tmp_path)
    path = next(first.glob("jobs/*/*/result.json"))
    trial = json.loads(path.read_text())
    trial["exception_info"] = {
        "exception_type": "NetworkConnectionError",
        "exception_message": "fixture transport failure",
    }
    trial["verifier_result"] = None
    trial["agent_execution"] = None
    write(path, trial)
    write(path.parent / "verifier/vgb-evaluation.json", {"vgb_status": "error"})
    second = first.with_name(first.name.replace("batch1", "batch2"))
    shutil.copytree(first, second)
    path2 = next(second.glob("jobs/*/*/result.json"))
    fresh = json.loads(path2.read_text())
    fresh["id"] = str(uuid4())
    write(path2, fresh)
    meta_path = path2.parent.parent / "recovery-metadata.json"
    meta = json.loads(meta_path.read_text())
    meta["substitution_attempt"] = 2
    write(meta_path, meta)
    mp = second / "recovery-manifest.json"
    manifest = json.loads(mp.read_text())
    manifest["slots"][0]["substitution_count"] = 1
    write(mp, manifest)
    before = path2.read_bytes()
    plan = plan_native_merge(original, [first, second])
    assert not plan.conflicts
    selected = plan.slots[0].selected
    assert selected.validity == "engineering"
    assert selected.domain["failure_category"] == "engineering"
    assert selected.domain["scoring_source"] == "protocol_zero"
    assert path2.read_bytes() == before


def test_recovery_migrate_does_not_preserve_execution_approval(tmp_path, capsys):
    from harbor_agent_infra.cli import main
    from harbor_agent_infra.resume.io import write_object

    slot = RecoverySlot(
        "job", "task", "trial", classify_failure("ImagePullError", "fault"), approved=True
    )
    source = tmp_path / "old.json"
    write_object(source, RecoveryManifest("run", None, datetime.now(), [slot]).to_dict())
    before = source.read_bytes()
    assert main(["recovery-migrate", str(source)]) == 0
    migrated = json.loads(capsys.readouterr().out)
    assert migrated["slots"][0]["approved"] is False
    assert source.read_bytes() == before


def test_interrupted_reservation_does_not_generate_zero(tmp_path):
    import asyncio

    from recovery_helpers import approve_score

    from harbor_agent_infra.recovery import ledger
    from harbor_agent_infra.recovery.scoring import identity, score_output
    from harbor_agent_infra.resume.io import write_object

    path = tmp_path / "result.json"
    trial = {"id": "trial", "task_name": "track__one", "config": {}}
    write_object(path, trial)
    approve_score(path)
    target = tmp_path / "attempt-ledger.json"
    ledger.bind(target, identity(trial, "42"))
    reservation = reserve(target, "scoring", trial_id="trial")
    finish(target, reservation["reservation_id"], status="interrupted")
    with pytest.raises(ValueError, match="reconciliation"):
        asyncio.run(score_output(path, "42", None, evaluate=None, timeout=1))
    assert not (tmp_path / "protocol-zero.json").exists()
