"""Evaluation Framework

Confidence scoring, accuracy metrics, and needs_stc thresholding
for AI diagnosis results.

Evaluation dimensions:
1. Confidence — how confident the AI is in its diagnosis
2. Accuracy — how close the AI answer is to ground truth (post-hoc)
3. STC trigger — when to suggest technician (needs_stc)
4. Quality gates — minimum thresholds for auto-approval

Usage:
    from src.services.evaluation import evaluate_diagnosis, ConfidenceLevel

    result = evaluate_diagnosis(causes, confidence)
    if result.needs_stc:
        show_technician_warning()
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from enum import Enum
from typing import Optional

logger = logging.getLogger(__name__)


# ─── Confidence Level ENUM ────────────────────────────────────────

class ConfidenceLevel(str, Enum):
    """Diagnosis confidence levels per Evaluation Framework."""
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


# ─── Evaluation Thresholds ────────────────────────────────────────

@dataclass
class EvaluationThresholds:
    """Thresholds for confidence-based decisions."""
    # Confidence scores
    HIGH_THRESHOLD: float = 0.80      # ≥ 0.80 → HIGH
    MEDIUM_THRESHOLD: float = 0.60    # ≥ 0.60 → MEDIUM
    LOW_THRESHOLD: float = 0.00       # < 0.60 → LOW

    # STC (Service Technician Call) threshold
    STC_THRESHOLD: float = 0.70       # < 0.70 → needs_stc = True

    # Minimum acceptable confidence
    MIN_ACCEPTABLE: float = 0.40      # < 0.40 → flag for review

    # Accuracy targets (for post-hoc evaluation)
    TARGET_ACCURACY: float = 0.75     # 75% of diagnoses should be correct


# ─── Evaluation Result ────────────────────────────────────────────

@dataclass
class EvaluationResult:
    """Result of evaluating a diagnosis."""
    confidence: float
    confidence_level: ConfidenceLevel
    needs_stc: bool
    stc_warning: Optional[str]
    quality_flag: str  # "approved", "warning", "needs_review"
    review_reason: Optional[str] = None

    @property
    def is_approved(self) -> bool:
        return self.quality_flag == "approved"

    @property
    def is_warning(self) -> bool:
        return self.quality_flag == "warning"


# ─── Evaluation Logic ─────────────────────────────────────────────

def evaluate_diagnosis(
    causes: list,
    confidence: float,
    thresholds: Optional[EvaluationThresholds] = None,
) -> EvaluationResult:
    """
    Evaluate a diagnosis result based on confidence and causes.

    Args:
        causes: List of DiagnosisCause objects (or dicts)
        confidence: Float 0-1 overall confidence
        thresholds: Custom thresholds (uses defaults if None)

    Returns:
        EvaluationResult with confidence level, STC flag, quality flag
    """
    if thresholds is None:
        thresholds = EvaluationThresholds()

    # 1. Determine confidence level
    if confidence >= thresholds.HIGH_THRESHOLD:
        level = ConfidenceLevel.HIGH
    elif confidence >= thresholds.MEDIUM_THRESHOLD:
        level = ConfidenceLevel.MEDIUM
    else:
        level = ConfidenceLevel.LOW

    # 2. STC trigger — suggest technician if confidence < threshold
    needs_stc = confidence < thresholds.STC_THRESHOLD
    stc_warning = None
    if needs_stc:
        stc_warning = (
            f"Низкая уверенность диагностики ({confidence:.0%}). "
            "Рекомендуем обратиться к сертифицированному специалисту."
        )

    # 3. Quality gate — is this result acceptable?
    quality_flag = "approved"
    review_reason = None

    if confidence < thresholds.MIN_ACCEPTABLE:
        quality_flag = "needs_review"
        review_reason = f"Confidence {confidence:.0%} below minimum {thresholds.MIN_ACCEPTABLE:.0%}"
    elif needs_stc:
        quality_flag = "warning"
        review_reason = f"Confidence {confidence:.0%} below STC threshold {thresholds.STC_THRESHOLD:.0%}"

    return EvaluationResult(
        confidence=confidence,
        confidence_level=level,
        needs_stc=needs_stc,
        stc_warning=stc_warning,
        quality_flag=quality_flag,
        review_reason=review_reason,
    )


# ─── Post-Hoc Accuracy Tracking ───────────────────────────────────

@dataclass
class AccuracyRecord:
    """Record of a diagnosis + user feedback for accuracy tracking."""
    diagnosis_id: str
    predicted_confidence: float
    user_feedback: Optional[str]  # "correct", "incorrect", "partial"
    technician_reported: bool  # True if user saw a technician who confirmed/denied
    accuracy_score: Optional[float]  # 0.0, 0.5, or 1.0

    @property
    def is_correct(self) -> bool:
        return self.accuracy_score == 1.0


class AccuracyTracker:
    """Track diagnosis accuracy for post-hoc evaluation."""

    def __init__(self):
        self._records: list[AccuracyRecord] = []

    def record(self, record: AccuracyRecord):
        """Record user feedback for a diagnosis."""
        self._records.append(record)
        logger.info("Accuracy record: diagnosis=%s, feedback=%s, score=%s",
                     record.diagnosis_id, record.user_feedback, record.accuracy_score)

    @property
    def total_records(self) -> int:
        return len(self._records)

    @property
    def scored_records(self) -> int:
        return sum(1 for r in self._records if r.accuracy_score is not None)

    @property
    def accuracy_rate(self) -> Optional[float]:
        """Overall accuracy rate (correct / scored)."""
        scored = [r for r in self._records if r.accuracy_score is not None]
        if not scored:
            return None
        return sum(r.accuracy_score for r in scored) / len(scored)

    @property
    def high_confidence_accuracy(self) -> Optional[float]:
        """Accuracy for high-confidence predictions (≥ 0.8)."""
        high = [r for r in self._records
                if r.predicted_confidence >= EvaluationThresholds().HIGH_THRESHOLD
                and r.accuracy_score is not None]
        if not high:
            return None
        return sum(r.accuracy_score for r in high) / len(high)

    @property
    def low_confidence_accuracy(self) -> Optional[float]:
        """Accuracy for low-confidence predictions (< 0.6)."""
        low = [r for r in self._records
               if r.predicted_confidence < EvaluationThresholds().MEDIUM_THRESHOLD
               and r.accuracy_score is not None]
        if not low:
            return None
        return sum(r.accuracy_score for r in low)


# ─── Singleton tracker ────────────────────────────────────────────

_tracker: Optional[AccuracyTracker] = None


def get_accuracy_tracker() -> AccuracyTracker:
    """Get the global accuracy tracker."""
    global _tracker
    if _tracker is None:
        _tracker = AccuracyTracker()
    return _tracker
