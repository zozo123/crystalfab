"""Deterministic, windowed admission decisions for human review gates.

The governor is deliberately pure: callers retain the returned state and pass an
explicit timestamp, making decisions reproducible in tests and durable stores.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Literal

Reason = Literal["admitted", "already_admitted", "window_full", "outranked"]


@dataclass(frozen=True)
class Proposal:
    """A proposal waiting to enter a human gate."""

    proposal_id: str
    priority: int
    enqueued_at: float

    def __post_init__(self) -> None:
        if not isinstance(self.proposal_id, str) or not self.proposal_id:
            raise ValueError("proposal_id must be nonempty")
        if isinstance(self.priority, bool) or not isinstance(self.priority, int):
            raise ValueError("priority must be an integer")
        if not _finite_number(self.enqueued_at):
            raise ValueError("enqueued_at must be a finite number")


@dataclass(frozen=True)
class AdmissionDecision:
    """Machine-readable result of one admission attempt."""

    admitted: bool
    reason: Reason
    window_start: float
    admitted_in_window: int


@dataclass(frozen=True)
class QueueGovernor:
    """Bound admissions per fixed window, selecting by aged priority.

    Lower numeric priorities are more urgent.  Every ``aging_interval`` seconds
    of wait improves a proposal by one priority point, so a lower-priority
    proposal eventually outranks newer urgent work. Ties are settled by enqueue
    time and then proposal id.
    """

    max_admissions: int
    window_seconds: float
    aging_interval: float
    window_start: float = 0.0
    admitted: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        # bool is an int subclass and NaN compares false against every bound:
        # QueueGovernor(True, nan, nan) would otherwise admit without a window.
        if isinstance(self.max_admissions, bool) or not isinstance(self.max_admissions, int) or self.max_admissions < 1:
            raise ValueError("max_admissions must be at least one")
        if not _finite_number(self.window_seconds) or self.window_seconds <= 0:
            raise ValueError("window_seconds must be positive")
        if not _finite_number(self.aging_interval) or self.aging_interval <= 0:
            raise ValueError("aging_interval must be positive")
        if not _finite_number(self.window_start):
            raise ValueError("window_start must be a finite number")

    def decide(
        self, proposal: Proposal, pending: tuple[Proposal, ...], *, now: float
    ) -> tuple[QueueGovernor, AdmissionDecision]:
        """Return updated governor state and the deterministic decision.

        ``pending`` must contain every currently waiting proposal, including
        ``proposal``. The governor itself does not mutate queues or clocks.
        """
        if not _finite_number(now):
            raise ValueError("now must be a finite number")
        if now < proposal.enqueued_at:
            raise ValueError("now cannot precede proposal enqueue time")
        if proposal not in pending:
            raise ValueError("pending must include proposal")
        if len({item.proposal_id for item in pending}) != len(pending):
            raise ValueError("pending proposal ids must be unique")

        state = self._for_now(now)
        if proposal.proposal_id in state.admitted:
            return state, AdmissionDecision(True, "already_admitted", state.window_start, len(state.admitted))
        if len(state.admitted) >= state.max_admissions:
            return state, AdmissionDecision(False, "window_full", state.window_start, len(state.admitted))

        winner = min(pending, key=lambda item: state._rank(item, now))
        if winner.proposal_id != proposal.proposal_id:
            return state, AdmissionDecision(False, "outranked", state.window_start, len(state.admitted))

        updated = QueueGovernor(
            max_admissions=state.max_admissions,
            window_seconds=state.window_seconds,
            aging_interval=state.aging_interval,
            window_start=state.window_start,
            admitted=(*state.admitted, proposal.proposal_id),
        )
        return updated, AdmissionDecision(True, "admitted", updated.window_start, len(updated.admitted))

    def _for_now(self, now: float) -> QueueGovernor:
        if now < self.window_start + self.window_seconds:
            return self
        windows = int((now - self.window_start) // self.window_seconds)
        return QueueGovernor(
            max_admissions=self.max_admissions,
            window_seconds=self.window_seconds,
            aging_interval=self.aging_interval,
            window_start=self.window_start + windows * self.window_seconds,
        )

    def _rank(self, proposal: Proposal, now: float) -> tuple[int, float, str]:
        age_steps = int((now - proposal.enqueued_at) // self.aging_interval)
        return (proposal.priority - age_steps, proposal.enqueued_at, proposal.proposal_id)


def _finite_number(value: object) -> bool:
    return not isinstance(value, bool) and isinstance(value, (int, float)) and math.isfinite(value)
