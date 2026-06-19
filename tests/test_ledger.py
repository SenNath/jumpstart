from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from jumpstart.ledger import append_record, verify_ledger


class LedgerTests(unittest.TestCase):
    def test_chain_detects_tampering(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "runs.jsonl"
            path.touch()
            append_record(path, {"task": "T-001", "status": "started"})
            append_record(path, {"task": "T-001", "status": "verified"})
            self.assertEqual(verify_ledger(path), (True, "2 records"))
            lines = path.read_text(encoding="utf-8").splitlines()
            record = json.loads(lines[0])
            record["event"]["status"] = "fabricated"
            lines[0] = json.dumps(record)
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")
            valid, reason = verify_ledger(path)
            self.assertFalse(valid)
            self.assertIn("hash mismatch", reason)

    def test_sensitive_keys_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "runs.jsonl"
            path.touch()
            with self.assertRaisesRegex(ValueError, "sensitive key"):
                append_record(path, {"api_key": "not-allowed"})


if __name__ == "__main__":
    unittest.main()
