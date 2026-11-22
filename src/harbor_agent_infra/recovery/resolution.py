"""Protocol reward dispositions that preserve the original verifier evidence."""

from __future__ import annotations

import json
import math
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
        "effective_reward": 0.0,
        "reward": 0.0,
        "scoring_source": "protocol_zero",
        "reason": reason,
        "failure_category": category,
        "closed": True,
    }


def is_protocol_zero(domain: dict | None) -> bool:
    source = str((domain or {}).get("scoring_source") or "")
    return source == "protocol_zero" or source.endswith("_protocol_zero")


def apply_effective_reward(trial: dict, domain: dict | None) -> tuple[dict, dict | None]:
    """Project a validated disposition, preserving the source reward as evidence."""
    projected = json.loads(json.dumps(trial))
    source = str((domain or {}).get("scoring_source") or "")
    if not (
        is_protocol_zero(domain)
        or source in {"score_repair", "initial_scoring"}
        or source.startswith("operator_")
    ):
        return projected, None
    from harbor_agent_infra.recovery.ledger import validate_domain

    validated = validate_domain(domain, trial)
    score = validated["scores"]["score"]
    if is_protocol_zero(domain) and score != 0:
        raise ValueError("Protocol zero must have zero effective reward")
    original = (projected.get("verifier_result") or {}).get("rewards")
    projected["verifier_result"] = {"rewards": {"vgb_score": score, "reward": score}}
    return projected, {
        "schema_version": "effective-reward-disposition.v2",
        "trial_id": str(trial["id"]),
        "score_source": "protocol_zero" if is_protocol_zero(domain) else source,
        "effective_reward": score,
        "original_verifier_reward": original,
        "original_verifier_result": trial.get("verifier_result"),
        "source_evidence_sha256": evidence_digest(trial),
        "scoring_evidence": domain.get("scoring_evidence"),
        "reason": domain.get("reason"),
    }


def source_trial_evidence(path: Path, trial: dict) -> dict:
    """Recover bound native reward evidence when auditing a projected representative."""
    receipt = path.parent / "effective-reward-disposition.json"
    if not receipt.is_file():
        return trial
    value = json.loads(receipt.read_text())
    rewards = (trial.get("verifier_result") or {}).get("rewards") or {}
    source = {**trial, "verifier_result": value.get("original_verifier_result")}
    if (
        value.get("schema_version") != "effective-reward-disposition.v2"
        or value.get("trial_id") != str(trial.get("id"))
        or evidence_digest(source) != value.get("source_evidence_sha256")
        or rewards.get("vgb_score") != value.get("effective_reward")
        or rewards.get("reward") != value.get("effective_reward")
    ):
        raise ValueError("Projected reward evidence changed")
    return source


def record_is_closed(record: dict) -> bool:
    """Protocol completion is independent from native execution error counts."""
    domain = record.get("vgb_domain_result") or {}
    score = (domain.get("scores") or {}).get("score")
    if (
        not record.get("scored")
        or domain.get("status") != "scored"
        or type(score) not in (int, float)
        or not math.isfinite(score)
        or record.get("evaluation_error")
        or record.get("execution_validity") in {"review", "scoring_pending"}
        or (record.get("execution_validity") == "engineering" and not is_protocol_zero(domain))
        or record.get("merge_action") in {"review", "scoring_pending", "unrecovered"}
    ):
        return False
    return bool(
        domain.get("closed")
        or is_protocol_zero(domain)
        or str(domain.get("scoring_source") or "").startswith("operator_")
        or record.get("execution_validity") == "valid"
        or (record.get("run_lifecycle_status") == "completed" and not record.get("failure_mode"))
    )


def project_record_score(record: dict) -> None:
    """Apply one selected score and its completion status to an Infra record."""
    domain = record.get("vgb_domain_result") or {}
    if domain and record.get("trial_result"):
        native = record["trial_result"]
        effective, disposition = apply_effective_reward(native, domain)
        if disposition:
            raw = record.setdefault("raw", {})
            raw.setdefault("source_harbor_trial_result", raw.get("harbor_trial_result", native))
            record["trial_result"] = effective
            record["effective_reward_disposition"] = disposition
        record["score_source"] = (disposition or {}).get(
            "score_source", domain.get("scoring_source") or "official_vgb"
        )
        record["effective_reward"] = (domain.get("scores") or {}).get("score")
    record["protocol_completion_status"] = (
        "completed" if record_is_closed(record) else "pending_review"
    )


def protocol_domain(path: Path, trial: dict) -> dict | None:
    from harbor_agent_infra.recovery import ledger
    from harbor_agent_infra.recovery.decision import assess_trial

    trial = source_trial_evidence(path, trial)
    _, disposition = assess_trial(trial)
    if disposition.reason == "agent_budget_exhausted" and disposition.closed:
        return zero_domain(trial["task_name"], "agent_budget_exhausted")
    ledger_file = ledger.ledger_path(path.parent)
    state = ledger.scoring_state(ledger_file, trial=trial)
    if state.domain_result:
        return None
    if state.exhausted:
        domain = zero_domain(trial["task_name"], "scoring_repair_budget_exhausted", "engineering")
        domain["scoring_evidence"] = {
            "trial_id": str(trial["id"]),
            "ledger_sha256": state.ledger_sha256,
            "identity": state.identity,
            "repairs_used": state.used,
            "finished_at": state.attempts[-1].get("finished_at"),
        }
        # A persisted disposition is evidence too; reject stale sidecars below.
    else:
        domain = None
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
        if decision.get("reason") == "scoring_repair_budget_exhausted":
            if not state.exhausted:
                raise ValueError("Protocol zero requires two verified failed scoring repairs")
            return domain
        if decision.get("reason") == "engineering_replacement_budget_exhausted" and decision.get(
            "budget"
        ) != {"kind": "engineering", "used": 2, "limit": 2}:
            raise ValueError("Engineering zero requires verified exhausted budget")
        return zero_domain(trial["task_name"], decision["reason"], decision["category"])
    return domain


def write_zero(
    path: Path,
    *,
    reason: str,
    category: str,
    engineering_used: int | None = None,
) -> dict:
    projected = json.loads(path.read_text())
    trial = source_trial_evidence(path, projected)
    if reason == "engineering_replacement_budget_exhausted" and engineering_used != 2:
        raise ValueError("Engineering zero requires verified exhausted budget")
    if reason == "scoring_repair_budget_exhausted":
        resolved = protocol_domain(path, trial)
        if not resolved or resolved.get("reason") != reason:
            raise ValueError("Scoring zero requires verified exhausted budget")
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
    if reason == "engineering_replacement_budget_exhausted":
        decision["budget"] = {"kind": "engineering", "used": engineering_used, "limit": 2}
    ledger_path = path.parent / "attempt-ledger.json"
    if ledger_path.is_file():
        decision["ledger_sha256"] = file_digest(ledger_path)
    from harbor_agent_infra.resume.io import write_object

    write_object(path.parent / "protocol-zero.json", decision)
    return protocol_domain(path, projected)
