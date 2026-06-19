from __future__ import annotations

import json
import base64
import hashlib
import re
from collections import defaultdict
from importlib.resources import files
from pathlib import Path
from typing import Any

from .config import load_config
from .roadmap import parse_roadmap, phase_sort_key

DASHBOARD_PATH = Path("docs/implementation/dashboard.html")


def _load_user_tests(root: Path) -> dict[str, Any]:
    path = root / "docs/implementation/user_test_registry.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    tasks = data.get("tasks", {}) if isinstance(data, dict) else {}
    if not isinstance(tasks, dict):
        raise ValueError("user_test_registry.json must contain an object named tasks")
    return tasks


def dashboard_data(root: Path) -> dict[str, Any]:
    config = load_config(root)
    rows = parse_roadmap(root / "docs/implementation/03_roadmap.md")
    user_tests = _load_user_tests(root)
    grouped: dict[str, list[Any]] = defaultdict(list)
    titles: dict[str, str] = {}
    for row in rows:
        grouped[row.phase_id].append(row)
        titles[row.phase_id] = row.phase_title
    phases = []
    for phase_id in sorted(grouped, key=phase_sort_key):
        tasks = [
            {
                "id": row.task_id,
                "title": row.title,
                "priority": row.priority,
                "status": row.status.strip("* ").title(),
                "pr": row.pr,
                "user_test": row.task_id in user_tests,
            }
            for row in grouped[phase_id]
        ]
        phases.append(
            {
                "id": phase_id,
                "title": titles[phase_id],
                "shipped": sum(task["status"].lower() == "shipped" for task in tasks),
                "tasks": tasks,
            }
        )
    statuses = [row.status_normalized for row in rows]
    return {
        "schema_version": 1,
        "project": config["project"],
        "summary": {
            "total_tasks": len(rows),
            "ready": statuses.count("ready"),
            "in_progress": statuses.count("in progress") + statuses.count("in review"),
            "shipped": statuses.count("shipped"),
            "user_tests": len(user_tests),
        },
        "phases": phases,
        "user_tests": user_tests,
    }


def render_dashboard(root: Path) -> str:
    template = (
        files("jumpstart")
        .joinpath("dashboard_template.html")
        .read_text(encoding="utf-8")
    )
    style = re.search(r"<style>(.*?)</style>", template, re.DOTALL)
    script = re.search(r"<script>(.*?)</script>\s*</body>", template, re.DOTALL)
    if style is None or script is None:
        raise ValueError(
            "dashboard template is missing its fixed style or script block"
        )

    def csp_hash(value: str) -> str:
        digest = hashlib.sha256(value.encode("utf-8")).digest()
        return "sha256-" + base64.b64encode(digest).decode("ascii")

    template = template.replace("__STYLE_HASH__", csp_hash(style.group(1)))
    template = template.replace("__SCRIPT_HASH__", csp_hash(script.group(1)))
    payload = json.dumps(dashboard_data(root), sort_keys=True, separators=(",", ":"))
    payload = (
        payload.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    )
    return template.replace("__JUMPSTART_DATA__", payload)


def regenerate_dashboard(root: Path) -> bool:
    path = root / DASHBOARD_PATH
    expected = render_dashboard(root)
    current = path.read_text(encoding="utf-8") if path.exists() else ""
    if current == expected:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(expected, encoding="utf-8")
    return True


def check_dashboard(root: Path) -> tuple[bool, str]:
    path = root / DASHBOARD_PATH
    if not path.exists():
        return False, f"missing {DASHBOARD_PATH}"
    if path.read_text(encoding="utf-8") != render_dashboard(root):
        return False, "dashboard drift detected; run make dashboard"
    return True, "dashboard matches roadmap and user-test registry"
