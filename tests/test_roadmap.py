from __future__ import annotations

import unittest
import tempfile
from pathlib import Path

from jumpstart.roadmap import active_phase, parse_roadmap_text, replace_task_row
from jumpstart.spec_author import draft_ready_queue


ROADMAP = """# Roadmap

## Phase 0 - Foundation

| ID | Task | Priority | Status | PR |
|---|---|---|---|---|
| T-001 | First | P0 | Shipped | https://github.com/acme/repo/pull/1 |
| T-001a | Deferred follow-up | P1 | Backlog | |

## Phase 1 - Product

| ID | Task | Priority | Status | PR |
|---|---|---|---|---|
| T-100 | Core | P0 | Ready | |
"""


class RoadmapTests(unittest.TestCase):
    def test_parser_preserves_suffix_and_deferred_phase_progression(self) -> None:
        rows = parse_roadmap_text(ROADMAP)
        self.assertEqual([row.task_id for row in rows], ["T-001", "T-001a", "T-100"])
        self.assertEqual(active_phase(rows, {"T-001a"}), "1")
        self.assertEqual(active_phase(rows, set()), "0")

    def test_replace_updates_only_exact_task(self) -> None:
        updated, changed = replace_task_row(
            ROADMAP,
            "T-001a",
            status="Ready",
            pr="https://github.com/acme/repo/pull/2",
        )
        self.assertTrue(changed)
        rows = parse_roadmap_text(updated)
        parent = next(row for row in rows if row.task_id == "T-001")
        child = next(row for row in rows if row.task_id == "T-001a")
        self.assertEqual(parent.status_normalized, "shipped")
        self.assertEqual(child.status_normalized, "ready")
        self.assertTrue(child.pr.endswith("/2"))

    def test_spec_author_never_promotes_deferred_backlog(self) -> None:
        source = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".harness").mkdir()
            (root / "docs/implementation/tasks").mkdir(parents=True)
            (root / ".harness/config.json").write_text(
                (source / ".harness/config.json").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            (root / ".harness/deferred_tasks.txt").write_text(
                "T-001a\n", encoding="utf-8"
            )
            (root / "docs/implementation/03_roadmap.md").write_text(
                ROADMAP, encoding="utf-8"
            )
            (root / "docs/implementation/user_test_registry.json").write_text(
                '{"tasks": {}}\n', encoding="utf-8"
            )
            result = draft_ready_queue(root, target=2)
            self.assertEqual(result.active_phase, "1")
            self.assertEqual(result.drafted, ("T-100",))
            self.assertEqual(result.promoted, ())
            deferred = next(
                row
                for row in parse_roadmap_text(
                    (root / "docs/implementation/03_roadmap.md").read_text(
                        encoding="utf-8"
                    )
                )
                if row.task_id == "T-001a"
            )
            self.assertEqual(deferred.status_normalized, "backlog")


if __name__ == "__main__":
    unittest.main()
