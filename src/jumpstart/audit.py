from __future__ import annotations

import re
from pathlib import Path

SKIP_DIRS = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
}
FORBIDDEN_FILES = {
    ".DS_Store",
    "id_rsa",
    "id_ed25519",
    "credentials.json",
    "service-account.json",
}
SECRET_PATTERNS = (
    ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("GitHub token", re.compile(r"(?:ghp|github_pat)_[A-Za-z0-9_]{20,}")),
    ("AWS access key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("Slack token", re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}")),
    (
        "generic secret assignment",
        re.compile(
            r"(?i)(?:api[_-]?key|secret|password|token)\s*[=:]\s*['\"]?[A-Za-z0-9+/=_-]{20,}"
        ),
    ),
)
TEXT_EXTENSIONS = {
    ".css",
    ".html",
    ".ini",
    ".js",
    ".json",
    ".md",
    ".py",
    ".sh",
    ".toml",
    ".txt",
    ".yaml",
    ".yml",
}


def _paths(root: Path):
    for path in root.rglob("*"):
        relative = path.relative_to(root)
        if any(part in SKIP_DIRS for part in relative.parts):
            continue
        yield path, relative


def audit_repository(root: Path, *, release: bool = False) -> list[str]:
    problems: list[str] = []
    resolved_root = root.resolve()
    for path, relative in _paths(root):
        if path.is_symlink():
            try:
                target = path.resolve(strict=True)
            except FileNotFoundError:
                problems.append(f"{relative}: broken symlink")
                continue
            if resolved_root not in (target, *target.parents):
                problems.append(f"{relative}: symlink escapes repository")
            continue
        if path.is_dir():
            if release and path.name in SKIP_DIRS - {".git"}:
                problems.append(f"{relative}: generated dependency/cache directory")
            continue
        if (
            path.name in FORBIDDEN_FILES
            or path.name.startswith(".env")
            and path.name != ".env.example"
        ):
            problems.append(f"{relative}: local or credential-bearing filename")
        if path.suffix.lower() not in TEXT_EXTENSIONS and path.name not in {
            "Makefile",
            "LICENSE",
        }:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for label, pattern in SECRET_PATTERNS:
            if pattern.search(text):
                problems.append(f"{relative}: possible {label}")
    return sorted(set(problems))
