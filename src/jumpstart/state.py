from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from .roadmap import parse_roadmap, task_spec_path
from .spec_author import load_deferred
from .sync import validate_user_test_entry


def validate_state(root: Path) -> list[str]:
    problems: list[str] = []
    rows = parse_roadmap(root / "docs/implementation/03_roadmap.md")
    counts = Counter(row.task_id for row in rows)
    for task_id, count in counts.items():
        if count > 1:
            problems.append(f"{task_id}: duplicate roadmap row")

    deferred = load_deferred(root / ".harness/deferred_tasks.txt")
    row_by_id = {row.task_id: row for row in rows}
    tasks_dir = root / "docs/implementation/tasks"
    shipped_dir = tasks_dir / "_shipped"
    for task_id in deferred:
        row = row_by_id.get(task_id)
        if row is None:
            problems.append(f"{task_id}: deferred ID has no roadmap row")
        elif row.status_normalized != "backlog":
            problems.append(f"{task_id}: deferred task must remain Backlog")

    registry_data = json.loads(
        (root / "docs/implementation/user_test_registry.json").read_text(
            encoding="utf-8"
        )
    )
    registry = registry_data.get("tasks", {}) if isinstance(registry_data, dict) else {}
    if not isinstance(registry, dict):
        return ["user-test registry must contain an object named tasks"]
    for task_id, entry in registry.items():
        if task_id not in row_by_id:
            problems.append(f"{task_id}: user-test entry has no roadmap row")
            continue
        try:
            validate_user_test_entry(task_id, entry)
        except ValueError as exc:
            problems.append(str(exc))

    for row in rows:
        active = task_spec_path(tasks_dir, row.task_id)
        archive = shipped_dir / f"{row.task_id}.md"
        if (
            row.status_normalized in {"ready", "in progress", "in review", "blocked"}
            and active is None
        ):
            problems.append(
                f"{row.task_id}: {row.status_normalized} row has no active task spec"
            )
        if row.status_normalized == "shipped":
            if not archive.exists():
                problems.append(f"{row.task_id}: Shipped row has no generated archive")
            if row.task_id not in registry:
                problems.append(f"{row.task_id}: Shipped row has no user-test entry")
        if active is not None and archive.exists():
            problems.append(
                f"{row.task_id}: task exists in both active and shipped directories"
            )
    return problems
