import pytest

from swfactory.factory_efficiency import factory_efficiency


@pytest.fixture
def records() -> list[dict[str, object]]:
    return [
        {"merged": True, "inference_spend": 12.0, "human_gate_minutes": 30, "human_code_edits": False},
        {"merged": True, "inference_spend": 8.0, "human_gate_minutes": 90, "human_code_edits": True},
        {"merged": False, "inference_spend": 99.0, "human_gate_minutes": 99, "human_code_edits": False},
    ]


def test_factory_efficiency_aggregates_merged_records(records: list[dict[str, object]]) -> None:
    result = factory_efficiency(records)

    assert result == {
        "merged_count": 2,
        "inference_spend_total": 20.0,
        "human_gate_minutes_total": 120.0,
        "cost_per_merged_pr": 10.0,
        "shipped_per_dollar_and_human_hour": 0.05,
        "percent_shipped_without_human_code_edits": 50.0,
    }


def test_factory_efficiency_fails_closed_for_zero_denominators() -> None:
    result = factory_efficiency([{"merged": False}, {"merged": True}])

    assert result["merged_count"] == 1
    assert result["cost_per_merged_pr"] == 0.0
    assert result["shipped_per_dollar_and_human_hour"] is None
    assert result["percent_shipped_without_human_code_edits"] == 100.0


def test_factory_efficiency_uses_none_when_nothing_merged() -> None:
    result = factory_efficiency([{"merged": False, "inference_spend": 4}])

    assert result["merged_count"] == 0
    assert result["cost_per_merged_pr"] is None
    assert result["shipped_per_dollar_and_human_hour"] is None
    assert result["percent_shipped_without_human_code_edits"] is None


def test_nonfinite_and_malformed_values_contribute_no_value() -> None:
    result = factory_efficiency(
        [
            {"merged": True, "inference_spend": float("nan"), "human_gate_minutes": float("inf")},
            {"merged": True, "inference_spend": -5, "human_gate_minutes": "x"},
        ]
    )
    assert result["inference_spend_total"] == 0.0
    assert result["human_gate_minutes_total"] == 0.0
    assert result["cost_per_merged_pr"] == 0.0


def test_string_false_is_not_a_merge_and_malformed_edits_fail_closed() -> None:
    result = factory_efficiency(
        [
            {"merged": "false", "inference_spend": 10, "human_gate_minutes": 60},
            {"merged": 1, "inference_spend": 10, "human_gate_minutes": 60},
            {"merged": True, "inference_spend": 10, "human_gate_minutes": 60, "human_code_edits": "false"},
            {"merged": True, "inference_spend": 10, "human_gate_minutes": 60, "human_code_edits": False},
        ]
    )
    assert result["merged_count"] == 2
    assert result["percent_shipped_without_human_code_edits"] == 50.0


def test_ratios_stay_within_bounds_over_random_records() -> None:
    import random

    rng = random.Random(20261212)
    values = [True, False, None, "false", 1, 0, float("nan"), -3, 7.5]
    for _ in range(200):
        records = [
            {
                "merged": rng.choice(values),
                "inference_spend": rng.choice(values),
                "human_gate_minutes": rng.choice(values),
                "human_code_edits": rng.choice(values),
            }
            for _ in range(rng.randint(0, 12))
        ]
        result = factory_efficiency(records)
        assert 0 <= result["merged_count"] <= len(records)
        percent = result["percent_shipped_without_human_code_edits"]
        assert percent is None or 0.0 <= percent <= 100.0
