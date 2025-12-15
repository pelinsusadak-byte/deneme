# Scheduling Toolkit

Lightweight utilities for building worker schedules, tracking jobs, computing
costs, and exporting results.

## Features
- Greedy scheduling engine that respects shift capacity and optional skill or ramp requirements.
- Job tracking that reports completion status and scheduled durations.
- Ramp usage calculation that highlights overflow conditions.
- Cost breakdowns with regular, overtime, extra, and overflow penalties.
- Export helpers for pandas DataFrames and Excel workbooks.

## Usage
Below is a minimal end-to-end example combining the core modules.

```python
from scheduling.engine import Job, Shift, SchedulingEngine
from scheduling.jobs import summarize_jobs
from scheduling.ramps import calculate_ramp_usage
from reporting.costs import CostConfig, compute_costs
from reporting.export import (
    assignments_to_dataframe,
    cost_breakdown_to_dataframe,
    export_to_excel,
    job_status_to_dataframe,
    ramp_usage_to_dataframe,
)

# Define shifts and jobs
shifts = [
    Shift(shift_id="A", worker_id="worker-1", capacity_hours=8, skills=["forklift"]),
    Shift(shift_id="B", worker_id="worker-2", capacity_hours=6),
]
jobs = [
    Job(job_id="job-1", duration_hours=4, ramp_id="north", required_skill="forklift"),
    Job(job_id="job-2", duration_hours=5, ramp_id="north"),
    Job(job_id="job-3", duration_hours=3, ramp_id="south"),
]

# Build schedule
engine = SchedulingEngine(shifts)
schedule = engine.build_schedule(jobs)

# Job tracking
job_status = summarize_jobs(jobs, schedule)

# Ramp usage and overflow detection (north ramp can handle 1 job per shift)
ramp_usage = calculate_ramp_usage(schedule.assignments, ramp_capacity={"north": 1, "south": 2})

# Costing
config = CostConfig(hourly_rates={"worker-1": 30, "worker-2": 25}, extra_cost_per_unassigned_hour=40)
costs = compute_costs(
    schedule.assignments,
    ramp_overflow_events=sum(1 for usage in ramp_usage if usage.overflow),
    config=config,
    unassigned_hours=sum(job.duration_hours for job in schedule.unassigned_jobs),
)

# Export helpers (pandas DataFrames)
assignments_df = assignments_to_dataframe(schedule.assignments)
jobs_df = job_status_to_dataframe(job_status)
ramps_df = ramp_usage_to_dataframe(ramp_usage)
costs_df = cost_breakdown_to_dataframe(costs)

# Optional: save to Excel
export_to_excel(
    assignments=schedule.assignments,
    job_status=job_status,
    ramp_usage=ramp_usage,
    cost_breakdown=costs,
    output_path="report.xlsx",
)
```

### Expected outputs
- **Schedule assignments**: rows containing `job_id`, `worker_id`, `shift_id`, `hours`, and `ramp_id`.
- **Job status table**: `job_id`, planned vs scheduled hours, status (`complete` or `pending`), and the assigned worker/shift.
- **Ramp usage table**: ramp utilization per shift including `assigned_jobs`, `capacity`, and an `overflow` flag.
- **Cost breakdown**: per-worker `regular_hours`, `overtime_hours`, individual cost columns, and a `total_cost` field.

All exports are pandas DataFrames and can be written to Excel using
`reporting.export.export_to_excel`.
