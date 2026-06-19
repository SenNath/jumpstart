# Orchestration Model

## Roles

- **Product Steward:** resolves intent, gates, and tradeoffs.
- **Spec Author:** keeps a small, deduplicated Ready queue.
- **Planner:** maps one task to files, tests, scenarios, and rollback.
- **Builder:** implements the minimum complete change.
- **Reviewer:** checks spec compliance, quality, security, and evidence.
- **Verifier:** confirms CI and live behavior after merge.

One agent may perform several roles, but it must preserve the order and produce
the same artifacts.

## Task State

```text
Backlog -> Ready -> In progress -> In review -> Shipped
                   |                  |
                   +---- Blocked -----+
```

Backlog is intent. Ready means a reviewable spec exists and gates are resolved.
In progress means a named branch owns the work. In review means evidence is in
the PR. Shipped means the full definition in Operating Principles is true.

## Queue Refill

Spec Author finds the earliest active phase, counts Ready rows, excludes task
IDs listed in `.harness/deferred_tasks.txt`, drafts only the gap up to the
configured target, flips those rows to Ready, and regenerates the dashboard in
the same commit. An existing Spec Author PR blocks another scheduled batch.

## Ship Sync

A squash commit matching `T-NNN:` triggers a serialized workflow. It validates
the task and user-test entry, flips the roadmap row to Shipped, archives the
spec with the PR link, regenerates the dashboard, and opens a sync PR. Repeated
runs are idempotent.

## Phase Handoff

At a phase boundary, create `handoff/phase_<next>_handoff.md` containing the
next queue, unresolved gates, live endpoints, and high-value review targets.
Point back to this manual rather than copying it.
