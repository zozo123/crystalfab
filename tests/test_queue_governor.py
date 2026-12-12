from swfactory.queue_governor import Proposal, QueueGovernor


def test_window_capacity_and_machine_reasons() -> None:
    governor = QueueGovernor(max_admissions=1, window_seconds=60, aging_interval=10)
    first = Proposal("first", priority=10, enqueued_at=0)
    governor, decision = governor.decide(first, (first,), now=1)
    assert decision.admitted is True
    assert decision.reason == "admitted"

    second = Proposal("second", priority=0, enqueued_at=2)
    _, deferred = governor.decide(second, (second,), now=2)
    assert deferred.admitted is False
    assert deferred.reason == "window_full"


def test_priority_and_aging_eventually_select_low_priority() -> None:
    governor = QueueGovernor(max_admissions=2, window_seconds=100, aging_interval=10)
    old_low = Proposal("old-low", priority=20, enqueued_at=0)
    early_high = Proposal("early-high", priority=5, enqueued_at=0)
    new_high = Proposal("new-high", priority=5, enqueued_at=390)

    _, early = governor.decide(old_low, (old_low, early_high), now=100)
    assert early.reason == "outranked"

    governor, late = governor.decide(old_low, (old_low, new_high), now=400)
    assert late.admitted is True
    assert late.reason == "admitted"


def test_new_window_resets_capacity() -> None:
    governor = QueueGovernor(max_admissions=1, window_seconds=60, aging_interval=10)
    first = Proposal("first", priority=0, enqueued_at=0)
    governor, _ = governor.decide(first, (first,), now=0)
    second = Proposal("second", priority=0, enqueued_at=60)
    governor, decision = governor.decide(second, (second,), now=60)
    assert decision.admitted is True
    assert governor.window_start == 60


def test_requery_already_admitted_and_spoofed_pending_rejected() -> None:
    import pytest

    governor = QueueGovernor(max_admissions=5, window_seconds=60, aging_interval=10)
    proposal = Proposal("a", priority=0, enqueued_at=0)
    governor, first = governor.decide(proposal, (proposal,), now=1)
    _, again = governor.decide(proposal, (proposal,), now=2)
    assert first.reason == "admitted"
    assert again.admitted and again.reason == "already_admitted"
    spoofed = Proposal("a", priority=-100, enqueued_at=0)
    with pytest.raises(ValueError):
        QueueGovernor(max_admissions=1, window_seconds=60, aging_interval=10).decide(proposal, (spoofed,), now=0)


def test_nonfinite_and_bool_inputs_are_refused() -> None:
    import math

    import pytest

    for kwargs in (
        dict(max_admissions=True, window_seconds=60, aging_interval=10),
        dict(max_admissions=1, window_seconds=math.nan, aging_interval=10),
        dict(max_admissions=1, window_seconds=60, aging_interval=math.inf),
        dict(max_admissions=1, window_seconds=60, aging_interval=10, window_start=math.nan),
    ):
        with pytest.raises(ValueError):
            QueueGovernor(**kwargs)
    with pytest.raises(ValueError):
        Proposal("x", priority=True, enqueued_at=0)
    with pytest.raises(ValueError):
        Proposal("x", priority=0, enqueued_at=math.nan)
    governor = QueueGovernor(max_admissions=1, window_seconds=60, aging_interval=10)
    proposal = Proposal("x", priority=0, enqueued_at=0)
    with pytest.raises(ValueError):
        governor.decide(proposal, (proposal,), now=math.inf)


def test_admission_invariants_hold_over_random_sequences() -> None:
    # Invariants: admissions per window never exceed the cap, re-querying an
    # admitted proposal never double-counts, window_start never moves back.
    import random

    rng = random.Random(20261212)
    for _ in range(200):
        cap = rng.randint(1, 4)
        governor = QueueGovernor(max_admissions=cap, window_seconds=60, aging_interval=10)
        proposals = tuple(
            Proposal(f"p{i}", priority=rng.randint(0, 20), enqueued_at=rng.uniform(0, 30)) for i in range(8)
        )
        last_window = governor.window_start
        for step in range(40):
            now = 30 + step * rng.uniform(0, 20)
            proposal = rng.choice(proposals)
            if now < proposal.enqueued_at:
                continue
            governor, decision = governor.decide(proposal, proposals, now=now)
            assert decision.admitted_in_window <= cap
            assert len(governor.admitted) == len(set(governor.admitted))
            assert governor.window_start >= last_window
            last_window = governor.window_start
