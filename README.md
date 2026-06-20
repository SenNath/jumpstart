# Jumpstart

![Jumpstart: turn a product idea into shipped software](docs/assets/jumpstart-social.png)

Jumpstart turns a product idea into a disciplined, agent-driven delivery loop.
Clone the repository, open an AI coding agent at the root, and describe what you
want to build. The agent is guided to clarify the brief, request only the tools
it needs, create a phased roadmap, draft task specs, implement in isolated
branches, verify behavior, and keep a local dashboard current.

Jumpstart is deliberately product-neutral. It does not choose your framework,
cloud, database, or AI provider. It supplies the operating system around those
choices: gates, evidence, state, automation, and handoffs.

## What You Get

- An `AGENTS.md` entrypoint that works with Codex, Claude Code, Cursor, Aider,
  and other agents that honor repository instructions.
- Interactive product bootstrap and tool-access discovery.
- A product-derived phase roadmap with a deterministic Ready queue.
- A scheduled Spec Author that opens reviewable task-spec PRs.
- Human gates for paid APIs, dependencies, schema migrations, deployment
  configuration, and production data.
- Task specs with acceptance criteria, rollback, scenarios, evidence, and a
  mandatory human user-test entry.
- Tier-0 scenario contracts and a two-stage review loop.
- An append-only, hash-chained agent-run ledger.
- Factory-health reporting for cycle time, review volume, off-ramps, and
  factory applicability.
- Automatic ship sync after a `T-NNN:` squash commit lands on `main`.
- A deterministic, offline dashboard with a CI drift guard.
- Security and secret scanning that runs locally and in CI.
- Phase handoff templates so a new agent can continue without rediscovering
  the project.

## Quick Start

Requirements: Git, Python 3.11+, and Make. GitHub CLI is needed only if you
want the included PR automations.

```bash
git clone https://github.com/SenNath/jumpstart.git my-product
cd my-product
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
make doctor
```

Then open Codex or Claude Code in this directory and say:

> I want to build [describe the product, users, and desired outcome].

The agent will follow `AGENTS.md`, ask only the blocking product questions,
discover relevant tools, and request access before using external systems.

You can also bootstrap directly:

```bash
jumpstart init --name "My Product" --idea "A concise product brief"
make dashboard
make check
make factory-report
```

Open `docs/implementation/dashboard.html` in a browser to inspect delivery
state. The file is generated from the roadmap and user-test registry; never
edit it by hand.

## How The Loop Works

```text
idea -> brief -> phased roadmap -> Ready task -> spec -> isolated branch
     -> tests + scenario -> PR + review -> live verification -> ship sync
     -> user test -> next task / phase handoff
```

1. `jumpstart init` records the product brief and required tool surfaces.
2. The agent creates `docs/implementation/03_roadmap.md` from the brief. The
   product determines how many phases exist, what they are called, and which
   observable exit gate closes each one; Jumpstart supplies no fixed sequence.
3. `jumpstart spec-author` keeps a small Ready queue without reopening tasks
   that are deliberately deferred behind a human gate.
4. The Builder ships one task per PR. Every task includes fresh test evidence
   and a Tier-0 scenario contract.
5. A squash commit beginning with `T-NNN:` triggers live-state sync, which
   marks the task Shipped, archives its spec, and regenerates the dashboard.
6. A phase closes only after its exit gate and human user tests pass.

See [Operating Principles](docs/implementation/01_operating_principles.md),
[Engineering Practices](docs/implementation/02_engineering_practices.md), and
[Orchestration](docs/implementation/04_orchestration.md) before adapting the
automation.

## GitHub Automation

The workflows are safe when secrets are absent:

- `ci.yml`: tests, scenario validation, secret audit, and dashboard drift.
- `spec_author.yml`: every four hours or manually, drafts specs on a branch and
  opens one deduplicated PR.
- `live_state_sync.yml`: after a task commit reaches `main`, opens a PR that
  updates shipped state. It refuses to ship without a user-test registry entry.

The workflows use the repository-scoped `GITHUB_TOKEN`; no personal access
token is required for a normal single-repository setup. Repository settings
must allow GitHub Actions to create pull requests if you want automated PRs.
In **Settings → Actions → General**, select read/write workflow permissions and
enable "Allow GitHub Actions to create and approve pull requests." Protect
`main` with the `ci`, `dashboard-drift-guard`, and `codeql` checks. Scheduled
and ship-sync workflows remain idle while `.harness/config.json` is
uninitialized.

The four workflow stages shown in launch artwork describe the delivery loop,
not a fixed four-phase product roadmap. Every initialized project gets its own
roadmap based on its users, risk, scope, and deployment needs.

## Security Model

- Credentials are never stored in configuration. Tool access records only a
  provider name and whether access is required.
- External actions are pinned to immutable commits and jobs use minimal
  permissions.
- Paid API calls, new dependencies, deploy changes, schema migrations, and
  production-data access stop at explicit approval gates.
- The release audit scans text files for common secret formats, unsafe external
  symlinks, private-key material, generated caches, and accidental local files.
- The dashboard has no third-party scripts and renders data with safe DOM APIs.

Run `make release-check` before publishing or sharing a fork.

## Repository Layout

```text
AGENTS.md                         agent entrypoint
.harness/config.json              product and tool-access configuration
.harness/deferred_tasks.txt       tasks that cron must leave in Backlog
.harness/runs.jsonl               append-only agent-run ledger
docs/implementation/              operating manual, roadmap, specs, dashboard
src/jumpstart/                    dependency-free harness CLI
tests/                            unit and disposable end-to-end tests
.github/workflows/                CI, Spec Author, and live-state sync
```

## Adapting Jumpstart

Keep the core guarantees even when you change the stack:

- generated state is regenerated, never hand-copied;
- completion claims require fresh evidence;
- deployments are verified at a live behavior URL;
- tasks are small enough to review in minutes;
- expensive or irreversible actions require a named human decision;
- deferred work stays deferred until its gate is explicitly cleared.

## License

Apache License 2.0. See [LICENSE](LICENSE).
