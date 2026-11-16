"""Read-only protocol results, separate from native verifier rewards."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

from harbor_agent_infra.recovery.review import file_digest


def evidence_digest(trial: dict) -> str:
    from harbor_agent_infra.recovery.ledger import digest

    return digest(
        {
            k: trial.get(k)
            for k in ("id", "task_name", "task_checksum", "exception_info", "verifier_result")
        }
    )


def zero_domain(task_name: str, reason: str, category: str = "capability") -> dict:
    track, task_id = task_name.split("__", 1)
    return {
        "status": "scored",
        "track": track,
        "task_id": task_id,
        "scores": {"score": 0.0},
        "scoring_source": "protocol_zero",
        "reason": reason,
        "failure_category": category,
        "closed": True,
    }


def protocol_domain(path: Path, trial: dict) -> dict | None:
    decision_path = path.parent / "protocol-zero.json"
    if decision_path.is_file():
        decision = json.loads(decision_path.read_text())
        if (
            decision.get("trial_id") != trial.get("id")
            or decision.get("evidence_sha256") != evidence_digest(trial)
            or decision.get("score") != 0
            or decision.get("schema_version") != "protocol-zero.v1"
        ):
            raise ValueError("Protocol zero evidence changed")
        ledger_path = path.parent / "attempt-ledger.json"
        if decision.get("reason") == "scoring_repair_budget_exhausted":
            if not ledger_path.exists() or decision.get("ledger_sha256") != file_digest(
                ledger_path
            ):
                raise ValueError("Protocol zero scoring budget evidence changed")
        return zero_domain(trial["task_name"], decision["reason"], decision["category"])
    from harbor_agent_infra.recovery.decision import assess_trial

    _, disposition = assess_trial(trial)
    if disposition.reason == "agent_budget_exhausted" and disposition.closed:
        return zero_domain(trial["task_name"], "agent_budget_exhausted")
    return None


def write_zero(path: Path, *, reason: str, category: str) -> dict:
    trial = json.loads(path.read_text())
    decision = {
        "schema_version": "protocol-zero.v1",
        "closed_at": datetime.now(UTC).isoformat(),
        "trial_id": trial["id"],
        "result_sha256": file_digest(path),
        "evidence_sha256": evidence_digest(trial),
        "category": category,
        "reason": reason,
        "score": 0.0,
        "score_source": "protocol_zero",
    }
    ledger_path = path.parent / "attempt-ledger.json"
    if ledger_path.is_file():
        decision["ledger_sha256"] = file_digest(ledger_path)
    from harbor_agent_infra.resume.io import write_object

    write_object(path.parent / "protocol-zero.json", decision)
    return zero_domain(trial["task_name"], reason, category)
