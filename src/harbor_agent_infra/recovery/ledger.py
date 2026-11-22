"""Durable, identity-bound budgets shared by scoring and recovery entry points.

The file lock protects ledger transactions, not the lifetime of verifier processes.
"""

from __future__ import annotations

import fcntl
import hashlib
import json
import math
import os
import tempfile
import uuid
from contextlib import contextmanager
from dataclasses import dataclass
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
    expected_used: int | None = None,
) -> dict:
    if kind not in {"engineering", "scoring"} or type(limit) is not int or limit != 2:
        raise LedgerError("Only fixed two-attempt replacement budgets are supported")
    with transaction(path) as value:
        entries = value[kind]
        if expected_used is not None and len(entries) != expected_used:
            raise LedgerError("Scoring approval budget changed before reservation")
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


def scoring_identity(trial: dict, answer: str) -> dict:
    from harbor.models.trial.config import VerifierConfig

    config = trial.get("config") or {}
    # Native model serialization fills defaults during snapshot projection; hash semantics.
    verifier = VerifierConfig.model_validate(config.get("verifier") or {}).model_dump(mode="json")
    return {
        "trial_id": str(trial["id"]),
        "task_name": trial["task_name"],
        "answer_sha256": digest(answer),
        "verifier_sha256": digest(
            {
                "verifier": verifier,
                "timeout_multiplier": config.get("timeout_multiplier", 1.0),
                "verifier_timeout_multiplier": config.get("verifier_timeout_multiplier"),
            }
        ),
        "task_checksum": trial.get("task_checksum"),
    }


def validate_domain(domain: dict, trial: dict, answer: str | None = None) -> dict:
    """Validate a scored result before it can be persisted or selected."""
    track, task_id = trial["task_name"].split("__", 1)
    score = (domain.get("scores") or {}).get("score") if isinstance(domain, dict) else None
    if (
        not isinstance(domain, dict)
        or domain.get("status") != "scored"
        or type(score) not in (int, float)
        or not math.isfinite(score)
        or domain.get("track", track) != track
        or domain.get("task_id", task_id) != task_id
    ):
        raise LedgerError("Invalid scoring result schema or task identity")
    response = (domain.get("raw_answer") or {}).get("response")
    if answer is not None and response is not None and response != answer:
        raise LedgerError("Scoring result answer changed")
    return {**domain, "track": track, "task_id": task_id}


@dataclass(frozen=True)
class ScoringState:
    """Validated read-only budget and outcome; initial scoring is never a repair."""

    identity: dict | None
    initial_scoring: dict | None
    attempts: tuple[dict, ...]
    domain_result: dict | None
    ledger_sha256: str | None

    @property
    def used(self) -> int:
        return len(self.attempts)

    @property
    def needs_reconciliation(self) -> bool:
        return any(
            a.get("status") in {"reserved", "interrupted", "not_started"}
            for a in (self.initial_scoring or {}, *self.attempts)
        )

    @property
    def exhausted(self) -> bool:
        return (
            self.domain_result is None
            and self.used == 2
            and all(a["status"] == "failed" for a in self.attempts)
        )


def scoring_state(path: Path, *, trial: dict, answer: str | None = None) -> ScoringState:
    """Bind every repair and completed score to the current Trial and answer."""
    value = _read(path)
    entries = value["scoring"]
    initial = value.get("initial_scoring")
    binding = value.get("identity")
    statuses = {"reserved", "failed", "completed", "interrupted", "not_started"}
    if initial is not None and (
        not isinstance(initial, dict)
        or initial.get("trial_id") != str(trial["id"])
        or initial.get("status") not in statuses
    ):
        raise LedgerError("Initial scoring identity or status changed")
    has_result = bool(initial and initial.get("domain_result"))
    if entries or has_result:
        if not isinstance(binding, dict):
            raise LedgerError("Scoring repairs require a complete identity binding")
    if binding is not None:
        if not isinstance(binding, dict):
            raise LedgerError("Invalid scoring identity binding")
        harness = ((trial.get("config") or {}).get("agent") or {}).get("name")
        if answer is None and harness in {"codex", "claude-code", "hermes", "openclaw"}:
            from harbor_agent_infra.resume.answers import final_answer

            final = final_answer(path.parent / "agent", harness)
            if final is None:
                raise LedgerError("Scoring final answer is unavailable")
            answer = final.text
        expected = scoring_identity(trial, answer or "")
        if answer is None:
            expected["answer_sha256"] = binding.get("answer_sha256")
        if (
            set(binding) != set(expected)
            or binding != expected
            or not isinstance(binding.get("answer_sha256"), str)
            or len(binding["answer_sha256"]) != 64
        ):
            raise LedgerError("Scoring Trial, answer, task or verifier identity changed")
    seen = set()
    for ordinal, entry in enumerate(entries, 1):
        if (
            not isinstance(entry, dict)
            or entry.get("trial_id") != str(trial["id"])
            or type(entry.get("ordinal")) is not int
            or entry["ordinal"] != ordinal
            or entry.get("status") not in statuses
            or not isinstance(entry.get("reservation_id"), str)
            or not entry["reservation_id"]
            or entry["reservation_id"] in seen
        ):
            raise LedgerError("Invalid scoring repair identity, ordinal or reservation")
        seen.add(entry["reservation_id"])
        if entry["status"] == "completed" and not entry.get("domain_result"):
            raise LedgerError("Completed scoring repair has no result")
    checksum = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
    selected = None
    for ordinal, entry in enumerate([initial or {}, *entries]):
        if entry.get("domain_result") is not None:
            if entry.get("status") != "completed":
                raise LedgerError("Only completed scoring attempts may carry a result")
            domain = validate_domain(entry["domain_result"], trial, answer)
            if selected is None:
                selected = {
                    **domain,
                    "scoring_source": "score_repair" if ordinal else "initial_scoring",
                    "closed": True,
                    "scoring_evidence": {
                        "trial_id": str(trial["id"]),
                        "ledger_sha256": checksum,
                        "identity": binding,
                        "ordinal": ordinal,
                    },
                }
    return ScoringState(binding, initial, tuple(entries), selected, checksum)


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
    native = directory / (
        "result.json" if (directory / "result.json").exists() else "resume-checkpoint.json"
    )
    trial = json.loads(native.read_text())
    return scoring_state(path, trial=trial).domain_result
