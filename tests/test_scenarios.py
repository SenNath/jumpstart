from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from jumpstart.scenarios import validate_scenarios


class ScenarioTests(unittest.TestCase):
    def test_requires_complete_contract(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "docs/implementation/scenarios/SC-001-example.md"
            path.parent.mkdir(parents=True)
            path.write_text(
                "# SC-001: Example\n\n- **Owner task:** T-001\n- **Tier:** 0\n\n"
                "## Given\n\n## When\n\n## Then\n\n## Automated Evidence\n",
                encoding="utf-8",
            )
            self.assertEqual(validate_scenarios(root), [])


if __name__ == "__main__":
    unittest.main()
