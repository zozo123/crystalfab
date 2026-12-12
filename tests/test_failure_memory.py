from __future__ import annotations

from swfactory.failure_memory import FailureMemory, FailureRecord, canonical_failure_signature


def test_record_and_recall_preserves_retained_prior_information(tmp_path) -> None:
    memory = FailureMemory(tmp_path / "failure-memory")
    record = memory.record(
        FailureRecord(
            failure={"command": "pytest", "error": "AssertionError", "path": "tests/test_x.py"},
            strategies_tried=("inspect-test", "repair-implementation"),
            evidence=("sha256:" + "a" * 64,),
            successful_repair_class="implementation-fix",
            cost=1.25,
            latency_seconds=42.0,
        )
    )

    recalled = memory.lookup({"path": "tests/test_x.py", "error": "AssertionError", "command": "pytest"})

    assert recalled == (record,)
    assert record.signature == canonical_failure_signature(record.failure)


def test_failure_signature_is_stable_for_equivalent_nested_data() -> None:
    left = {"error": "TypeError", "details": {"line": 7, "tags": ["a", "b"]}}
    right = {"details": {"tags": ["a", "b"], "line": 7}, "error": "TypeError"}

    assert canonical_failure_signature(left) == canonical_failure_signature(right)


def test_recall_contains_no_authority_fields(tmp_path) -> None:
    memory = FailureMemory(tmp_path / "failure-memory")
    memory.record(
        FailureRecord(
            failure={"error": "timeout"},
            strategies_tried=("increase-observability",),
            evidence=("sha256:" + "b" * 64,),
            successful_repair_class=None,
            cost=0.5,
            latency_seconds=10.0,
        )
    )

    document = memory.lookup({"error": "timeout"})[0].to_dict()
    forbidden = {"approved", "authority", "capability", "credential", "epoch", "merge", "promote", "publish"}
    assert not forbidden.intersection(document)


def test_malformed_numeric_and_sequence_fields_are_refused(tmp_path) -> None:
    import math

    import pytest

    from swfactory.failure_memory import FailureMemoryError

    memory = FailureMemory(tmp_path / "failure-memory")
    base = dict(
        failure={"error": "timeout"},
        strategies_tried=("retry",),
        evidence=(),
        successful_repair_class=None,
        cost=0.5,
        latency_seconds=1.0,
    )
    for override in (
        {"cost": math.nan},
        {"cost": math.inf},
        {"cost": True},
        {"latency_seconds": math.nan},
        {"latency_seconds": False},
        {"strategies_tried": "retry"},
        {"evidence": "sha256:" + "a" * 64},
    ):
        with pytest.raises(FailureMemoryError):
            memory.record(FailureRecord(**{**base, **override}))


def test_record_is_idempotent_under_replay(tmp_path) -> None:
    # Invariant: retaining the same observation twice is one record, so a
    # replayed stage cannot inflate the prior by repetition.
    memory = FailureMemory(tmp_path / "failure-memory")
    record = FailureRecord(
        failure={"error": "timeout"},
        strategies_tried=("retry",),
        evidence=(),
        successful_repair_class=None,
        cost=0.5,
        latency_seconds=1.0,
    )
    memory.record(record)
    memory.record(record)
    assert memory.lookup({"error": "timeout"}) == (record,)


def test_recall_all_validates_every_retained_record(tmp_path) -> None:
    import pytest

    from swfactory.failure_memory import FailureMemoryError

    memory = FailureMemory(tmp_path / "failure-memory")
    assert memory.recall_all() == ()
    record = FailureRecord(
        failure={"error": "timeout"},
        strategies_tried=("retry",),
        evidence=(),
        successful_repair_class="retry-with-backoff",
        cost=0.5,
        latency_seconds=1.0,
    )
    memory.record(record)
    assert memory.recall_all() == (record,)
    (tmp_path / "failure-memory" / ("0" * 64 + ".json")).write_text("{}")
    with pytest.raises(FailureMemoryError):
        memory.recall_all()
