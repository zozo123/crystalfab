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
