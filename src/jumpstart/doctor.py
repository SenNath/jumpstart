from __future__ import annotations

import shutil
import sys
from dataclasses import dataclass
from pathlib import Path

from .config import load_config


@dataclass(frozen=True)
class Check:
    name: str
    status: str
    detail: str
    required: bool


DEPLOYMENT_COMMANDS = {
    "railway": "railway",
    "vercel": "vercel",
    "fly": "flyctl",
    "aws": "aws",
    "gcp": "gcloud",
    "azure": "az",
}


def run_doctor(root: Path) -> list[Check]:
    config = load_config(root)
    checks = [
        Check(
            "python",
            "ok" if sys.version_info >= (3, 11) else "missing",
            sys.version.split()[0],
            True,
        ),
        Check(
            "git",
            "ok" if shutil.which("git") else "missing",
            shutil.which("git") or "not found",
            True,
        ),
        Check(
            "github",
            "ok" if shutil.which("gh") else "optional",
            shutil.which("gh") or "install gh for PR automation",
            False,
        ),
        Check(
            "browser",
            "available"
            if shutil.which("npx") or shutil.which("playwright")
            else "connector",
            "use Playwright CLI or the agent's browser connector for UI verification",
            False,
        ),
    ]
    deployment = config.get("deployment", {})
    if isinstance(deployment, dict) and deployment.get("enabled"):
        provider = str(deployment.get("provider", "")).lower()
        command = DEPLOYMENT_COMMANDS.get(provider)
        if command:
            found = shutil.which(command)
            checks.append(
                Check(
                    f"deploy:{provider}",
                    "ok" if found else "missing",
                    found or f"{command} not found",
                    True,
                )
            )
        else:
            checks.append(
                Check(
                    f"deploy:{provider or 'unset'}",
                    "manual",
                    "record and verify the provider CLI",
                    True,
                )
            )
    initialized = bool(config.get("initialized"))
    checks.append(
        Check(
            "product brief",
            "ok" if initialized else "pending",
            "initialized" if initialized else "describe the product to an agent",
            False,
        )
    )
    return checks
