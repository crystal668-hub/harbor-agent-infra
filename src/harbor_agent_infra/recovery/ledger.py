"""Durable, identity-bound budgets shared by scoring and recovery entry points.

The file lock protects ledger transactions, not the lifetime of verifier processes.
"""

from __future__ import annotations

import fcntl
import hashlib
import json
import os
import tempfile
import uuid
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path


class LedgerError(ValueError):
    """Evidence or persisted budget does not authorize the requested action."""


class BudgetExhausted(LedgerError):
    """The two additional attempts have already been consumed."""


def digest(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, default=str).encode()).hexdigest()


def _read(path: Path) -> dict:
    if not path.is_file():
        return {"schema_version": "attempt-ledger.v1", "engineering": [], "scoring": []}
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict) or value.get("schema_version") != "attempt-ledger.v1":
        raise LedgerError(f"Invalid attempt ledger: {path}")
    for kind in ("engineering", "scoring"):
        if not isinstance(value.get(kind), list) or len(value[kind]) > 2:
            raise LedgerError(f"Invalid {kind} budget")
    return value


def _write(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".ledger-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(value, stream, indent=2, sort_keys=True)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


@contextmanager
def transaction(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.with_suffix(".lock").open("a") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        try:
            value = _read(path)
            yield value
            _write(path, value)
        finally:
            fcntl.flock(stream, fcntl.LOCK_UN)


def ledger_path(directory: Path, legacy_name: str | None = None) -> Path:
    """Return the common path without writing during reads or dry-runs."""
    return directory / "attempt-ledger.json"


def bind(path: Path, identity: dict) -> None:
    with transaction(path) as value:
        if value.get("identity") not in (None, identity):
            raise LedgerError("Ledger Trial, answer or execution conditions changed")
        value["identity"] = identity


def reserve(
    path: Path,
    kind: str,
    *,
    limit: int = 2,
    trial_id: str | None = None,
    approval_id: str | None = None,
) -> dict:
    if kind not in {"engineering", "scoring"} or type(limit) is not int or limit != 2:
        raise LedgerError("Only fixed two-attempt replacement budgets are supported")
    with transaction(path) as value:
        entries = value[kind]
        if approval_id and any(a.get("approval_id") == approval_id for a in entries):
            raise LedgerError("Approval has already been consumed")
        if len(entries) >= limit:
            raise BudgetExhausted(f"{kind} budget exhausted")
        entry = {
            "reservation_id": str(uuid.uuid4()),
            "approval_id": approval_id,
            "kind": kind,
            "ordinal": len(entries) + 1,
            "trial_id": trial_id,
            "status": "reserved",
            "reserved_at": datetime.now(UTC).isoformat(),
        }
        entries.append(entry)
        return dict(entry)


def finish(
    path: Path,
    reservation_id: str,
    *,
    status: str,
    result_sha256: str | None = None,
    domain_result: dict | None = None,
) -> dict:
    if status not in {"failed", "completed", "interrupted", "not_started"}:
        raise LedgerError("Invalid ledger terminal status")
    with transaction(path) as value:
        for kind in ("engineering", "scoring"):
            for entry in value[kind]:
                if entry.get("reservation_id") != reservation_id:
                    continue
                if entry["status"] != "reserved":
                    raise LedgerError("Reservation is already terminal")
                entry.update(
                    status=status,
                    result_sha256=result_sha256,
                    finished_at=datetime.now(UTC).isoformat(),
                )
                if domain_result is not None:
                    entry["domain_result"] = domain_result
                return dict(entry)
        raise LedgerError("Unknown ledger reservation")


def attempts(path: Path, kind: str) -> list[dict]:
    if kind not in {"engineering", "scoring"}:
        raise LedgerError(f"Unknown ledger budget: {kind}")
    return list(_read(path)[kind])


def scoring_state(path: Path) -> dict:
    """Summarize scoring repairs without treating reservations as failed attempts."""
    entries = attempts(path, "scoring")
    statuses = [entry.get("status") for entry in entries]
    if any(status not in {"reserved", "failed", "completed", "interrupted", "not_started"}
           for status in statuses):
        raise LedgerError("Invalid scoring repair status")
    return {
        "attempts": entries,
        "reserved": statuses.count("reserved"),
        "failed": statuses.count("failed"),
        "completed": statuses.count("completed"),
        "interrupted": statuses.count("interrupted"),
        "not_started": statuses.count("not_started"),
        "needs_reconciliation": any(
            status in {"reserved", "interrupted"} for status in statuses
        ),
        "exhausted": statuses.count("failed") >= 2,
    }


def initial_score(path: Path, *, trial_id: str, status: str) -> None:
    """Record the original invocation separately from the two repair attempts."""
    with transaction(path) as value:
        old = value.get("initial_scoring")
        entry = {"trial_id": trial_id, "status": status}
        if old is not None and old != entry:
            raise LedgerError("Initial scoring identity or outcome changed")
        value["initial_scoring"] = entry


def repaired_domain(directory: Path) -> dict | None:
    path = ledger_path(directory)
    if not path.exists():
        return None
    value = _read(path)
    native = directory / (
        "result.json" if (directory / "result.json").exists() else "resume-checkpoint.json"
    )
    if value.get("identity"):
        trial = json.loads(native.read_text())
        if value["identity"].get("trial_id") != str(trial.get("id")) or value["identity"].get(
            "task_name"
        ) != trial.get("task_name"):
            raise LedgerError("Repaired score Trial identity changed")
    binding = value.get("identity")
    if binding:
        config = trial.get("config") or {}
        conditions = digest({k: config.get(k) for k in (
            "verifier", "timeout_multiplier", "verifier_timeout_multiplier")})
        if binding.get("verifier_sha256") != conditions:
            raise LedgerError("Repaired score verifier conditions changed")
        harness = (config.get("agent") or {}).get("name")
        if harness in {"codex", "claude-code", "hermes", "openclaw"}:
            from harbor_agent_infra.resume.answers import final_answer

            answer = final_answer(directory / "agent", harness)
            if answer is None or digest(answer.text) != binding["answer_sha256"]:
                raise LedgerError("Repaired final answer changed")
    entries = [value.get("initial_scoring") or {}, *value["scoring"]]
    for entry in reversed(entries):
        if entry.get("status") == "completed" and entry.get("domain_result"):
            import math

            domain = entry["domain_result"]
            score = (domain.get("scores") or {}).get("score")
            if (domain.get("status") != "scored" or type(score) not in (int, float)
                    or not math.isfinite(score)):
                raise LedgerError("Invalid repaired score")
            return domain
    return None
