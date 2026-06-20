# Quality Loops

## Per Edit

Format, lint, type-check, and run the narrow failing test. Inspect the diff for
scope and accidental generated or secret files.

## Per Task

Run unit and integration tests, validate scenario contracts, run the security
audit, regenerate the dashboard, and perform the relevant browser or API smoke.

## Per PR

Review acceptance criteria and code quality separately. Confirm rollback,
irreducible gates, dependency changes, migrations, deployment impact, user-test
instructions, and fresh evidence.

## After Merge

Confirm main workflows, deploy, real live behavior, ship-sync PR, dashboard
state, and the user-test queue. A red post-merge workflow reopens ownership.

## Per Phase

Run the phase exit flow from a clean environment using fake or anonymized
fixtures, record residual risks, write the next handoff, and do a high-bar
review of the previous phase before beginning the next.

Run `make factory-report`. Review the slowest task cycles, substantive reviewer
corrections, and off-ramp reasons. When a pattern repeats, forward-test the
proposed contract change against the next three roadmap tasks and land it only
through normal review. This makes feedback durable without creating an
autonomous contract-rewriting loop.
