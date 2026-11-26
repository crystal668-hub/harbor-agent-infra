"""Merge-only evidence for an authorized replacement of an unpersisted Trial."""

from __future__ import annotations

import hashlib
from pathlib import Path

from harbor.models.trial.config import TrialConfig


def validate_interrupted(root: Path, receipt: dict, slot, candidate) -> dict:
    from harbor_agent_infra.recovery.native_plan import read_json

    def bound(relative):
        path = (root / relative).resolve()
        if not path.is_relative_to(root.resolve()) or path.is_symlink():
            raise ValueError("Interrupted evidence escapes recovery input")
        return path

    if (
        receipt.get("schema_version") != "interrupted-recovery.v1"
        or type(receipt.get("ordinal")) is not int
        or receipt.get("ordinal") != 1
        or "native_trial_id" not in receipt
        or receipt.get("native_trial_id") is not None
        or receipt.get("original_trial_id") != slot.original_trial["id"]
        or receipt.get("task_name") != slot.record["task_name"]
        or receipt.get("successor_trial_id") != candidate.trial["id"]
        or candidate.ordinal != 2
        or receipt.get("successor_sha256")
        != hashlib.sha256(candidate.path.read_bytes()).hexdigest()
        or not receipt.get("reason")
    ):
        raise ValueError("Interrupted attempt identity or successor mismatch")
    files = receipt.get("files") or {}
    required = {"config.json", "ledger.json", "authorization.json"}
    if not required.issubset(files):
        raise ValueError("Incomplete interrupted attempt evidence")
    directory = bound(receipt["evidence_directory"])
    if not directory.is_relative_to((root / "interrupted-evidence").resolve()):
        raise ValueError("Interrupted evidence must be in the published evidence directory")
    actual = {str(p.relative_to(directory)) for p in directory.rglob("*") if p.is_file()}
    if actual != set(files) or any(p.is_symlink() for p in directory.rglob("*")):
        raise ValueError("Interrupted evidence inventory changed")
    for name, checksum in files.items():
        path = bound(str(Path(receipt["evidence_directory"]) / name))
        if (
            not path.is_relative_to(directory)
            or hashlib.sha256(path.read_bytes()).hexdigest() != checksum
        ):
            raise ValueError("Interrupted evidence hash mismatch")
    if (directory / "result.json").exists() or (directory / "resume-checkpoint.json").exists():
        raise ValueError("Interrupted attempt has native identity; use ordinary recovery")
    original_config = TrialConfig.model_validate(read_json(directory / "config.json"))
    next_config = TrialConfig.model_validate(candidate.trial["config"])
    # A resumed Job may assign a new Trial name and directory, never new execution conditions.
    exclude = {"trial_name", "trials_dir"}
    if original_config.model_dump(exclude=exclude) != next_config.model_dump(exclude=exclude):
        raise ValueError("Interrupted and successor execution conditions differ")
    if (original_config.task.path is None
            or original_config.task.path.name != slot.record["task_name"]):
        raise ValueError("Interrupted task differs from slot")
    authorization = read_json(directory / "authorization.json")
    if (
        authorization.get("approval_source") != "human"
        or authorization.get("action") != "replace_unpersisted_trial"
        or authorization.get("original_trial_id") != slot.original_trial["id"]
        or authorization.get("task_name") != slot.record["task_name"]
        or not authorization.get("authorization")
    ):
        raise ValueError("Missing bound human interrupted replacement authorization")
    ledger = read_json(directory / "ledger.json")
    origin = slot.original_path.parent.parent.name + "::" + slot.record["task_name"]
    identity = ledger.get("identity") or {}
    entries = ledger.get("engineering") or []
    if (
        identity.get("original_trial_id") != slot.original_trial["id"]
        or identity.get("slot_id") != origin
        or identity.get("run_id") != authorization.get("run_id")
        or len(entries) != 2
        or [(e.get("ordinal"), e.get("status")) for e in entries]
        != [(1, "interrupted"), (2, "completed")]
        or entries[1].get("result_sha256") != receipt["successor_sha256"]
    ):
        raise ValueError("Interrupted recovery budget is not reconciled")
    return {
        **receipt,
        "trial_id": None,
        "status": "interrupted_identity_missing",
        "evidence_directory": str(directory),
    }
