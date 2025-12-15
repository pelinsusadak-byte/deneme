"""Job tracking utilities for schedules."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional

from .engine import Assignment, Job, ScheduleResult


@dataclass
class JobStatus:
    job_id: str
    planned_hours: float
    scheduled_hours: float
    status: str
    assigned_shift: Optional[str]
    assigned_worker: Optional[str]


def summarize_jobs(jobs: Iterable[Job], schedule: ScheduleResult) -> List[JobStatus]:
    """Compile completion status for each job.

    A job is considered **complete** when its scheduled hours match the required
    duration. Jobs with partial or zero hours are marked as **pending**.
    """

    assignments_by_job: Dict[str, List[Assignment]] = schedule.assignments_by_job()
    statuses: List[JobStatus] = []

    for job in jobs:
        job_assignments = assignments_by_job.get(job.job_id, [])
        scheduled_hours = sum(a.hours for a in job_assignments)
        status = "complete" if scheduled_hours >= job.duration_hours else "pending"
        assigned_shift = job_assignments[0].shift_id if job_assignments else None
        assigned_worker = job_assignments[0].worker_id if job_assignments else None
        statuses.append(
            JobStatus(
                job_id=job.job_id,
                planned_hours=job.duration_hours,
                scheduled_hours=scheduled_hours,
                status=status,
                assigned_shift=assigned_shift,
                assigned_worker=assigned_worker,
            )
        )

    for unassigned in schedule.unassigned_jobs:
        if any(status.job_id == unassigned.job_id for status in statuses):
            continue
        statuses.append(
            JobStatus(
                job_id=unassigned.job_id,
                planned_hours=unassigned.duration_hours,
                scheduled_hours=0.0,
                status="pending",
                assigned_shift=None,
                assigned_worker=None,
            )
        )

    return statuses


__all__ = ["JobStatus", "summarize_jobs"]
