from __future__ import annotations

import json
import re
from pathlib import Path
from urllib.parse import urlparse

from .dashboard import regenerate_dashboard
from .roadmap import TASK_ID_RE, parse_roadmap, replace_task_row, task_spec_path


def _validate_pr_url(value: str) -> str:
    if len(value) > 2048 or any(ord(character) < 32 for character in value):
        raise ValueError("PR URL contains invalid control characters or is too long")
    parsed = urlparse(value)
    if (
        parsed.scheme != "https"
        or not parsed.netloc
        or parsed.username
        or parsed.password
    ):
        raise ValueError("PR URL must be an HTTPS URL without embedded credentials")
    return value


def _user_tests(root: Path) -> dict[str, object]:
    data = json.loads(
        (root / "docs/implementation/user_test_registry.json").read_text(
            encoding="utf-8"
        )
    )
    tasks = data.get("tasks", {}) if isinstance(data, dict) else {}
    if not isinstance(tasks, dict):
        raise ValueError("user-test registry must contain an object named tasks")
    return tasks


def validate_user_test_entry(task_id: str, entry: object) -> None:
    if not isinstance(entry, dict):
        raise ValueError(f"{task_id}: user-test entry must be an object")
    for key in ("title", "steps", "expected_result"):
        if key not in entry or not entry[key]:
            raise ValueError(f"{task_id}: user-test entry missing {key}")
    if not isinstance(entry["steps"], list) or not all(
        isinstance(step, str) and step.strip() for step in entry["steps"]
    ):
        raise ValueError(f"{task_id}: user-test steps must be non-empty strings")


def ship_task(root: Path, *, task_id: str, pr_url: str, dry_run: bool = False) -> str:
    if not TASK_ID_RE.fullmatch(task_id):
        raise ValueError(f"invalid task ID: {task_id}")
    pr_url = _validate_pr_url(pr_url)
    roadmap_path = root / "docs/implementation/03_roadmap.md"
    rows = parse_roadmap(roadmap_path)
    row = next((item for item in rows if item.task_id == task_id), None)
    if row is None:
        raise ValueError(f"{task_id}: no roadmap row")
    tests = _user_tests(root)
    if task_id not in tests:
        raise ValueError(f"{task_id}: missing mandatory user-test registry entry")
    validate_user_test_entry(task_id, tests[task_id])
    active = task_spec_path(root / "docs/implementation/tasks", task_id)
    archive = root / "docs/implementation/tasks/_shipped" / f"{task_id}.md"
    if row.status_normalized == "shipped" and archive.exists():
        regenerate_dashboard(root)
        return "already shipped"
    if active is None:
        raise ValueError(f"{task_id}: active task spec not found")
    if dry_run:
        return f"would ship {task_id} from {active.name}"

    text = roadmap_path.read_text(encoding="utf-8")
    text, found = replace_task_row(text, task_id, status="Shipped", pr=pr_url)
    if not found:
        raise ValueError(f"{task_id}: roadmap update failed")
    roadmap_path.write_text(text, encoding="utf-8")
    body = active.read_text(encoding="utf-8")
    archive.parent.mkdir(parents=True, exist_ok=True)
    archive.write_text(
        f"# {task_id} - Shipped\n\n- **Source:** {pr_url}\n- **Final status:** Shipped\n\n---\n\n{body}",
        encoding="utf-8",
    )
    active.unlink()
    regenerate_dashboard(root)
    return f"shipped {task_id}"


def task_from_subject(subject: str) -> str | None:
    match = re.match(r"^(T-\d{3,}[a-z]?):", subject)
    return match.group(1) if match else None
