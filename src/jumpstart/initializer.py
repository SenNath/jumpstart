from __future__ import annotations

from pathlib import Path

from .config import load_config, slugify, write_json_atomic
from .dashboard import regenerate_dashboard


def initialize(
    root: Path,
    *,
    name: str,
    idea: str,
    target_user: str,
    success_flow: str,
    deploy: bool,
    deployment_provider: str,
    force: bool = False,
) -> dict[str, object]:
    values = [name, idea, target_user, success_flow]
    if any(not value.strip() for value in values):
        raise ValueError("name, idea, target user, and success flow are required")
    if deploy and not deployment_provider.strip():
        raise ValueError("deployment provider is required when deployment is enabled")
    config = load_config(root)
    if config.get("initialized") and not force:
        raise ValueError(
            "project is already initialized; pass --force to replace the brief"
        )
    config["initialized"] = True
    config["project"] = {
        "name": name.strip(),
        "slug": slugify(name),
        "idea": idea.strip(),
        "target_user": target_user.strip(),
        "success_flow": success_flow.strip(),
    }
    config["deployment"] = {
        "enabled": bool(deploy),
        "provider": deployment_provider.strip().lower() if deploy else "",
        "live_url": "",
    }
    write_json_atomic(root / ".harness/config.json", config)
    brief = f"""# Product Brief

Status: initialized

## Product

{name.strip()}

## Idea

{idea.strip()}

## Target User

{target_user.strip()}

## Smallest End-To-End Success Flow

{success_flow.strip()}

## Deployment

{"Hosted deployment requested using " + deployment_provider.strip() + "." if deploy else "Local-first; hosted deployment is not currently required."}

## Non-Goals And Constraints

The agent must clarify these before the first product implementation task.

## Roadmap Design

The agent and user must derive the phase count, phase names, tasks, and exit
gates from this brief. Jumpstart does not prescribe a fixed phase model.
"""
    (root / "docs/implementation/00_product_brief.md").write_text(
        brief, encoding="utf-8"
    )
    regenerate_dashboard(root)
    return config
