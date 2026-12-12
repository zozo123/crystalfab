"""Pure aggregate efficiency metrics for software-factory record dictionaries."""

from __future__ import annotations

import math
from collections.abc import Iterable, Mapping
from typing import Any


def factory_efficiency(records: Iterable[Mapping[str, Any]]) -> dict[str, float | int | None]:
    """Aggregate merge, cost, human-time, and autonomous-shipping metrics.

    A record counts as merged only when its ``merged`` value is exactly ``True``:
    truthiness would count the string ``"false"`` as a merge and fabricate the
    denominator every ratio here divides by.  Spend and gate minutes are summed
    from ``inference_spend`` and ``human_gate_minutes``; malformed or negative
    values fail closed by contributing no value.  A merged record counts as
    shipped without human edits only when ``human_code_edits`` is ``False`` or
    absent; any other value, malformed included, fails closed against inflating
    the autonomy percentage.
    """
    merged = 0
    spend = 0.0
    gate_minutes = 0.0
    shipped_without_human_edits = 0

    for record in records:
        if record.get("merged") is not True:
            continue
        merged += 1
        spend += _nonnegative_number(record.get("inference_spend"))
        gate_minutes += _nonnegative_number(record.get("human_gate_minutes"))
        if record.get("human_code_edits") in (False, None):
            shipped_without_human_edits += 1

    human_hours = gate_minutes / 60
    return {
        "merged_count": merged,
        "inference_spend_total": spend,
        "human_gate_minutes_total": gate_minutes,
        "cost_per_merged_pr": spend / merged if merged else None,
        "shipped_per_dollar_and_human_hour": merged / (spend * human_hours) if spend and human_hours else None,
        "percent_shipped_without_human_code_edits": (100 * shipped_without_human_edits / merged) if merged else None,
    }


def _nonnegative_number(value: object) -> float:
    """Return a safe numeric input or zero for invalid values."""
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
        return 0.0
    return float(value)
