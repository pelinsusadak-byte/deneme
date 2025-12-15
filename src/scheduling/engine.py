"""
Scheduling engine for building shift-based worker schedules.

The engine uses a simple greedy algorithm to assign jobs to shifts based on
remaining capacity and optional skill requirements.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional


@dataclass
class Job:
    """Represents a unit of work.

    Attributes:
        job_id: Unique identifier for the job.
        duration_hours: Total effort required to complete the job.
        ramp_id: Optional ramp identifier if the job must use a particular ramp.
        required_skill: Optional skill required to perform the job.
        metadata: Arbitrary data that should travel with the job.
    """

    job_id: str
    duration_hours: float
    ramp_id: Optional[str] = None
    required_skill: Optional[str] = None
    metadata: Dict[str, object] = field(default_factory=dict)


@dataclass
class Shift:
    """Represents a worker shift and capacity."""

    shift_id: str
    worker_id: str
    capacity_hours: float
    skills: List[str] = field(default_factory=list)
    metadata: Dict[str, object] = field(default_factory=dict)


@dataclass
class Assignment:
    """Represents a scheduled job assignment."""

    job_id: str
    worker_id: str
    shift_id: str
    hours: float
    ramp_id: Optional[str] = None


@dataclass
class ScheduleResult:
    """Summary of scheduling results."""

    assignments: List[Assignment]
    unassigned_jobs: List[Job]
    remaining_capacity: Dict[str, float]

    def assignments_by_job(self) -> Dict[str, List[Assignment]]:
        grouped: Dict[str, List[Assignment]] = {}
        for assignment in self.assignments:
            grouped.setdefault(assignment.job_id, []).append(assignment)
        return grouped


class SchedulingEngine:
    """Greedy scheduling engine."""

    def __init__(self, shifts: Iterable[Shift]):
        self.shifts: Dict[str, Shift] = {shift.shift_id: shift for shift in shifts}
        self.remaining_capacity: Dict[str, float] = {
            shift.shift_id: shift.capacity_hours for shift in shifts
        }

    def _shift_can_run_job(self, shift: Shift, job: Job) -> bool:
        if job.required_skill and job.required_skill not in shift.skills:
            return False
        return self.remaining_capacity.get(shift.shift_id, 0) >= job.duration_hours

    def build_schedule(self, jobs: Iterable[Job]) -> ScheduleResult:
        assignments: List[Assignment] = []
        unassigned: List[Job] = []

        for job in jobs:
            candidate_shift = self._select_shift_for_job(job)
            if candidate_shift:
                assignments.append(
                    Assignment(
                        job_id=job.job_id,
                        worker_id=candidate_shift.worker_id,
                        shift_id=candidate_shift.shift_id,
                        hours=job.duration_hours,
                        ramp_id=job.ramp_id,
                    )
                )
                self.remaining_capacity[candidate_shift.shift_id] -= job.duration_hours
            else:
                unassigned.append(job)

        return ScheduleResult(
            assignments=assignments,
            unassigned_jobs=unassigned,
            remaining_capacity=dict(self.remaining_capacity),
        )

    def _select_shift_for_job(self, job: Job) -> Optional[Shift]:
        # prioritize shifts with sufficient capacity and matching skills
        eligible_shifts = [
            shift
            for shift in self.shifts.values()
            if self._shift_can_run_job(shift, job)
        ]
        if not eligible_shifts:
            return None
        # choose shift with maximum remaining capacity to reduce fragmentation
        eligible_shifts.sort(
            key=lambda s: self.remaining_capacity.get(s.shift_id, 0),
            reverse=True,
        )
        return eligible_shifts[0]


__all__ = [
    "Assignment",
    "Job",
    "ScheduleResult",
    "SchedulingEngine",
    "Shift",
]
