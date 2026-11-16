"""Failure classification types for recovery system."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Any


class FailureCategory(StrEnum):
    """Categories of failures for recovery decision-making.

    CAPABILITY: Agent failed due to its own limitations (timeout, bad answer, low score).
                These are valid observations and should NOT be retried.

    ENGINEERING: Confirmed infrastructure/environment failures (image pull, network, auth, disk).
                 These are substitutable and can be retried (max 2 times).

    PENDING_REVIEW: The available evidence is insufficient to decide whether
                    the execution was valid or substitutable.
    """

    CAPABILITY = "capability"
    ENGINEERING = "engineering"
    PENDING_REVIEW = "pending_review"


@dataclass(frozen=True)
class FailureClassification:
    """Classification of a trial failure.

    Attributes:
        category: The failure category.
        reason: Human-readable explanation of the failure.
        is_substitutable: Whether this failure can be replaced with a retry.
        evidence: Structured evidence supporting the classification.
        confidence: Confidence level (0.0-1.0) of automatic classification.
    """

    category: FailureCategory
    reason: str
    is_substitutable: bool
    evidence: dict[str, Any]
    confidence: float = 1.0
    phase: str = "unknown"
    review_required: bool | None = None

    def __post_init__(self) -> None:
        """Validate consistency between category and substitutability."""
        if (
            self.category in {FailureCategory.CAPABILITY, FailureCategory.PENDING_REVIEW}
            and self.is_substitutable
        ):
            raise ValueError("CAPABILITY and PENDING_REVIEW failures must not be substitutable")
        if self.category == FailureCategory.ENGINEERING and not self.is_substitutable:
            raise ValueError("ENGINEERING failures must be substitutable")
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError(f"Confidence must be in [0, 1], got {self.confidence}")
        if self.category == FailureCategory.PENDING_REVIEW and self.review_required is False:
            raise ValueError("PENDING_REVIEW always requires human review")
        if self.review_required is None:
            object.__setattr__(
                self,
                "review_required",
                self.category == FailureCategory.PENDING_REVIEW,
            )


# Known failure patterns
KNOWN_PATTERNS: dict[str, FailureClassification] = {
    # Engineering failures
    "ImagePullError": FailureClassification(
        category=FailureCategory.ENGINEERING,
        reason="Failed to pull Docker image",
        is_substitutable=True,
        evidence={"type": "docker", "operation": "pull"},
        phase="environment",
    ),
    "NetworkError": FailureClassification(
        category=FailureCategory.ENGINEERING,
        reason="Network connectivity issue",
        is_substitutable=True,
        evidence={"type": "network"},
        phase="agent_execution",
    ),
    "AuthenticationError": FailureClassification(
        category=FailureCategory.ENGINEERING,
        reason="Authentication failure",
        is_substitutable=True,
        evidence={"type": "auth"},
        phase="agent_setup",
    ),
    "DockerException": FailureClassification(
        category=FailureCategory.ENGINEERING,
        reason="Docker operation failure",
        is_substitutable=True,
        evidence={"type": "docker"},
        phase="environment",
    ),
    "OutOfMemoryError": FailureClassification(
        category=FailureCategory.PENDING_REVIEW,
        reason="Container may have run out of memory; evidence requires review",
        is_substitutable=False,
        evidence={"type": "resource", "resource": "memory"},
        confidence=0.8,
    ),
    "DiskFullError": FailureClassification(
        category=FailureCategory.ENGINEERING,
        reason="Disk space exhausted",
        is_substitutable=True,
        evidence={"type": "resource", "resource": "disk"},
        phase="environment",
    ),
    # Capability failures
    "AgentTimeoutError": FailureClassification(
        category=FailureCategory.CAPABILITY,
        reason="Agent exceeded time limit",
        is_substitutable=False,
        evidence={"type": "timeout"},
        phase="agent_execution",
    ),
    "AgentError": FailureClassification(
        category=FailureCategory.CAPABILITY,
        reason="Agent encountered an internal error",
        is_substitutable=False,
        evidence={"type": "agent_error"},
        phase="agent_execution",
    ),
    # Scoring failures
    "VerifierRuntimeError": FailureClassification(
        category=FailureCategory.PENDING_REVIEW,
        reason="VGB verifier runtime error",
        is_substitutable=False,  # Rescore only, don't rerun agent
        evidence={"type": "verifier_runtime"},
        phase="scoring",
    ),
    "VerifierTimeoutError": FailureClassification(
        category=FailureCategory.PENDING_REVIEW,
        reason="VGB verifier timed out",
        is_substitutable=False,
        evidence={"type": "verifier_timeout"},
        phase="scoring",
    ),
}
