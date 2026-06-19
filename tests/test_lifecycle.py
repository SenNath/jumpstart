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
                name="Signal Desk",
                idea="A local status board that helps an operator scan service health.",
                target_user="An on-call operator",
                success_flow="The operator opens the board and sees current service states.",
                deploy=False,
                deployment_provider="",
            )
            self.assertEqual(
                parse_roadmap(root / "docs/implementation/03_roadmap.md"), []
            )
            roadmap = """# Engineering Roadmap

## Phase 0 - Usable Status Board

Exit gate: an operator can inspect and filter deterministic service states.

| ID | Task | Priority | Status | PR |
|---|---|---|---|---|
| T-001 | Render the local service status board | P0 | Backlog | |
| T-002 | Filter services by health state | P0 | Backlog | |
| T-003 | Explain empty and unavailable states | P1 | Backlog | |

## Phase 1 - Shareable Operations View

Exit gate: a second operator can run the same verified workflow.

| ID | Task | Priority | Status | PR |
|---|---|---|---|---|
| T-100 | Package the board for another operator | P0 | Backlog | |
"""
            (root / "docs/implementation/03_roadmap.md").write_text(
                roadmap, encoding="utf-8"
            )
            result = draft_ready_queue(root, target=3)
            self.assertEqual(result.active_phase, "0")
            self.assertEqual(result.drafted, ("T-001", "T-002", "T-003"))
            self.assertEqual(result.promoted, ("T-001", "T-002", "T-003"))

            product = root / "product/index.html"
            product.parent.mkdir(parents=True)
            product.write_text(
                "<!doctype html><title>Signal Desk</title>"
                "<h1>Service health</h1><p>API: operational</p>",
                encoding="utf-8",
            )
            self.assertIn("API: operational", product.read_text(encoding="utf-8"))

            registry_path = root / "docs/implementation/user_test_registry.json"
            registry = json.loads(registry_path.read_text(encoding="utf-8"))
            registry["tasks"]["T-001"] = {
                "title": "Open the service status board",
                "prerequisites": ["Clean checkout"],
                "steps": [
                    "Open product/index.html",
                    "Confirm the API service is operational",
                ],
                "expected_result": "The operator sees the current API health state.",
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
