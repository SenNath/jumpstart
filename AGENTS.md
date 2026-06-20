# Jumpstart Agent Contract

This is the first file every coding agent must read. It is tool-neutral and
applies to Codex, Claude Code, Cursor, Aider, and compatible agents.

## First Contact

Read `.harness/config.json`.

If `initialized` is `false`:

1. Ask for the product idea, target user, desired outcome, and the smallest
   end-to-end success flow. Ask no more than three questions at once.
2. Ask whether hosted deployment is wanted now. Do not assume a cloud.
3. Run `python -m jumpstart init` with the answers.
4. Inspect the repository and use available tool discovery. Request access
   only for tools relevant to the chosen product: GitHub for PRs, a browser for
   UI verification, the selected cloud CLI for deployment, and optional
   observability, database, design, or communication connectors when justified.
5. Record required and optional surfaces in `.harness/config.json`; never store
   credentials, tokens, account IDs, cookies, or secret values.
6. Create `docs/implementation/03_roadmap.md` from the brief before writing
   product code. Decide the phase count, names, tasks, and observable exit
   gates from this product; Jumpstart intentionally provides no default phases.

If `initialized` is `true`, pick the highest-priority Ready task whose
dependencies and human gates are satisfied.

## Read Before Editing

1. `docs/implementation/00_product_brief.md`
2. `docs/implementation/01_operating_principles.md`
3. `docs/implementation/02_engineering_practices.md`
4. `docs/implementation/03_roadmap.md`
5. The selected task under `docs/implementation/tasks/`

## Irreducible Human Gates

Stop and obtain an explicit approval recorded in the task spec before:

- adding or materially upgrading a third-party dependency;
- spending money through an API or service;
- changing a customer-facing schema or running a migration;
- changing deployment, infrastructure, IAM, CI write permissions, or secrets;
- reading or writing production/customer data.

An approval applies only to the named task and bounded action. Never infer a
blanket approval from earlier work.

## Shipping Rules

- Never push directly to `main`; use one task per PR.
- Branch from current `origin/main` as `agent/T-NNN-short-slug` in an isolated
  worktree. Never edit a teammate's primary checkout.
- Stage intended paths explicitly. Do not use `git add -A` in a mixed tree.
- Do not add dependencies, paid calls, deploy edits, schema migrations, or
  production-data access without the corresponding gate.
- Test first for behavioral changes. Run `make check` and `make scenarios`.
- Add a Tier-0 scenario and an entry in
  `docs/implementation/user_test_registry.json` for every shipped task.
- Keep the squash subject in the form `T-NNN: concise result`.
- Never hand-edit generated dashboard or shipped archive state. Run the CLI.
- Never use `--no-verify`, force-push, weaken tests, or commit a secret.
- A task is not Shipped until main CI is green and deployed behavior is verified
  at the live URL when deployment is part of the task.

## Evidence Standard

No completion claim without a fresh command result. A green deploy job is not
proof that the new behavior is live. Verify the route, page, or user flow.

The PR body must include:

- task/spec link and acceptance checklist;
- fresh check and scenario evidence;
- manual or browser smoke evidence;
- out-of-scope items;
- rollback procedure;
- gates requested or explicitly not needed.

## Factory Learning Loop

Record `task_started`, each substantive `review_feedback`, `off_ramp`, and
`shipped` event with `jumpstart record-run`. An off-ramp means the request left
the autonomous path for manual handling and must include a reason. Run
`jumpstart factory-report` at phase boundaries to inspect cycle time, review
volume, and factory applicability.

Repeated review corrections or off-ramp reasons are contract-refinement
candidates. Aggregate them into a normal human-reviewed PR against `AGENTS.md`,
the relevant module contract, tests, or scaffolding. Never let generated
feedback rewrite contracts or lower gates automatically.

## Working With Tools

Use connected tools directly when access exists. Do not ask a human to paste
logs or perform routine CLI operations. Request authorization through the
agent's normal permission mechanism when a connector, login, secret, cloud
change, or production surface is required. Never print secret values.

## When Blocked

Investigate the root cause first. If the blocker is a gate, ambiguity, external
state, or a repeated failure you cannot resolve safely, write it under the task
spec's `Escalations` section and ask one precise question.
