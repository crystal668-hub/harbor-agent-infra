"""Canonical, cross-directory recovery claims with transactional budgets."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from harbor_agent_infra.contracts.failure_types import FailureCategory, FailureClassification
from harbor_agent_infra.recovery import ledger
from harbor_agent_infra.recovery.review import validate_review


def registry_path(manifest, slot) -> Path:
    from harbor_agent_infra.recovery.control_state import control_path

    return control_path(
        "recovery", f"{manifest.run_name}\0{slot.slot_id}\0{slot.original_trial_id}"
    )


def approval_for(manifest, slot) -> dict:
    decisions = [
        a for a in manifest.metadata.get("approvals", []) if a.get("slot_id") == slot.slot_id
    ]
    if len(decisions) != 1:
        raise ValueError("Recovery requires one evidence-bound approval per slot")
    return decisions[0]


def validate_approval(manifest, slot) -> dict:
    decision = approval_for(manifest, slot)
    path = Path(decision.get("result_path", ""))
    source = Path(manifest.metadata.get("run_dir") or ".").resolve()
    if not path.resolve().is_relative_to(source):
        raise ValueError("Approved current Trial is outside source snapshot")
    validate_review(decision, path, action="agent_replacement", used=slot.substitution_count)
    if (
        decision.get("run_id") != manifest.run_name
        or decision.get("original_trial_id") != slot.original_trial_id
        or decision.get("next_ordinal") != slot.substitution_count + 1
        or not manifest.metadata.get("run_dir")
    ):
        raise ValueError("Recovery approval origin or next ordinal changed")
    trial = json.loads(path.read_text())
    from harbor_agent_infra.recovery.native_plan import assessment

    validity, domain = assessment(path, trial)
    if validity == "valid" or domain is not None:
        from harbor_agent_infra.timeout_rerun.outcomes import invalid_answer_review

        harness = (trial.get("config", {}).get("agent") or {}).get("name")
        if not harness:
            harness = {
                "adapters.preinstalled:CodexAgent": "codex",
                "adapters.codex:CodexAgent": "codex",
            }.get((trial.get("config", {}).get("agent") or {}).get("import_path"))
        accepted = (
            invalid_answer_review(
                path,
                {"harness": harness},
                decision,
                {"status": "completed", "score": (domain or {}).get("scores", {}).get("score", 0)},
                allow_interrupted_progress=True,
            )
            if harness
            else False
        )
        if not accepted:
            raise ValueError("A valid observation cannot be replaced for a better score")
    if decision.get("phase") not in {
        "agent_setup",
        "agent_execution",
        "environment",
        "output_collection",
    }:
        raise ValueError("Agent replacement requires a reviewed non-scoring phase")
    results = source / "results.json"
    if results.is_file():
        records = json.loads(results.read_text()).get("results", [])
        matches = [r for r in records if r.get("task_name") == slot.task_id]
        if len(matches) != 1:
            raise ValueError("Approval does not identify one current source slot")
        row = matches[0]
        current = (row.get("final_attempt") or {}).get("trial_id") or (
            row.get("trial_result") or {}
        ).get("id")
        if current and str(current) != decision["trial_id"]:
            raise ValueError("Approval is not bound to the current representative")
    return decision


def effective_classification(manifest, slot) -> FailureClassification:
    """Return the dispatch classification while preserving the automatic result."""
    original = slot.failure_classification
    if original.category == FailureCategory.ENGINEERING:
        if manifest.metadata.get("approvals"):
            validate_approval(manifest, slot)
        return original
    if original.category != FailureCategory.PENDING_REVIEW:
        return original
    decision = validate_approval(manifest, slot)
    if decision.get("category") != FailureCategory.ENGINEERING.value:
        return original
    return FailureClassification(
        category=FailureCategory.ENGINEERING,
        reason=f"human adjudication: {decision['reason']}",
        is_substitutable=True,
        evidence={
            **original.evidence,
            "adjudication": {
                "approval_id": decision["approval_id"],
                "category": decision["category"],
                "phase": decision["phase"],
                "action": decision["action"],
                "result_sha256": decision["result_sha256"],
            },
        },
        confidence=1.0,
        phase=decision["phase"],
        review_required=False,
    )


def claim_approval(manifest, slot) -> dict:
    decision = validate_approval(manifest, slot)
    path = registry_path(manifest, slot)
    identity = {
        "run_id": manifest.run_name,
        "slot_id": slot.slot_id,
        "original_trial_id": slot.original_trial_id,
    }
    ledger.bind(path, identity)
    # Ordinals and approval consumption are checked under one filesystem lock.
    with ledger.transaction(path) as value:
        entries = value["engineering"]
        old = value.get("historical_engineering_used", 0)
        current = old + len(entries)
        if current == 0 and slot.substitution_count:
            # Import only an explicitly evidence-bound history; never trust a scalar alone.
            history = decision.get("history", [])
            if len(history) != slot.substitution_count:
                raise ValueError("Prior engineering attempts must be evidence-bound")
            for item in history:
                evidence = Path(item["path"])
                if hashlib.sha256(evidence.read_bytes()).hexdigest() != item["sha256"]:
                    raise ValueError("Historical engineering evidence changed")
            old = value["historical_engineering_used"] = len(history)
            current = old
        if any(entry.get("status") in {"reserved", "interrupted"} for entry in entries):
            raise ValueError("Interrupted or reserved recovery needs evidence reconciliation")
        if current != slot.substitution_count or current >= 2:
            raise ValueError("Recovery budget is stale, claimed or exhausted")
        if any(a.get("approval_id") == decision["approval_id"] for a in entries):
            raise ValueError("Recovery approval already consumed")
        entry = {
            "reservation_id": decision["approval_id"],
            "approval_id": decision["approval_id"],
            "ordinal": current + 1,
            "status": "reserved",
            "evidence": decision,
        }
        entries.append(entry)
    return {"path": str(path), "reservation_id": decision["approval_id"]}


def complete_claim(claim: dict | None, *, status: str) -> None:
    if claim:
        current = ledger.attempts(Path(claim["path"]), "engineering")
        if any(
            a["reservation_id"] == claim["reservation_id"] and a["status"] != "reserved"
            for a in current
        ):
            return
        ledger.finish(Path(claim["path"]), claim["reservation_id"], status=status)


def release_unstarted_claim(claim: dict | None) -> None:
    if not claim:
        return
    with ledger.transaction(Path(claim["path"])) as value:
        entries = value["engineering"]
        if entries and entries[-1]["reservation_id"] == claim["reservation_id"]:
            if entries[-1]["status"] != "reserved":
                raise ValueError("Cannot release started recovery claim")
            value.setdefault("unstarted_claims", []).append(entries.pop())
