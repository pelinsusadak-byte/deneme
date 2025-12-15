"""Ramp usage and overflow calculations."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional

from .engine import Assignment


@dataclass
class RampUsage:
    ramp_id: str
    shift_id: str
    assigned_jobs: int
    capacity: Optional[int]
    overflow: bool


def calculate_ramp_usage(
    assignments: Iterable[Assignment], ramp_capacity: Optional[Dict[str, int]] = None
) -> List[RampUsage]:
    """Calculate ramp usage per shift.

    ``ramp_capacity`` maps ramp identifiers to max concurrent jobs. Missing ramps
    are treated as unbounded.
    """

    ramp_capacity = ramp_capacity or {}
    usage_counter: Dict[str, Dict[str, int]] = defaultdict(lambda: defaultdict(int))

    for assignment in assignments:
        ramp_id = assignment.ramp_id or "unassigned"
        usage_counter[ramp_id][assignment.shift_id] += 1

    usages: List[RampUsage] = []
    for ramp_id, shift_counts in usage_counter.items():
        for shift_id, count in shift_counts.items():
            capacity = ramp_capacity.get(ramp_id)
            overflow = capacity is not None and count > capacity
            usages.append(
                RampUsage(
                    ramp_id=ramp_id,
                    shift_id=shift_id,
                    assigned_jobs=count,
                    capacity=capacity,
                    overflow=overflow,
                )
            )

    return usages


__all__ = ["RampUsage", "calculate_ramp_usage"]
