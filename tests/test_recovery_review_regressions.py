"""End-to-end contracts from the independent review; no providers or Docker."""

from __future__ import annotations

import asyncio
import shutil
from pathlib import Path
from uuid import uuid4

import pytest
from recovery_helpers import approve_score
from test_native_merge import fixture_run
from test_resume import add_trial, codex_answer
from test_resume import original as original_fixture

from harbor_agent_infra.recovery import ledger
from harbor_agent_infra.recovery.manifest import RecoveryManifest
from harbor_agent_infra.recovery.merger import ResultMerger
from harbor_agent_infra.recovery.native_plan import assessment, plan_native_merge
from harbor_agent_infra.recovery.review import trial_binding
from harbor_agent_infra.recovery.scoring import identity, score_output
from harbor_agent_infra.resume.context import resolve_context
from harbor_agent_infra.resume.io import read_object, write_object
from harbor_agent_infra.resume.projection import synchronize
from harbor_agent_infra.timeout_rerun.outcomes import verdict


@pytest.fixture
def original(tmp_path, monkeypatch):
    return original_fixture.__wrapped__(tmp_path, monkeypatch)


def evaluator(score):
    async def evaluate(*args, **kwargs):
        return {
            "status": "scored",
            "track": kwargs["track"],
            "task_id": kwargs["task_id"],
            "scores": {"score": score},
            "raw_answer": {"response": kwargs["response"]},
        }

    return evaluate


def repair(path, score):
    codex_answer(path.parent)
    approve_score(path)
    return asyncio.run(score_output(path, "42", None, evaluate=evaluator(score), timeout=1))


def group_eval(job):
    return next(iter(job["stats"]["evals"].values()))


@pytest.mark.parametrize("score", [0.0, 0.75])
def test_successful_repair_projects_merge_reward_without_changing_native(tmp_path, score):
    source, _ = fixture_run(tmp_path, harness="codex", count=1)
    path = next(source.glob("jobs/*/*/result.json"))
    trial = read_object(path)
    trial["exception_info"]["exception_type"] = "VgbVerifierError"
    write_object(path, trial)
    repair(path, score)
    before = path.read_bytes()
    output = tmp_path / "merged"
    ResultMerger(source, [], output).merge()
    row = read_object(output / "results.json")["results"][0]
    assert row["vgb_domain_result"]["scores"]["score"] == score
    assert row["trial_result"]["verifier_result"]["rewards"] == {
        "vgb_score": score,
        "reward": score,
    }
    job = read_object(next(output.glob("jobs/*/result.json")))
    assert group_eval(job)["metrics"] == [{"vgb_score": score, "reward": score}]
    assert group_eval(job)["reward_stats"]["vgb_score"]
    assert job["stats"]["n_errored_trials"] == 1
    assert row["effective_reward_disposition"]["original_verifier_reward"] is None
    assert row["score_source"] == "score_repair"
    assert read_object(output / "runtime-manifest.json")["status"] == "completed"
    assert path.read_bytes() == before
    archived = list((output / "evidence").glob("attempts*/jobs/*/*/result.json"))
    assert any(p.read_bytes() == before for p in archived)


@pytest.mark.parametrize("score", [0.0, 0.75])
def test_successful_repair_projects_resume_reward_and_closure(original, score):
    source, _ = original
    directory, _ = add_trial(original, kind="VgbVerifierError")
    path = directory / "result.json"
    repair(path, score)
    before = path.read_bytes()
    assert synchronize(resolve_context(str(source)))
    envelope = read_object(source / "results.json")
    row = envelope["results"][0]
    assert row["effective_reward"] == score
    assert row["trial_result"]["verifier_result"]["rewards"]["vgb_score"] == score
    assert row["run_lifecycle_status"] == "failed"
    assert row["protocol_completion_status"] == "completed"
    assert envelope["summary"]["groups"]["skills_off"]["status"] == "completed"
    assert row["raw"]["source_harbor_trial_result"]["verifier_result"] is None
    job = read_object(directory.parent / "result.json")
    assert group_eval(job)["metrics"] == [{"vgb_score": score, "reward": score}]
    assert group_eval(job)["reward_stats"]["vgb_score"]
    assert path.read_bytes() == before
    assert synchronize(resolve_context(str(source)))
    assert read_object(source / "results.json") == envelope


@pytest.mark.parametrize("kind", ["AgentTimeoutError", "VgbVerifierError", "UnmappedError"])
def test_native_merge_closure_uses_disposition_not_error_count(tmp_path, kind):
    source, _ = fixture_run(tmp_path, harness="codex", count=1)
    path = next(source.glob("jobs/*/*/result.json"))
    trial = read_object(path)
    trial["exception_info"]["exception_type"] = kind
    write_object(path, trial)
    output = tmp_path / "merged"
    ResultMerger(source, [], output).merge()
    manifest = read_object(output / "runtime-manifest.json")
    expected = "completed" if kind == "AgentTimeoutError" else "partial"
    assert manifest["status"] == expected
    assert manifest["partial_run"] is (expected != "completed")
    assert manifest["group_summary"]["skills_off"]["errors"] == 1
    if kind == "AgentTimeoutError":
        assert manifest["groups"][0]["status"] == "completed"
        assert manifest["group_summary"]["skills_off"]["status"] == "completed"


def test_timeout_resume_group_and_run_agree(original):
    root, _ = original
    add_trial(original, kind="AgentTimeoutError")
    assert synchronize(resolve_context(str(root)))
    manifest = read_object(root / "runtime-manifest.json")
    assert manifest["status"] == "completed"
    assert manifest["group_summary"]["skills_off"]["status"] == "completed"
    assert manifest["group_summary"]["skills_off"]["errors"] == 1


def reviewed_chain(tmp_path):
    source, first = fixture_run(tmp_path, harness="codex", count=1)
    original_path = next(source.glob("jobs/*/*/result.json"))
    original_trial = read_object(original_path)
    original_trial["exception_info"]["exception_type"] = "UnmappedError"
    write_object(original_path, original_trial)
    first_path = next(first.glob("jobs/*/*/result.json"))
    trial = read_object(first_path)
    trial.update(
        exception_info={
            "exception_type": "UnmappedError",
            "exception_message": "x",
            "exception_traceback": "fixture",
            "occurred_at": trial["finished_at"],
        },
        verifier_result=None,
    )
    write_object(first_path, trial)
    (first_path.parent / "verifier/vgb-evaluation.json").unlink()
    second = first.with_name(first.name.replace("batch1", "batch2"))
    shutil.copytree(first, second)
    second_path = next(second.glob("jobs/*/*/result.json"))
    fresh = read_object(second_path)
    fresh.update(
        id=str(uuid4()), exception_info=None, verifier_result={"rewards": {"vgb_score": 0.5}}
    )
    write_object(second_path, fresh)
    write_object(
        second_path.parent / "verifier/vgb-evaluation.json",
        {
            "vgb_status": "scored",
            "domain_result": {
                "status": "scored",
                "track": "track",
                "task_id": "task-0",
                "scores": {"score": 0.5},
            },
        },
    )
    metadata_path = second_path.parent.parent / "recovery-metadata.json"
    metadata = read_object(metadata_path)
    metadata.update(substitution_count=1, substitution_attempt=2)
    write_object(metadata_path, metadata)
    for batch, origin, path, used in [
        (first, source, original_path, 0),
        (second, first, first_path, 1),
    ]:
        manifest = read_object(batch / "recovery-manifest.json")
        slot = manifest["slots"][0]
        slot["substitution_count"] = used
        slot["failure_classification"].update(category="pending_review", is_substitutable=False)
        approval = {
            **trial_binding(path),
            "schema_version": "recovery-approval.v2",
            "approval_id": f"approval-{used}",
            "approval_source": "human",
            "authorization": "Synthetic approved replacement",
            "reason": "Reviewed engineering",
            "category": "engineering",
            "action": "agent_replacement",
            "phase": "agent_execution",
            "run_id": manifest["run_name"],
            "slot_id": slot["job_name"] + "::" + slot["task_id"],
            "original_trial_id": slot["original_trial_id"],
            "next_ordinal": used + 1,
            "budget_used": used,
            "budget_limit": 2,
            "result_path": str(path),
        }
        manifest["metadata"] = {
            "run_dir": str(origin),
            "approval_source": "human",
            "approvals": [approval],
        }
        write_object(batch / "recovery-manifest.json", manifest)
        RecoveryManifest.load(batch / "recovery-manifest.json").validate_for_dispatch()
    return source, first, second, first_path, second_path


@pytest.mark.parametrize("reverse", [False, True])
def test_each_adjudication_applies_to_its_trial_in_continuous_recovery(tmp_path, reverse):
    source, first, second, first_path, second_path = reviewed_chain(tmp_path)
    before = {
        p: p.read_bytes()
        for p in [first_path, first / "recovery-manifest.json", second / "recovery-manifest.json"]
    }
    plan = plan_native_merge(source, [second, first] if reverse else [first, second])
    assert not plan.conflicts
    slot = plan.slots[0]
    assert slot.action == "valid"
    assert slot.selected.trial["id"] == read_object(second_path)["id"]
    assert all(p.read_bytes() == value for p, value in before.items())
    output = tmp_path / "merged"
    ResultMerger(source, [first, second], output).merge()
    merge = read_object(output / "merge-metadata.json")
    assert merge["schema_version"] == "native-merge-plan.v2"
    metadata = merge["slots"][0]
    assert "adjudicated_classification" not in metadata
    adjudications = metadata["attempt_adjudications"]
    assert read_object(first_path)["id"] in adjudications
    assert (
        adjudications[read_object(first_path)["id"]]["original_classification"]["category"]
        == "pending_review"
    )


def test_stale_candidate_adjudication_blocks_merge(tmp_path):
    source, first, second, first_path, _ = reviewed_chain(tmp_path)
    value = read_object(first_path)
    value["exception_info"]["exception_message"] = "changed after approval"
    write_object(first_path, value)
    assert plan_native_merge(source, [first, second]).conflicts


def scoring_fixture(tmp_path):
    path = tmp_path / "result.json"
    trial = {
        "id": str(uuid4()),
        "task_name": "track__one",
        "task_checksum": "task-sha",
        "config": {"agent": {"name": "codex"}},
        "finished_at": "2026-11-22T00:00:00Z",
        "exception_info": {"exception_type": "VgbVerifierError"},
    }
    write_object(path, trial)
    codex_answer(tmp_path)
    target = ledger.ledger_path(tmp_path)
    ledger.bind(target, identity(trial, "42"))
    return path, trial, target


def test_failed_repairs_resolve_identically_before_zero_sidecar(tmp_path):
    path, trial, target = scoring_fixture(tmp_path)
    for _ in range(2):
        entry = ledger.reserve(target, "scoring", trial_id=trial["id"])
        ledger.finish(target, entry["reservation_id"], status="failed")
    before = target.read_bytes()
    validity, domain = assessment(path, trial)
    outcome = verdict(path, {"harness": "codex", "task_name": trial["task_name"]})
    assert validity == "valid"
    assert domain["closed"] and domain["scores"]["score"] == 0
    assert domain["scoring_source"] == "protocol_zero"
    assert outcome["status"] == "scoring_zero"
    assert domain["scoring_evidence"]["trial_id"] == trial["id"]
    assert target.read_bytes() == before
    assert not (tmp_path / "protocol-zero.json").exists()


@pytest.mark.parametrize(
    "fault", ["checksum", "entry_trial", "task_id", "ordinal", "reservation", "unbound"]
)
def test_scoring_ledger_integrity_is_enforced_by_all_readers(tmp_path, fault):
    path, trial, target = scoring_fixture(tmp_path)
    domain = {"status": "scored", "track": "track", "task_id": "one", "scores": {"score": 0.75}}
    first = ledger.reserve(target, "scoring", trial_id=trial["id"])
    ledger.finish(target, first["reservation_id"], status="completed", domain_result=domain)
    second = ledger.reserve(target, "scoring", trial_id=trial["id"])
    ledger.finish(target, second["reservation_id"], status="failed")
    value = read_object(target)
    if fault == "checksum":
        trial["task_checksum"] = "another-task"
        write_object(path, trial)
    elif fault == "entry_trial":
        value["scoring"][0]["trial_id"] = "another-trial"
    elif fault == "task_id":
        value["scoring"][0]["domain_result"]["task_id"] = "another-task"
    elif fault == "ordinal":
        value["scoring"][1]["ordinal"] = 1
    elif fault == "reservation":
        value["scoring"][1]["reservation_id"] = first["reservation_id"]
    else:
        value.pop("identity")
    write_object(target, value)
    with pytest.raises(ValueError):
        assessment(path, trial)
    with pytest.raises(ValueError):
        verdict(path, {"harness": "codex", "task_name": trial["task_name"]})
    assert not (tmp_path / "protocol-zero.json").exists()


def test_completed_initial_score_precedes_failed_repairs(tmp_path):
    path, trial, target = scoring_fixture(tmp_path)
    domain = {"status": "scored", "track": "track", "task_id": "one", "scores": {"score": 0.75}}
    with ledger.transaction(target) as value:
        value["initial_scoring"] = {
            "trial_id": trial["id"],
            "status": "completed",
            "domain_result": domain,
        }
    for _ in range(2):
        entry = ledger.reserve(target, "scoring", trial_id=trial["id"])
        ledger.finish(target, entry["reservation_id"], status="failed")

    async def forbidden(*args, **kwargs):
        pytest.fail("completed initial scoring must never invoke scorer")

    result = asyncio.run(score_output(path, "42", None, evaluate=forbidden, timeout=1))
    assert result["scores"]["score"] == 0.75
    assert not (tmp_path / "protocol-zero.json").exists()


def test_each_score_repair_requires_its_own_current_budget_approval(tmp_path):
    path, trial, target = scoring_fixture(tmp_path)
    approval = approve_score(path)
    calls = []

    async def fail(*args, **kwargs):
        calls.append(1)
        raise RuntimeError("synthetic scoring failure")

    with pytest.raises(ValueError, match="approval|review"):
        asyncio.run(score_output(path, "42", None, evaluate=fail, timeout=1))
    assert len(calls) == 1
    assert ledger.attempts(target, "scoring")[0]["approval_id"] == approval["approval_id"]
    with pytest.raises(ValueError):
        asyncio.run(score_output(path, "42", None, evaluate=fail, timeout=1))
    assert len(calls) == 1
    approve_score(path, used=1)
    result = asyncio.run(score_output(path, "42", None, evaluate=fail, timeout=1))
    assert result["scoring_source"] == "protocol_zero"
    assert len(calls) == 2
    assert asyncio.run(score_output(path, "42", None, evaluate=fail, timeout=1)) == result
    assert len(calls) == 2


@pytest.mark.parametrize("score", [0.0, 0.75])
def test_timeout_publication_projects_repaired_score_and_preserves_attempt(tmp_path, score):
    from test_timeout_rerun_execution import dispatch
    from test_timeout_rerun_merge import merge_fixture

    from harbor_agent_infra.timeout_rerun.merge import merge_campaign

    _, plan, manifest = merge_fixture(tmp_path)
    path = dispatch(plan, kind="VgbVerifierError", score=None)
    approve_score(path)
    asyncio.run(score_output(path, "42", None, evaluate=evaluator(score), timeout=1))
    before = path.read_bytes()
    result = merge_campaign(manifest, tmp_path / "amended")
    target = Path(result["selected_snapshots"][0])
    row = read_object(target / "results.json")["results"][0]
    assert row["effective_reward"] == score
    assert row["score_source"] == "score_repair"
    assert row["protocol_completion_status"] == "completed"
    projected = read_object(Path(row["trial_result_path"]))
    assert projected["verifier_result"]["rewards"]["vgb_score"] == score
    assert row["effective_reward_disposition"]["original_verifier_reward"] is None
    assert path.read_bytes() == before
    assert any(p.read_bytes() == before for p in (target / "evidence").rglob("result.json"))


def test_scoring_reservation_checks_expected_budget_under_lock(tmp_path):
    path, trial, target = scoring_fixture(tmp_path)
    ledger.reserve(target, "scoring", trial_id=trial["id"], approval_id="a", expected_used=0)
    with pytest.raises(ValueError, match="budget"):
        ledger.reserve(target, "scoring", trial_id=trial["id"], approval_id="b", expected_used=0)
    assert len(ledger.attempts(target, "scoring")) == 1


@pytest.mark.parametrize("mode", ["repaired", "exhausted"])
def test_effective_reward_evidence_survives_second_merge(tmp_path, mode):
    source, _ = fixture_run(tmp_path, harness="codex", count=1)
    path = next(source.glob("jobs/*/*/result.json"))
    trial = read_object(path)
    trial["exception_info"]["exception_type"] = "VgbVerifierError"
    write_object(path, trial)
    if mode == "repaired":
        repair(path, 0.75)
        score = 0.75
    else:
        codex_answer(path.parent)
        ledger_file = ledger.ledger_path(path.parent)
        ledger.bind(ledger_file, identity(trial, "42"))
        for _ in range(2):
            entry = ledger.reserve(ledger_file, "scoring", trial_id=trial["id"])
            ledger.finish(ledger_file, entry["reservation_id"], status="failed")
        from harbor_agent_infra.recovery.resolution import write_zero

        write_zero(path, reason="scoring_repair_budget_exhausted", category="engineering")
        score = 0.0
    first, second = tmp_path / "first", tmp_path / "second"
    ResultMerger(source, [], first).merge()
    ResultMerger(first, [], second).merge()
    row = read_object(second / "results.json")["results"][0]
    assert row["effective_reward"] == score
    assert row["effective_reward_disposition"]["original_verifier_reward"] is None
    assert read_object(second / "runtime-manifest.json")["status"] == "completed"


def test_successful_agent_replacement_remains_closed_after_remerge(tmp_path):
    source, recovery = fixture_run(tmp_path, harness="codex", count=1)
    first, second = tmp_path / "first", tmp_path / "second"
    ResultMerger(source, [recovery], first).merge()
    ResultMerger(first, [], second).merge()
    initial = read_object(first / "results.json")["results"][0]
    row = read_object(second / "results.json")["results"][0]
    assert row["final_attempt"]["trial_id"] == initial["final_attempt"]["trial_id"]
    assert row["execution_validity"] == "valid"
    assert row["protocol_completion_status"] == "completed"
    assert read_object(second / "runtime-manifest.json")["status"] == "completed"


def test_engineering_budget_zero_stays_closed_across_merges(tmp_path):
    source, first = fixture_run(tmp_path, harness="codex", count=1)
    path = next(first.glob("jobs/*/*/result.json"))
    trial = read_object(path)
    trial.update(
        exception_info={
            "exception_type": "NetworkConnectionError",
            "exception_message": "failed",
            "exception_traceback": "fixture",
            "occurred_at": trial["finished_at"],
        },
        verifier_result=None,
        agent_execution=None,
    )
    write_object(path, trial)
    write_object(path.parent / "verifier/vgb-evaluation.json", {"vgb_status": "error"})
    second = first.with_name(first.name.replace("batch1", "batch2"))
    shutil.copytree(first, second)
    path2 = next(second.glob("jobs/*/*/result.json"))
    trial2 = read_object(path2)
    trial2["id"] = str(uuid4())
    write_object(path2, trial2)
    meta_path = path2.parent.parent / "recovery-metadata.json"
    meta = read_object(meta_path)
    meta.update(substitution_count=1, substitution_attempt=2)
    write_object(meta_path, meta)
    manifest_path = second / "recovery-manifest.json"
    manifest = read_object(manifest_path)
    manifest["slots"][0]["substitution_count"] = 1
    write_object(manifest_path, manifest)
    before = path2.read_bytes()
    output, repeated = tmp_path / "closed", tmp_path / "repeated"
    ResultMerger(source, [first, second], output).merge()
    for selected in [output, repeated]:
        if selected == repeated:
            ResultMerger(output, [], repeated).merge()
        row = read_object(selected / "results.json")["results"][0]
        assert row["vgb_domain_result"]["failure_category"] == "engineering"
        assert row["trial_result"]["exception_info"]["exception_type"] == "NetworkConnectionError"
        assert row["effective_reward"] == 0
        assert row["protocol_completion_status"] == "completed"
        manifest = read_object(selected / "runtime-manifest.json")
        assert manifest["status"] == "completed" and manifest["partial_run"] is False
        assert manifest["group_summary"]["skills_off"]["errors"] == 1
    assert path2.read_bytes() == before
