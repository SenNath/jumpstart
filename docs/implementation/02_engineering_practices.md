# Engineering Practices

## A. Evidence Before Claims

Run the verification command in the current work session and inspect its exit
status. A previous run, a plausible diff, or a green deployment job is not
evidence that the requested behavior works.

## B. Root Cause Before Fix

Reproduce the symptom, read the complete failure, identify the cause, then make
the smallest correction. Poll real conditions instead of guessing with sleeps.

## C. Test First

For behavioral work, write a failing test for the intended behavior, confirm it
fails for the right reason, then implement. Add integration tests at ownership
boundaries and a Tier-0 scenario for the customer-visible flow.

## D. Two-Stage Review

Review spec compliance first, then code quality and operational risk. Keep PRs
small enough that a reviewer can understand evidence and rollback in minutes.

## E. Own All CI And Live Behavior

Check every required workflow after merge. For deployed work, verify a real
feature route or user flow at the live URL. Health endpoints alone are not
proof of a new build.

## F. Stable Contract Before Gated Heavy Path

If a dependency or paid provider is awaiting approval, a task may ship the
provider interface, fake fixture, typed unavailable result, and tests. It must
not silently fall back in production or claim the heavy path works.

## G. State Hygiene

- Task IDs match `T-NNN` with one optional lowercase suffix.
- Scenario owner IDs use the parent digits-only task ID.
- One task per squash subject: `T-NNN: result`.
- Spec Author PRs and ship-sync PRs are serialized and deduplicated.
- Deferred tasks are explicit and never promoted by cron.
- Every shipped task has a user-test registry entry.
- Phase handoffs are thin pointers to this manual and the next queue.

## H. Generated Artifacts

The dashboard and shipped task archive are generated. Resolve conflicts by
rebasing and rerunning the generator. Never preserve a snapshot with copy,
checkout, or manual edits. CI checks exact drift.

## I. Isolation

Local agents work in a dedicated git worktree under
`.claude/worktrees/<task-name>` or an equivalent ignored directory. Branch
from current `origin/main`. Preserve unrelated user changes and stage explicit
paths only.

## J. External Tools

Discover available connectors before inventing a manual workaround. Use GitHub
for repository state, a real browser for UI checks, and the selected cloud CLI
for deployment. Request permission when access is absent. Do not request secret
values in chat or print them to logs.

## K. Deployment Conventions

- Give each service an explicit root directory and watch pattern.
- Treat browser-visible environment variables as public and build-time values.
- Configure explicit CORS origins for browser clients.
- Verify deployed version or behavior, not only liveness.
- Keep preview and production credentials scoped and separate.
