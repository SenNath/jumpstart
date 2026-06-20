from __future__ import annotations

import os
import tempfile
from dataclasses import dataclass
from pathlib import Path

from .config import slugify
from .dashboard import regenerate_dashboard
from .roadmap import (
    RoadmapRow,
    active_phase,
    parse_roadmap,
    replace_task_row,
    task_spec_path,
)


@dataclass(frozen=True)
class DraftResult:
    active_phase: str | None
    drafted: tuple[str, ...]
    promoted: tuple[str, ...]


def load_deferred(path: Path) -> set[str]:
    if not path.exists():
        return set()
    return {
        line.strip()
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    }


def render_spec(row: RoadmapRow) -> str:
    branch = f"agent/{row.task_id}-{slugify(row.title, max_length=44)}"
    return f"""# {row.task_id}: {row.title}

- **Status:** Ready
- **Priority:** {row.priority}
- **Phase:** {row.phase_id}
- **Owner:** Builder
- **Branch:** `{branch}`
- **PR:** -
- **Depends on:** -

## Outcome

{row.title}

Refine this into an observable customer or operator behavior before editing
product code.

## Acceptance Criteria

- [ ] Observable behavior is implemented without hidden fallback
- [ ] Unit tests cover the public surface
- [ ] Integration test covers the ownership boundary when applicable
- [ ] Tier-0 scenario passes with deterministic fixtures
- [ ] Senior user-test registry entry is present

## Scope

### In

- Builder records exact files in the Plan before editing.

### Out

- Adjacent capabilities not required by the outcome.

## Human Gates

| Gate | Required? | Approval/evidence |
|---|---|---|
| Dependency | No | |
| Paid API/service | No | `API spend: none` |
| Schema/migration | No | |
| Deploy/IAM/secrets | No | |
| Production data | No | |

## Plan

## Scenario

- Add or name `docs/implementation/scenarios/SC-NNN-short-name.md`.

## Rollback

`git revert <sha>` unless the completed Plan identifies data or deployment work.

## Build Log

## Review Notes

### Spec Compliance

### Code Quality And Security

## Test Evidence

## Senior User Test Entry

Add `{row.task_id}` to `docs/implementation/user_test_registry.json`.

## Escalations

## Post-Mortem

### Factory feedback

- Substantive review corrections: none
- Off-ramp: none
- Contract refinement candidate: none
"""


def _write_text_atomic(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def draft_ready_queue(root: Path, *, target: int, dry_run: bool = False) -> DraftResult:
    roadmap_path = root / "docs/implementation/03_roadmap.md"
    tasks_dir = root / "docs/implementation/tasks"
    deferred = load_deferred(root / ".harness/deferred_tasks.txt")
    rows = parse_roadmap(roadmap_path)
    phase = active_phase(rows, deferred)
    if phase is None:
        return DraftResult(active_phase=None, drafted=(), promoted=())

    phase_rows = [row for row in rows if row.phase_id == phase]
    ready = [row for row in phase_rows if row.status_normalized == "ready"]
    backlog = [
        row
        for row in phase_rows
        if row.status_normalized == "backlog" and row.task_id not in deferred
    ]
    selected = list(ready)
    gap = max(0, target - len(ready))
    promoted_rows = backlog[:gap]
    selected.extend(promoted_rows)
    missing = [
        row for row in selected if task_spec_path(tasks_dir, row.task_id) is None
    ]

    if dry_run:
        return DraftResult(
            active_phase=phase,
            drafted=tuple(row.task_id for row in missing),
            promoted=tuple(row.task_id for row in promoted_rows),
        )

    roadmap_text = roadmap_path.read_text(encoding="utf-8")
    for row in promoted_rows:
        roadmap_text, found = replace_task_row(
            roadmap_text, row.task_id, status="Ready"
        )
        if not found:
            raise ValueError(f"roadmap row disappeared while promoting {row.task_id}")
    _write_text_atomic(roadmap_path, roadmap_text)
    for row in missing:
        filename = f"{row.task_id}-{slugify(row.title)}.md"
        _write_text_atomic(tasks_dir / filename, render_spec(row))
    regenerate_dashboard(root)
    return DraftResult(
        active_phase=phase,
        drafted=tuple(row.task_id for row in missing),
        promoted=tuple(row.task_id for row in promoted_rows),
    )
