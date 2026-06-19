from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from jumpstart.dashboard import render_dashboard
from jumpstart.initializer import initialize
from jumpstart.sync import ship_task, task_from_subject


SOURCE_ROOT = Path(__file__).resolve().parents[1]


class SecurityBoundaryTests(unittest.TestCase):
    def test_dashboard_escapes_script_terminators_in_product_data(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".harness").mkdir(parents=True)
            (root / "docs/implementation").mkdir(parents=True)
            (root / ".harness/config.json").write_text(
                (SOURCE_ROOT / ".harness/config.json").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            (root / "docs/implementation/03_roadmap.md").write_text(
                (SOURCE_ROOT / "docs/implementation/03_roadmap.md").read_text(
                    encoding="utf-8"
                ),
                encoding="utf-8",
            )
            (root / "docs/implementation/user_test_registry.json").write_text(
                '{"tasks": {}}\n', encoding="utf-8"
            )
            initialize(
                root,
                name="</script><script>bad()</script>",
                idea="A safe rendering test.",
                target_user="A test operator",
                success_flow="Open the generated dashboard.",
                deploy=False,
                deployment_provider="",
            )
            html = render_dashboard(root)
            self.assertNotIn("</script><script>bad()", html)
            self.assertIn("\\u003c/script\\u003e", html)
            self.assertNotIn("unsafe-inline", html)

    def test_ship_requires_user_test_before_mutation(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "docs/implementation/tasks").mkdir(parents=True)
            (root / "docs/implementation/03_roadmap.md").write_text(
                "## Phase 0 - Test\n\n| ID | Task | Priority | Status | PR |\n"
                "|---|---|---|---|---|\n| T-001 | Test | P0 | Ready | |\n",
                encoding="utf-8",
            )
            (root / "docs/implementation/tasks/T-001-test.md").write_text(
                "# task\n", encoding="utf-8"
            )
            (root / "docs/implementation/user_test_registry.json").write_text(
                '{"tasks": {}}\n', encoding="utf-8"
            )
            with self.assertRaisesRegex(ValueError, "mandatory user-test"):
                ship_task(
                    root,
                    task_id="T-001",
                    pr_url="https://github.com/example/repo/pull/1",
                )
            self.assertIn(
                "| T-001 | Test | P0 | Ready | |",
                (root / "docs/implementation/03_roadmap.md").read_text(),
            )

    def test_task_subject_accepts_suffix_but_not_chore(self) -> None:
        self.assertEqual(task_from_subject("T-105a: guard deferred tasks"), "T-105a")
        self.assertIsNone(task_from_subject("chore(specs): refill"))


if __name__ == "__main__":
    unittest.main()
