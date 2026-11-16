"""Bounded score-only execution shared by run repair, resume and timeout campaigns."""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime
from pathlib import Path

from harbor_agent_infra.recovery import ledger
from harbor_agent_infra.recovery.resolution import write_zero
from harbor_agent_infra.recovery.review import scoring_review
from harbor_agent_infra.resume.io import read_object, write_object


def identity(trial: dict, answer: str) -> dict:
    config = trial.get("config") or {}
    return {
        "trial_id": str(trial["id"]),
        "task_name": trial["task_name"],
        "answer_sha256": ledger.digest(answer),
        "verifier_sha256": ledger.digest(
            {
                k: config.get(k)
                for k in ("verifier", "timeout_multiplier", "verifier_timeout_multiplier")
            }
        ),
        "task_checksum": trial.get("task_checksum"),
    }


def legacy_attempts(directory: Path, trial: dict, answer: str) -> list[dict]:
    """Accept only bound legacy repair records; never guess missing retry counts."""
    entries = []
    for name in ("timeout-scoring-repair.json", "resume-scoring.json"):
        target = directory / name
        if not target.is_file():
            continue
        record = read_object(target)
        if record.get("trial_id") != str(trial["id"]):
            raise ValueError("Legacy scoring Trial identity changed")
        checksum = record.get("answer_sha256")
        import hashlib

        if checksum not in {ledger.digest(answer), hashlib.sha256(answer.encode()).hexdigest()}:
            raise ValueError("Legacy scoring answer identity changed")
        if name == "resume-scoring.json" and record.get("status") in {"failed", "interrupted"}:
            if "attempts" not in record:
                raise ValueError("Legacy resume scoring count needs human reconciliation")
        for index, entry in enumerate(record.get("attempts", [])):
            if entry.get("status") not in {"failed", "completed"}:
                raise ValueError("Legacy scoring attempt needs interruption reconciliation")
            entries.append(
                {
                    **entry,
                    "reservation_id": f"legacy:{name}:{index}",
                    "ordinal": len(entries) + 1,
                    "legacy_source": name,
                }
            )
    if len(entries) > 2:
        raise ValueError("Legacy scoring budget exceeds two repairs")
    return entries


async def score_output(
    path: Path,
    answer: str,
    runtime,
    *,
    evaluate,
    timeout: float,
    allow_initial: bool = False,
    review_path: Path | None = None,
) -> dict:
    trial = read_object(path)
    directory = path.parent
    from harbor_agent_infra.recovery.resolution import protocol_domain
    from harbor_agent_infra.resume.scoring import saved_score

    invocation = directory / "scoring-invocation.json"
    if invocation.is_file():
        record = read_object(invocation)
        if record.get("task_name") != trial["task_name"] or record.get(
            "answer_sha256"
        ) != ledger.digest(answer):
            raise ValueError("Initial scoring invocation evidence changed")
    closed = protocol_domain(path, trial)
    if closed:
        return closed
    official = saved_score(directory, trial["task_name"])
    if official:
        reward = ((trial.get("verifier_result") or {}).get("rewards") or {}).get("vgb_score")
        if reward != official["scores"]["score"] and not ledger.repaired_domain(directory):
            raise ValueError("Existing official artifact and native reward disagree")
        raw = official.get("raw_answer") or {}
        if "response" in raw and raw["response"] != answer:
            raise ValueError("Official score belongs to a different answer")
        return official
    from harbor_agent_infra.recovery.control_state import control_path

    target = control_path("scoring", str(trial["id"]))
    local = ledger.ledger_path(directory)
    binding = identity(trial, answer)
    if local.is_file() and not target.is_file():
        old = ledger._read(local)
        if old.get("identity") not in (None, binding):
            raise ValueError("Local scoring ledger identity changed")
        with ledger.transaction(target) as migrated:
            if not migrated.get("identity"):
                migrated.update(old)

    def export():
        ledger._write(local, ledger._read(target))

    if not target.exists():
        previous = legacy_attempts(directory, trial, answer)
        with ledger.transaction(target) as state:
            if not state.get("identity"):
                state["identity"] = binding
                state["scoring"] = previous
    ledger.bind(target, binding)
    export()
    state = ledger._read(target)
    for entry in reversed(state["scoring"]):
        if entry.get("status") == "completed" and entry.get("domain_result"):
            return entry["domain_result"]
    if any(a["status"] in {"reserved", "interrupted"} for a in state["scoring"]):
        raise ValueError("Interrupted scoring invocation needs evidence reconciliation")
    if len(state["scoring"]) >= 2:
        if any(a.get("status") != "failed" for a in state["scoring"]):
            raise ValueError("Scoring budget outcome needs review")
        return write_zero(path, reason="scoring_repair_budget_exhausted", category="engineering")
    initial = state.get("initial_scoring")
    if initial and initial.get("status") == "completed" and initial.get("domain_result"):
        export()
        return initial["domain_result"]
    if initial and initial.get("status") in {"reserved", "interrupted"}:
        raise ValueError("Initial scoring invocation needs interruption reconciliation")
    prior_verifier = bool((trial.get("verifier") or {}).get("started_at"))
    artifact = directory / "verifier/vgb-evaluation.json"
    if initial is None and (prior_verifier or artifact.exists()):
        ledger.initial_score(target, trial_id=str(trial["id"]), status="failed")
        initial = {"status": "failed"}
    first = initial is None and allow_initial
    if initial is None and not first:
        ledger.initial_score(target, trial_id=str(trial["id"]), status="failed")
    if first:
        ledger.initial_score(target, trial_id=str(trial["id"]), status="reserved")
        approval = None
    else:
        approval = scoring_review(path, answer, len(state["scoring"]), review_path)
    track, task_id = trial["task_name"].split("__", 1)
    while True:
        reservation = None
        if not first:
            reservation = ledger.reserve(
                target,
                "scoring",
                trial_id=str(trial["id"]),
                approval_id=f"{approval['approval_id']}:{len(state['scoring'])}",
            )
        export()
        try:
            domain = await asyncio.wait_for(
                evaluate(runtime, track=track, task_id=task_id, response=answer),
                timeout=timeout,
            )
        except BaseException as exc:
            status = "failed" if isinstance(exc, Exception) else "interrupted"
            if reservation:
                ledger.finish(target, reservation["reservation_id"], status=status)
                with ledger.transaction(target) as saved:
                    saved["scoring"][-1]["error_type"] = type(exc).__name__
            else:
                with ledger.transaction(target) as saved:
                    saved["initial_scoring"]["status"] = status
            export()
            if not isinstance(exc, Exception) or first:
                raise
            state = ledger._read(target)
            if len(state["scoring"]) >= 2:
                return write_zero(
                    path, reason="scoring_repair_budget_exhausted", category="engineering"
                )
        else:
            if reservation:
                ledger.finish(
                    target, reservation["reservation_id"], status="completed", domain_result=domain
                )
            else:
                with ledger.transaction(target) as saved:
                    saved["initial_scoring"].update(status="completed", domain_result=domain)
            export()
            write_object(
                artifact,
                {
                    "schema_version": "vgb-verifier-artifact.v1",
                    "vgb_status": "scored",
                    "domain_result": domain,
                },
            )
            return domain


def record_initial(directory: Path, trial: dict) -> None:
    """Idempotently import original verifier invocation without charging a repair."""
    if not (trial.get("verifier") or {}).get("started_at"):
        return
    target = ledger.ledger_path(directory)
    with ledger.transaction(target) as value:
        value.setdefault(
            "initial_scoring",
            {
                "trial_id": str(trial["id"]),
                "status": "completed" if trial.get("verifier_result") else "failed",
                "recorded_at": datetime.now(UTC).isoformat(),
            },
        )
