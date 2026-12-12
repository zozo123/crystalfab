"""Post-merge outcomes are injected observations, not GitHub calls."""

from __future__ import annotations

import pytest

from swfactory.metrics import OutcomeObservation, outcome_metrics, record_outcomes


def test_records_per_pr_outcomes_and_aggregates_them_as_evidence() -> None:
    observations = [
        OutcomeObservation(pr_number=11, merged=True, reverted=False, ci_after_merge="passed", human_follow_up="none"),
        OutcomeObservation(
            pr_number=12, merged=True, reverted=True, ci_after_merge="failed", human_follow_up="required"
        ),
        OutcomeObservation(
            pr_number=13, merged=False, reverted=False, ci_after_merge="unknown", human_follow_up="opened"
        ),
    ]

    records = record_outcomes(observations)

    assert [record["pr_number"] for record in records] == [11, 12, 13]
    assert outcome_metrics(records) == {
        "delivered_prs": 3,
        "merged_prs": 2,
        "reverted_prs": 1,
        "ci_after_merge": {"passed": 1, "failed": 1, "unknown": 1},
        "human_follow_up": {"none": 1, "required": 1, "opened": 1},
    }


def test_rejects_duplicate_prs_and_invalid_outcomes() -> None:
    with pytest.raises(ValueError, match="duplicate"):
        record_outcomes(
            [
                OutcomeObservation(
                    pr_number=1, merged=True, reverted=False, ci_after_merge="passed", human_follow_up="none"
                ),
                OutcomeObservation(
                    pr_number=1, merged=False, reverted=False, ci_after_merge="unknown", human_follow_up="none"
                ),
            ]
        )
    with pytest.raises(ValueError, match="reverted"):
        record_outcomes(
            [
                OutcomeObservation(
                    pr_number=1, merged=False, reverted=True, ci_after_merge="failed", human_follow_up="required"
                ),
            ]
        )


def test_outcome_metrics_rejects_string_booleans() -> None:
    import pytest

    with pytest.raises(ValueError):
        outcome_metrics(
            [
                {
                    "pr_number": 42,
                    "merged": "false",
                    "reverted": "false",
                    "ci_after_merge": "failed",
                    "human_follow_up": "required",
                }
            ]
        )
    with pytest.raises(ValueError):
        outcome_metrics(
            [
                {
                    "pr_number": 42.9,
                    "merged": True,
                    "reverted": False,
                    "ci_after_merge": "passed",
                    "human_follow_up": "none",
                }
            ]
        )
