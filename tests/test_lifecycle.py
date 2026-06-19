from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from jumpstart.audit import audit_repository
from jumpstart.config import write_json_atomic
from jumpstart.dashboard import check_dashboard
from jumpstart.initializer import initialize
from jumpstart.ledger import append_record, verify_ledger
from jumpstart.roadmap import parse_roadmap
from jumpstart.scenarios import validate_scenarios
from jumpstart.spec_author import draft_ready_queue
from jumpstart.sync import ship_task


SOURCE_ROOT = Path(__file__).resolve().parents[1]


def copy_clean_source(destination: Path) -> None:
    shutil.copytree(
        SOURCE_ROOT,
        destination,
        dirs_exist_ok=True,
        ignore=shutil.ignore_patterns(
            ".git", ".venv", "__pycache__", "*.pyc", ".pytest_cache", "*.egg-info"
        ),
    )


class LifecycleTests(unittest.TestCase):
    def test_disposable_product_lifecycle(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "checkout"
            copy_clean_source(root)
            initialize(
                root,
                name="Disposable Product",
                idea="A temporary product used only to verify the harness lifecycle.",
                target_user="A test operator",
                success_flow="The operator completes one deterministic workflow.",
                deploy=False,
                deployment_provider="",
            )
            result = draft_ready_queue(root, target=3)
            self.assertEqual(result.active_phase, "0")
            self.assertEqual(result.drafted, ("T-001", "T-002", "T-003"))
            self.assertEqual(result.promoted, ("T-001", "T-002", "T-003"))

            registry_path = root / "docs/implementation/user_test_registry.json"
            registry = json.loads(registry_path.read_text(encoding="utf-8"))
            registry["tasks"]["T-001"] = {
                "title": "Verify architecture boundaries",
                "prerequisites": ["Clean checkout"],
                "steps": [
                    "Open the architecture output",
                    "Check the acceptance boundary",
                ],
                "expected_result": "The first product boundary is explicit and testable.",
            }
            write_json_atomic(registry_path, registry)
            append_record(
                root / ".harness/runs.jsonl",
                {
                    "task": "T-001",
                    "actor": "test",
                    "status": "verified",
                    "evidence": ["unit"],
                },
            )
            message = ship_task(
                root,
                task_id="T-001",
                pr_url="https://github.com/example/jumpstart-test/pull/1",
            )
            self.assertEqual(message, "shipped T-001")
            row = next(
                row
                for row in parse_roadmap(root / "docs/implementation/03_roadmap.md")
                if row.task_id == "T-001"
            )
            self.assertEqual(row.status_normalized, "shipped")
            self.assertTrue(
                (root / "docs/implementation/tasks/_shipped/T-001.md").exists()
            )
            self.assertEqual(check_dashboard(root)[0], True)
            self.assertEqual(validate_scenarios(root), [])
            self.assertEqual(
                verify_ledger(root / ".harness/runs.jsonl"), (True, "1 records")
            )
            self.assertEqual(audit_repository(root), [])


if __name__ == "__main__":
    unittest.main()
