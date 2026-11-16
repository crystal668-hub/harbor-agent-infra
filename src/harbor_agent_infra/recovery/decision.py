"""Shared failure disposition rules used by recovery entry points."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from harbor_agent_infra.contracts.failure_types import FailureCategory


class DispositionAction(StrEnum):
    RETAIN = "retain"
    AGENT_REPLACEMENT = "agent_replacement"
    SCORE_REPAIR = "score_repair"
    PROTOCOL_ZERO = "protocol_zero"
    HOLD = "hold"


@dataclass(frozen=True)
class FailureDisposition:
    action: DispositionAction
    closed: bool
    score: float | None = None
    score_source: str | None = None
    reason: str = ""


def resolve_disposition(
    category: FailureCategory,
    *,
    phase: str = "unknown",
    exception_type: str | None = None,
    engineering_used: int = 0,
    scoring_used: int = 0,
    approved: bool = False,
    has_verified_score: bool = False,
    has_final_answer: bool = False,
) -> FailureDisposition:
    """Resolve the next action without selecting a score by preference.

    This function deliberately does not inspect free-form logs. Callers must
    classify evidence first and pass the resulting phase/category here.
    """
    if exception_type == "AgentTimeoutError":
        return FailureDisposition(
            DispositionAction.PROTOCOL_ZERO,
            True,
            0.0,
            "protocol_zero",
            "agent_budget_exhausted",
        )
    if has_verified_score and category != FailureCategory.PENDING_REVIEW:
        return FailureDisposition(
            DispositionAction.RETAIN,
            True,
            None,
            "official_vgb",
            "verified_score_available",
        )
    if category == FailureCategory.ENGINEERING:
        if engineering_used >= 2:
            return FailureDisposition(
                DispositionAction.PROTOCOL_ZERO,
                True,
                0.0,
                "protocol_zero",
                "engineering_replacement_budget_exhausted",
            )
        if approved:
            return FailureDisposition(
                DispositionAction.AGENT_REPLACEMENT,
                False,
                None,
                None,
                "engineering_replacement_approved",
            )
        return FailureDisposition(
            DispositionAction.HOLD,
            False,
            None,
            None,
            "engineering_review_required",
        )
    if category == FailureCategory.PENDING_REVIEW:
        if phase == "scoring" and has_final_answer and scoring_used < 2 and approved:
            return FailureDisposition(
                DispositionAction.SCORE_REPAIR,
                False,
                None,
                None,
                "scoring_repair_approved",
            )
        if phase == "scoring" and scoring_used >= 2:
            return FailureDisposition(
                DispositionAction.PROTOCOL_ZERO,
                True,
                0.0,
                "protocol_zero",
                "scoring_repair_budget_exhausted",
            )
        return FailureDisposition(
            DispositionAction.HOLD,
            False,
            None,
            None,
            "manual_review_required",
        )
    return FailureDisposition(
        DispositionAction.RETAIN,
        True,
        None,
        "official_vgb" if has_verified_score else None,
        "capability_observation",
    )


def assess_trial(
    trial: dict,
    *,
    has_verified_score: bool = False,
    has_final_answer: bool = False,
    engineering_used: int = 0,
    scoring_used: int = 0,
    approved: bool = False,
):
    """The shared classification and next-action kernel for native Trial evidence."""
    from harbor_agent_infra.recovery.classifier import classify_failure, failure_phase

    exception = trial.get("exception_info") or {}
    kind = exception.get("exception_type")
    phase = failure_phase(trial, kind)
    classification = classify_failure(kind, exception.get("exception_message"), phase=phase)
    if not trial.get("finished_at") or kind == "CancelledError":
        return classification, FailureDisposition(
            DispositionAction.HOLD, False, reason="interrupted"
        )
    if not kind and has_verified_score:
        return classification, FailureDisposition(
            DispositionAction.RETAIN, True, score_source="official_vgb",
            reason="verified_score_available",
        )
    disposition = resolve_disposition(
        classification.category,
        phase=phase,
        exception_type=kind,
        engineering_used=engineering_used,
        scoring_used=scoring_used,
        approved=approved,
        has_verified_score=has_verified_score,
        has_final_answer=has_final_answer,
    )
    return classification, disposition
