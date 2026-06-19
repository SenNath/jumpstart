from __future__ import annotations

import re
from pathlib import Path

OWNER_RE = re.compile(r"^- \*\*Owner task:\*\* (T-\d{3,})$", re.MULTILINE)
TIER_RE = re.compile(r"^- \*\*Tier:\*\* ([012])$", re.MULTILINE)
REQUIRED_SECTIONS = ("## Given", "## When", "## Then", "## Automated Evidence")


def validate_scenarios(root: Path) -> list[str]:
    problems: list[str] = []
    directory = root / "docs/implementation/scenarios"
    files = sorted(
        path for path in directory.glob("SC-*.md") if path.name != "README.md"
    )
    if not files:
        return ["no scenario contracts found"]
    seen: set[str] = set()
    for path in files:
        match = re.match(r"^(SC-\d{3,})-", path.name)
        if not match:
            problems.append(f"{path}: filename must be SC-NNN-short-name.md")
            continue
        scenario_id = match.group(1)
        if scenario_id in seen:
            problems.append(f"{path}: duplicate scenario ID {scenario_id}")
        seen.add(scenario_id)
        text = path.read_text(encoding="utf-8")
        if not OWNER_RE.search(text):
            problems.append(f"{path}: missing digits-only Owner task metadata")
        if not TIER_RE.search(text):
            problems.append(f"{path}: missing Tier 0/1/2 metadata")
        for section in REQUIRED_SECTIONS:
            if section not in text:
                problems.append(f"{path}: missing {section}")
    return problems
