"""Export utilities for schedules and reports."""
from __future__ import annotations

from pathlib import Path
from typing import Iterable

import pandas as pd

from scheduling.engine import Assignment
from scheduling.jobs import JobStatus
from scheduling.ramps import RampUsage
from reporting.costs import CostBreakdown


def assignments_to_dataframe(assignments: Iterable[Assignment]) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "job_id": a.job_id,
                "worker_id": a.worker_id,
                "shift_id": a.shift_id,
                "hours": a.hours,
                "ramp_id": a.ramp_id,
            }
            for a in assignments
        ]
    )


def job_status_to_dataframe(statuses: Iterable[JobStatus]) -> pd.DataFrame:
    return pd.DataFrame([status.__dict__ for status in statuses])


def ramp_usage_to_dataframe(usages: Iterable[RampUsage]) -> pd.DataFrame:
    return pd.DataFrame([usage.__dict__ for usage in usages])


def cost_breakdown_to_dataframe(breakdowns: Iterable[CostBreakdown]) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                **{
                    "worker_id": b.worker_id,
                    "regular_hours": b.regular_hours,
                    "overtime_hours": b.overtime_hours,
                    "regular_cost": b.regular_cost,
                    "overtime_cost": b.overtime_cost,
                    "extra_cost": b.extra_cost,
                    "overflow_cost": b.overflow_cost,
                },
                "total_cost": b.total_cost,
            }
            for b in breakdowns
        ]
    )


def export_to_excel(
    *,
    assignments,
    job_status,
    ramp_usage,
    cost_breakdown,
    output_path: str | Path,
) -> Path:
    """Export key tables to a single Excel workbook."""

    output_path = Path(output_path)
    with pd.ExcelWriter(output_path) as writer:
        assignments_to_dataframe(assignments).to_excel(writer, sheet_name="assignments", index=False)
        job_status_to_dataframe(job_status).to_excel(writer, sheet_name="jobs", index=False)
        ramp_usage_to_dataframe(ramp_usage).to_excel(writer, sheet_name="ramps", index=False)
        cost_breakdown_to_dataframe(cost_breakdown).to_excel(writer, sheet_name="costs", index=False)

    return output_path


__all__ = [
    "assignments_to_dataframe",
    "job_status_to_dataframe",
    "ramp_usage_to_dataframe",
    "cost_breakdown_to_dataframe",
    "export_to_excel",
]
