from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path

from jumpstart.audit import audit_repository


class AuditTests(unittest.TestCase):
    def test_detects_secret_shaped_content(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "bad.txt").write_text("ghp_" + "A" * 36, encoding="utf-8")
            problems = audit_repository(root)
            self.assertTrue(any("GitHub token" in problem for problem in problems))

    @unittest.skipIf(os.name == "nt", "symlink behavior differs on Windows")
    def test_detects_external_symlink(self) -> None:
        with (
            tempfile.TemporaryDirectory() as directory,
            tempfile.TemporaryDirectory() as outside,
        ):
            root = Path(directory)
            target = Path(outside) / "private.txt"
            target.write_text("private", encoding="utf-8")
            (root / "leak.txt").symlink_to(target)
            self.assertTrue(
                any("escapes repository" in item for item in audit_repository(root))
            )


if __name__ == "__main__":
    unittest.main()
