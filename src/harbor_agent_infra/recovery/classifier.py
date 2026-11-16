"""Stage-aware failure classification; classification alone never authorizes retries."""

from __future__ import annotations

from typing import Any

from harbor_agent_infra.contracts.failure_types import (
    KNOWN_PATTERNS,
    FailureCategory,
    FailureClassification,
)


def failure_phase(trial: dict | None, kind: str | None = None) -> str:
    trial = trial or {}
    if kind == "AgentTimeoutError":
        return "agent_execution"
    if kind and "verifier" in kind.lower():
        return "scoring"
    for field, phase in (
        ("verifier", "scoring"),
        ("agent_execution", "agent_execution"),
        ("agent_setup", "agent_setup"),
        ("environment_setup", "environment"),
    ):
        if (trial.get(field) or {}).get("started_at"):
            return phase
    return "unknown"


def classify_failure(
    exception_type: str | None,
    exception_message: str | None,
    logs: str | None = None,
    exit_code: int | None = None,
    **extra_context: Any,
) -> FailureClassification:
    phase = str(extra_context.get("phase") or extra_context.get("failure_phase") or "unknown")
    text = " ".join(filter(None, (exception_type, exception_message, logs))).lower()
    evidence = {
        "exception_type": exception_type,
        "exception_message": exception_message,
        "exit_code": exit_code,
        "source": "structured_and_phase",
    }

    def result(category, reason, confidence=1.0, *, at=None):
        return FailureClassification(
            category,
            reason,
            category == FailureCategory.ENGINEERING,
            evidence,
            confidence,
            phase=at or phase,
        )

    if exception_type == "AgentTimeoutError":
        return result(FailureCategory.CAPABILITY, "Agent exceeded time limit", at="agent_execution")
    if (
        phase == "scoring"
        or (exception_type and "verifier" in exception_type.lower())
        or any(
            token in text for token in ("vgb runtime error", "verifier crashed", "scoring failed")
        )
    ):
        return result(
            FailureCategory.PENDING_REVIEW, "Scoring validity requires human review", at="scoring"
        )
    if exception_type == "OutOfMemoryError" or any(
        token in text
        for token in (
            "out of memory",
            "oom killed",
            "cannot allocate memory",
            "memory limit exceeded",
        )
    ):
        return result(FailureCategory.PENDING_REVIEW, "Out of memory evidence requires review", 0.8)
    if exit_code in (137, 143):
        return result(FailureCategory.PENDING_REVIEW, "Process termination requires review", 0.6)
    if exception_type in {"AgentSafetyRefusalError", "SafetyRefusalError"}:
        return result(FailureCategory.CAPABILITY, "Agent safety refusal", at="agent_execution")
    if exception_type in {
        "NetworkConnectionError",
        "ApiRateLimitError",
        "AuthenticationError",
        "AgentAuthenticationError",
        "ApiUsageLimitError",
        "ModelNotFoundError",
    }:
        return result(FailureCategory.ENGINEERING, "Provider or setup service failure")
    if exception_type in KNOWN_PATTERNS and exception_type != "AgentError":
        known = KNOWN_PATTERNS[exception_type]
        return result(
            known.category,
            known.reason,
            known.confidence,
            at=phase if phase != "unknown" else known.phase,
        )
    if phase == "agent_setup" and any(
        token in text
        for token in (
            "downloads.claude.ai",
            "ssl_connect",
            "could not resolve host",
            "socket is closed",
        )
    ):
        return result(FailureCategory.ENGINEERING, "Agent setup download or network failure")
    if (phase in {"environment", "agent_setup", "agent_execution"}) and any(
        token in text
        for token in (
            "connection refused",
            "connection timeout",
            "network timeout",
            "network unreachable",
            "no route to host",
            "dns resolution failed",
            "http 429",
            "429 too many requests",
        )
    ):
        return result(FailureCategory.ENGINEERING, "Network or provider service failure", 0.9)
    if phase in {"environment", "agent_setup"} and any(
        token in text
        for token in (
            "disk full",
            "no space left",
            "enospc",
            "manifest unknown",
            "image not found",
            "pull access denied",
            "authentication required",
        )
    ):
        return result(FailureCategory.ENGINEERING, "Environment or installation failure", 0.9)
    return result(
        FailureCategory.PENDING_REVIEW, f"Unclassified failure: {exception_type or 'unknown'}", 0.3
    )
