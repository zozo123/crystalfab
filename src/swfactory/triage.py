"""Pure, deterministic issue triage; it observes intake data and changes no authority."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Literal


class Outcome(StrEnum):
    READY_TO_IMPLEMENT = "ready-to-implement"
    READY_TO_SPEC = "ready-to-spec"
    NEEDS_INFO = "needs-info"
    WAIT_TO_IMPLEMENT = "wait-to-implement"


@dataclass(frozen=True)
class Triage:
    outcome: Outcome
    reasons: tuple[str, ...]


_WAIT_LABELS = frozenset({"blocked", "on hold", "wait", "waiting", "needs-dependency"})
_SPEC_LABELS = frozenset({"needs-spec", "discovery", "product", "design"})
_MISSING_INTENT = "missing_intent"


def classify(
    *,
    title: str,
    body: str,
    labels: list[str] | tuple[str, ...],
    size: Literal["small", "medium", "large"] | None = None,
    ambiguity: Literal["low", "high", "unknown"] | None = None,
) -> Triage:
    """Classify one issue without scheduling, mutating labels, or consulting external state.

    Unknown or contradictory signals fail closed to ``needs-info``.  ``size`` is deliberately
    observational: a large issue still belongs at specification, rather than being dispatched.
    """
    # Malformed intake fails closed to needs-info; it must never crash the
    # classifier or be silently coerced into a dispatchable outcome.
    if not isinstance(title, str) or not isinstance(body, str) or not isinstance(labels, (list, tuple)):
        return Triage(Outcome.NEEDS_INFO, ("unrecognized_signal",))
    if any(not isinstance(label, str) for label in labels):
        return Triage(Outcome.NEEDS_INFO, ("unrecognized_signal",))
    normalized_labels = frozenset(label.strip().casefold() for label in labels if label.strip())
    reasons: list[str] = []
    if not title.strip() or not body.strip():
        reasons.append(_MISSING_INTENT)
    if ambiguity in {"unknown", "high"}:
        reasons.append(f"ambiguity_{ambiguity}")
    if size not in {"small", "medium", "large", None} or ambiguity not in {"low", "high", "unknown", None}:
        reasons.append("unrecognized_signal")
    if reasons:
        return Triage(Outcome.NEEDS_INFO, tuple(reasons))
    if normalized_labels & _WAIT_LABELS:
        return Triage(Outcome.WAIT_TO_IMPLEMENT, tuple(sorted(normalized_labels & _WAIT_LABELS)))
    if normalized_labels & _SPEC_LABELS or size == "large":
        return Triage(Outcome.READY_TO_SPEC, ("specification_required",))
    return Triage(Outcome.READY_TO_IMPLEMENT, ("implementation_ready",))
