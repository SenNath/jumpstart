from __future__ import annotations

import hashlib
import json
import os
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ZERO_HASH = "0" * 64
SENSITIVE_KEYS = {"token", "secret", "password", "cookie", "api_key", "private_key"}


def _canonical(data: object) -> bytes:
    return json.dumps(data, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _contains_sensitive_key(value: object) -> bool:
    if isinstance(value, dict):
        for key, nested in value.items():
            normalized = str(key).lower().replace("-", "_")
            if any(marker in normalized for marker in SENSITIVE_KEYS):
                return True
            if _contains_sensitive_key(nested):
                return True
    if isinstance(value, list):
        return any(_contains_sensitive_key(item) for item in value)
    return False


def _verify_lines(lines: list[str]) -> tuple[bool, str]:
    previous = ZERO_HASH
    count = 0
    for number, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError as exc:
            return False, f"line {number}: invalid JSON ({exc})"
        digest = record.pop("hash", None)
        if record.get("previous_hash") != previous:
            return False, f"line {number}: previous_hash mismatch"
        expected = hashlib.sha256(_canonical(record)).hexdigest()
        if digest != expected:
            return False, f"line {number}: hash mismatch"
        previous = digest
        count += 1
    return True, f"{count} records"


def verify_ledger(path: Path) -> tuple[bool, str]:
    if not path.exists():
        return True, "empty"
    return _verify_lines(path.read_text(encoding="utf-8").splitlines())


def append_record(path: Path, event: dict[str, Any]) -> str:
    if _contains_sensitive_key(event):
        raise ValueError("ledger event contains a sensitive key name")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+", encoding="utf-8") as handle:
        try:
            import fcntl

            fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
        except ImportError:
            # Windows does not expose fcntl. The append is still a single write,
            # but callers should serialize ledger writers on that platform.
            pass
        handle.seek(0)
        lines = [line for line in handle.read().splitlines() if line.strip()]
        valid, reason = _verify_lines(lines)
        if not valid:
            raise ValueError(f"refusing to append to invalid ledger: {reason}")
        previous = json.loads(lines[-1])["hash"] if lines else ZERO_HASH
        record: dict[str, Any] = {
            "recorded_at": datetime.now(UTC).isoformat(),
            "previous_hash": previous,
            "event": event,
        }
        record["hash"] = hashlib.sha256(_canonical(record)).hexdigest()
        handle.seek(0, os.SEEK_END)
        handle.write(json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n")
        handle.flush()
        os.fsync(handle.fileno())
    return str(record["hash"])
