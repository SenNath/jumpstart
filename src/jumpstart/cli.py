from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .audit import audit_repository
from .config import find_root, load_config
from .dashboard import check_dashboard, regenerate_dashboard
from .doctor import run_doctor
from .factory_health import factory_report
from .initializer import initialize
from .ledger import append_record, verify_ledger
from .scenarios import validate_scenarios
from .spec_author import draft_ready_queue
from .state import validate_state
from .sync import ship_task


def _ask(value: str | None, prompt: str) -> str:
    if value is not None:
        return value
    if not sys.stdin.isatty():
        raise ValueError(f"{prompt} is required in non-interactive mode")
    answer = input(f"{prompt}: ").strip()
    if not answer:
        raise ValueError(f"{prompt} is required")
    return answer


def _root(args: argparse.Namespace) -> Path:
    return find_root(args.root)


def command_init(args: argparse.Namespace) -> int:
    root = _root(args)
    name = _ask(args.name, "Product name")
    idea = _ask(args.idea, "Product idea")
    target_user = _ask(args.target_user, "Target user")
    success_flow = _ask(args.success_flow, "Smallest end-to-end success flow")
    provider = args.deployment_provider or ""
    if args.deploy and not provider and sys.stdin.isatty():
        provider = input("Deployment provider: ").strip()
    config = initialize(
        root,
        name=name,
        idea=idea,
        target_user=target_user,
        success_flow=success_flow,
        deploy=args.deploy,
        deployment_provider=provider,
        force=args.force,
    )
    print(f"initialized {config['project']['name']} at {root}")
    print("next: refine docs/implementation/03_roadmap.md, then run make spec-author")
    return 0


def command_doctor(args: argparse.Namespace) -> int:
    checks = run_doctor(_root(args))
    if args.json:
        print(json.dumps([check.__dict__ for check in checks], indent=2))
    else:
        for check in checks:
            print(f"[{check.status:9}] {check.name}: {check.detail}")
    return (
        1
        if any(check.required and check.status == "missing" for check in checks)
        else 0
    )


def command_dashboard(args: argparse.Namespace) -> int:
    changed = regenerate_dashboard(_root(args))
    print("dashboard regenerated" if changed else "dashboard already current")
    return 0


def command_check_dashboard(args: argparse.Namespace) -> int:
    valid, reason = check_dashboard(_root(args))
    print(reason)
    return 0 if valid else 1


def command_spec_author(args: argparse.Namespace) -> int:
    root = _root(args)
    config = load_config(root)
    if not config.get("initialized"):
        raise ValueError("initialize the product before running Spec Author")
    target = args.target or int(config.get("ready_queue_target", 3))
    result = draft_ready_queue(root, target=target, dry_run=args.dry_run)
    print(
        json.dumps(
            {
                "active_phase": result.active_phase,
                "drafted": result.drafted,
                "promoted": result.promoted,
                "dry_run": args.dry_run,
            },
            indent=2,
        )
    )
    return 0


def command_validate_scenarios(args: argparse.Namespace) -> int:
    problems = validate_scenarios(_root(args))
    if problems:
        for problem in problems:
            print(f"ERROR: {problem}")
        return 1
    print("scenario contracts valid")
    return 0


def command_validate_state(args: argparse.Namespace) -> int:
    problems = validate_state(_root(args))
    if problems:
        for problem in problems:
            print(f"ERROR: {problem}")
        return 1
    print("tracked harness state is consistent")
    return 0


def command_audit(args: argparse.Namespace) -> int:
    problems = audit_repository(_root(args), release=args.release)
    if problems:
        for problem in problems:
            print(f"ERROR: {problem}")
        return 1
    print("repository audit clean")
    return 0


def command_record_run(args: argparse.Namespace) -> int:
    root = _root(args)
    event = {
        "task": args.task,
        "actor": args.actor,
        "status": args.status,
        "evidence": args.evidence or [],
    }
    if args.stage:
        event["stage"] = args.stage
    if args.reason:
        event["reason"] = args.reason
    if args.status == "off_ramp" and not args.reason:
        raise ValueError("off_ramp records require --reason")
    digest = append_record(root / ".harness/runs.jsonl", event)
    print(f"recorded {digest}")
    return 0


def command_factory_report(args: argparse.Namespace) -> int:
    report = factory_report(_root(args) / ".harness/runs.jsonl")
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


def command_verify_ledger(args: argparse.Namespace) -> int:
    valid, reason = verify_ledger(_root(args) / ".harness/runs.jsonl")
    print(reason)
    return 0 if valid else 1


def command_ship(args: argparse.Namespace) -> int:
    result = ship_task(
        _root(args), task_id=args.task, pr_url=args.pr, dry_run=args.dry_run
    )
    print(result)
    return 0


def command_release_check(args: argparse.Namespace) -> int:
    root = _root(args)
    failures: list[str] = []
    failures.extend(audit_repository(root, release=True))
    failures.extend(validate_scenarios(root))
    failures.extend(validate_state(root))
    dashboard_ok, dashboard_reason = check_dashboard(root)
    if not dashboard_ok:
        failures.append(dashboard_reason)
    ledger_ok, ledger_reason = verify_ledger(root / ".harness/runs.jsonl")
    if not ledger_ok:
        failures.append(f"ledger: {ledger_reason}")
    if failures:
        for failure in sorted(set(failures)):
            print(f"ERROR: {failure}")
        return 1
    print("release check clean")
    return 0


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(prog="jumpstart")
    result.add_argument("--root", help="repository root; defaults to auto-discovery")
    subparsers = result.add_subparsers(dest="command", required=True)

    init = subparsers.add_parser("init", help="initialize a product brief")
    init.add_argument("--name")
    init.add_argument("--idea")
    init.add_argument("--target-user")
    init.add_argument("--success-flow")
    init.add_argument("--deploy", action="store_true")
    init.add_argument("--deployment-provider", default="")
    init.add_argument("--force", action="store_true")
    init.set_defaults(handler=command_init)

    doctor = subparsers.add_parser("doctor", help="inspect local tool readiness")
    doctor.add_argument("--json", action="store_true")
    doctor.set_defaults(handler=command_doctor)

    dashboard = subparsers.add_parser("dashboard", help="regenerate the dashboard")
    dashboard.set_defaults(handler=command_dashboard)
    check_dashboard_parser = subparsers.add_parser(
        "check-dashboard", help="fail on dashboard drift"
    )
    check_dashboard_parser.set_defaults(handler=command_check_dashboard)

    spec = subparsers.add_parser("spec-author", help="refill and draft the Ready queue")
    spec.add_argument("--target", type=int)
    spec.add_argument("--dry-run", action="store_true")
    spec.set_defaults(handler=command_spec_author)

    scenarios = subparsers.add_parser(
        "validate-scenarios", help="validate scenario contracts"
    )
    scenarios.set_defaults(handler=command_validate_scenarios)

    state = subparsers.add_parser(
        "validate-state", help="validate roadmap, specs, archive, and user tests"
    )
    state.set_defaults(handler=command_validate_state)

    audit = subparsers.add_parser(
        "audit", help="scan for secrets and unsafe repository files"
    )
    audit.add_argument("--release", action="store_true")
    audit.set_defaults(handler=command_audit)

    record = subparsers.add_parser(
        "record-run", help="append a hash-chained run record"
    )
    record.add_argument("--task", required=True)
    record.add_argument("--actor", required=True)
    record.add_argument("--status", required=True)
    record.add_argument("--evidence", action="append")
    record.add_argument("--stage")
    record.add_argument("--reason")
    record.set_defaults(handler=command_record_run)

    report = subparsers.add_parser(
        "factory-report", help="report cycle time, review volume, and off-ramps"
    )
    report.set_defaults(handler=command_factory_report)

    verify = subparsers.add_parser("verify-ledger", help="verify the run ledger chain")
    verify.set_defaults(handler=command_verify_ledger)

    ship = subparsers.add_parser("ship", help="apply shipped state for one task")
    ship.add_argument("--task", required=True)
    ship.add_argument("--pr", required=True)
    ship.add_argument("--dry-run", action="store_true")
    ship.set_defaults(handler=command_ship)

    release = subparsers.add_parser(
        "release-check", help="run public-release safety checks"
    )
    release.set_defaults(handler=command_release_check)
    return result


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        return int(args.handler(args))
    except (FileNotFoundError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
