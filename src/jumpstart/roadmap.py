from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

TASK_ID_RE = re.compile(r"^T-\d{3,}[a-z]?$")
PARENT_TASK_ID_RE = re.compile(r"^T-\d{3,}$")
PHASE_RE = re.compile(r"^##\s+Phase\s+([0-9]+(?:\.[0-9]+)?)\s+[-\u2013\u2014]\s+(.+)$")
STATUSES = {
    "backlog",
    "ready",
    "in progress",
    "in review",
    "shipped",
    "blocked",
    "wont do",
}


@dataclass(frozen=True)
class RoadmapRow:
    task_id: str
    title: str
    priority: str
    status: str
    phase_id: str
    phase_title: str
    pr: str

    @property
    def status_normalized(self) -> str:
        return self.status.strip().strip("*").strip().lower()


def parse_roadmap_text(text: str) -> list[RoadmapRow]:
    rows: list[RoadmapRow] = []
    phase_id = ""
    phase_title = ""
    for line in text.splitlines():
        phase = PHASE_RE.match(line)
        if phase:
            phase_id, phase_title = phase.groups()
            continue
        if not phase_id or not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 5 or not TASK_ID_RE.fullmatch(cells[0]):
            continue
        status = cells[3].strip("* ").lower()
        if status not in STATUSES:
            continue
        rows.append(
            RoadmapRow(
                task_id=cells[0],
                title=cells[1],
                priority=cells[2],
                status=cells[3],
                phase_id=phase_id,
                phase_title=phase_title,
                pr=cells[4],
            )
        )
    return rows


def parse_roadmap(path: Path) -> list[RoadmapRow]:
    return parse_roadmap_text(path.read_text(encoding="utf-8"))


def phase_sort_key(phase_id: str) -> tuple[int, ...]:
    return tuple(int(part) for part in phase_id.split("."))


def active_phase(rows: list[RoadmapRow], deferred: set[str]) -> str | None:
    for phase in sorted({row.phase_id for row in rows}, key=phase_sort_key):
        actionable = [
            row
            for row in rows
            if row.phase_id == phase
            and (
                row.status_normalized == "ready"
                or (row.status_normalized == "backlog" and row.task_id not in deferred)
            )
        ]
        if actionable:
            return phase
    return None


def replace_task_row(
    text: str,
    task_id: str,
    *,
    status: str | None = None,
    pr: str | None = None,
) -> tuple[str, bool]:
    if not TASK_ID_RE.fullmatch(task_id):
        raise ValueError(f"invalid task ID: {task_id}")
    changed = False
    output: list[str] = []
    for line in text.splitlines(keepends=True):
        if not line.startswith("|"):
            output.append(line)
            continue
        ending = "\n" if line.endswith("\n") else ""
        cells = [
            cell.strip() for cell in line.rstrip("\n").strip().strip("|").split("|")
        ]
        if len(cells) < 5 or cells[0] != task_id:
            output.append(line)
            continue
        if status is not None:
            cells[3] = status
        if pr is not None:
            cells[4] = pr
        output.append("| " + " | ".join(cells) + " |" + ending)
        changed = True
    return "".join(output), changed


def task_spec_path(tasks_dir: Path, task_id: str) -> Path | None:
    matches = sorted(tasks_dir.glob(f"{task_id}-*.md"))
    return matches[0] if matches else None
