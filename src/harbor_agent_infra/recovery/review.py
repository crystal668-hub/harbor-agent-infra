"""Human decisions bound to the current native evidence and budget."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from harbor_agent_infra.recovery.ledger import digest


def file_digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def trial_binding(path: Path) -> dict:
    trial = json.loads(path.read_text())
    return {
        "trial_id": str(trial["id"]),
        "task_name": trial["task_name"],
        "result_sha256": file_digest(path),
        "conditions_sha256": digest(trial.get("config")),
    }


def validate_review(decision: dict, path: Path, *, action: str, used: int) -> None:
    expected = trial_binding(path)
    if (
        decision.get("schema_version") != "recovery-approval.v2"
        or decision.get("approval_source") != "human"
        or decision.get("action") != action
        or type(decision.get("budget_used")) is not int
        or decision["budget_used"] != used
        or decision.get("budget_limit") != 2
        or any(decision.get(k) != v for k, v in expected.items())
        or not all(
            isinstance(decision.get(k), str) and decision[k].strip()
            for k in ("approval_id", "authorization", "reason")
        )
    ):
        raise ValueError("Review must bind current Trial, evidence, action and remaining budget")
    if action == "agent_replacement" and decision.get("category") != "engineering":
        raise ValueError("Agent replacement requires an engineering adjudication")
    if action == "score_repair" and (
        decision.get("category") != "engineering" or decision.get("execution_validity") != "valid"
    ):
        raise ValueError("Score repair requires a human finding that the execution is valid")
    files = decision.get("files", {})
    if not isinstance(files, dict):
        raise ValueError("Invalid review file bindings")
    for relative, checksum in files.items():
        target = (path.parent / relative).resolve()
        if not target.is_relative_to(path.parent.resolve()) or file_digest(target) != checksum:
            raise ValueError("Review evidence changed")


def scoring_review(path: Path, answer: str, used: int, review_path: Path | None = None) -> dict:
    target = review_path or path.parent / "scoring-review.json"
    if not target.is_file():
        raise ValueError("Scoring failure is pending human review; provide scoring-review.json")
    decision = json.loads(target.read_text())
    validate_review(decision, path, action="score_repair", used=used)
    if decision.get("answer_sha256") != digest(answer):
        raise ValueError("Scoring review answer changed")
    return decision
