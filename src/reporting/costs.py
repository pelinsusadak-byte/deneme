"""Cost breakdown calculations for schedules."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional

from scheduling.engine import Assignment


@dataclass
class CostBreakdown:
    worker_id: str
    regular_hours: float
    overtime_hours: float
    regular_cost: float
    overtime_cost: float
    extra_cost: float
    overflow_cost: float

    @property
    def total_cost(self) -> float:
        return self.regular_cost + self.overtime_cost + self.extra_cost + self.overflow_cost


@dataclass
class CostConfig:
    hourly_rates: Dict[str, float]
    overtime_threshold: float = 8.0
    overtime_multiplier: float = 1.5
    extra_cost_per_unassigned_hour: float = 0.0
    overflow_penalty_per_event: float = 0.0


def compute_costs(
    assignments: Iterable[Assignment],
    ramp_overflow_events: Optional[int] = 0,
    *,
    config: CostConfig,
    unassigned_hours: float = 0.0,
) -> List[CostBreakdown]:
    """Compute cost breakdowns per worker.

    Args:
        assignments: List of scheduled assignments.
        ramp_overflow_events: Count of ramp overflow occurrences.
        config: Rate configuration and penalties.
        unassigned_hours: Hours of work not scheduled (penalized via extra costs).
    """

    hours_by_worker: Dict[str, float] = {}
    for assignment in assignments:
        hours_by_worker[assignment.worker_id] = hours_by_worker.get(assignment.worker_id, 0.0) + assignment.hours

    breakdowns: List[CostBreakdown] = []
    overflow_cost_total = (ramp_overflow_events or 0) * config.overflow_penalty_per_event

    for worker_id, hours in hours_by_worker.items():
        regular_hours = min(hours, config.overtime_threshold)
        overtime_hours = max(0.0, hours - config.overtime_threshold)
        rate = config.hourly_rates.get(worker_id, 0.0)
        regular_cost = regular_hours * rate
        overtime_cost = overtime_hours * rate * config.overtime_multiplier
        breakdowns.append(
            CostBreakdown(
                worker_id=worker_id,
                regular_hours=regular_hours,
                overtime_hours=overtime_hours,
                regular_cost=regular_cost,
                overtime_cost=overtime_cost,
                extra_cost=0.0,
                overflow_cost=0.0,
            )
        )

    if unassigned_hours:
        # spread extra cost proportionally across existing workers for reporting clarity
        per_worker_penalty = (
            unassigned_hours * config.extra_cost_per_unassigned_hour / max(len(breakdowns), 1)
        )
        for breakdown in breakdowns:
            breakdown.extra_cost += per_worker_penalty

    if overflow_cost_total:
        per_worker_overflow = overflow_cost_total / max(len(breakdowns), 1)
        for breakdown in breakdowns:
            breakdown.overflow_cost += per_worker_overflow

    return breakdowns


__all__ = ["CostBreakdown", "CostConfig", "compute_costs"]
