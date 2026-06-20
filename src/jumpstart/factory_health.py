from __future__ import annotations

import json
from collections import Counter
from datetime import datetime
from pathlib import Path
from statistics import median
from typing import Any

from .ledger import verify_ledger


def _seconds_between(start: str, end: str) -> float:
    return max(
        0.0,
        (datetime.fromisoformat(end) - datetime.fromisoformat(start)).total_seconds(),
    )


def summarize_factory_records(records: list[dict[str, Any]]) -> dict[str, Any]:
    tasks: dict[str, dict[str, Any]] = {}
    review_feedback = 0
    off_ramp_reasons: Counter[str] = Counter()

    for record in records:
        event = record.get("event", {})
        if not isinstance(event, dict):
            continue
        task = event.get("task")
        status = event.get("status")
        recorded_at = record.get("recorded_at")
        if not isinstance(task, str) or not isinstance(status, str):
            continue
        state = tasks.setdefault(task, {"started_at": None, "shipped_at": None})
        if status in {"started", "task_started"} and isinstance(recorded_at, str):
            state["started_at"] = state["started_at"] or recorded_at
        elif status == "shipped" and isinstance(recorded_at, str):
            state["shipped_at"] = recorded_at
            state["shipped"] = True
        elif status == "review_feedback":
            review_feedback += 1
        elif status == "off_ramp":
            state["off_ramped"] = True
            reason = event.get("reason")
            off_ramp_reasons[
                reason.strip() if isinstance(reason, str) and reason.strip() else "unspecified"
            ] += 1

    cycle_seconds = [
        _seconds_between(state["started_at"], state["shipped_at"])
        for state in tasks.values()
        if state.get("started_at") and state.get("shipped_at")
    ]
    off_ramped_tasks = sum(bool(state.get("off_ramped")) for state in tasks.values())
    task_count = len(tasks)
    return {
        "schema_version": 1,
        "tasks_observed": task_count,
        "tasks_shipped": sum(bool(state.get("shipped")) for state in tasks.values()),
        "median_cycle_seconds": median(cycle_seconds) if cycle_seconds else None,
        "review_feedback_events": review_feedback,
        "off_ramped_tasks": off_ramped_tasks,
        "factory_applicability_pct": (
            round(100.0 * (task_count - off_ramped_tasks) / task_count, 2)
            if task_count
            else None
        ),
        "off_ramp_reasons": dict(sorted(off_ramp_reasons.items())),
    }


def factory_report(path: Path) -> dict[str, Any]:
    valid, reason = verify_ledger(path)
    if not valid:
        raise ValueError(f"refusing to report from invalid ledger: {reason}")
    if not path.exists():
        return summarize_factory_records([])
    records = [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    return summarize_factory_records(records)
