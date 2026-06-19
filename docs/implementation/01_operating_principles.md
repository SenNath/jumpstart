# Operating Principles

## Autonomy

Autonomy is earned by evidence. New or sensitive areas begin at Low autonomy;
ordinary implementation areas default to Medium. High autonomy may merge only
after a documented history of clean tasks and never bypasses a human gate.

| Level | Agent may do | Human approval still required |
|---|---|---|
| Off | Read and investigate | Every change |
| Low | Scoped edits and tests | PR, dependency, cross-boundary change |
| Medium | Edit, test, and open PR | Irreducible gates |
| High | Medium plus merge after review and green checks | Irreducible gates |

## Irreducible Gates

1. **Dependency:** a new dependency or major upgrade, with alternatives and
   supply-chain impact.
2. **Paid service:** an explicit maximum spend and shutdown condition.
3. **Schema:** migration, compatibility, and rollback plans.
4. **Deployment:** CI, infrastructure, IAM, domain, secret, or environment
   changes.
5. **Production data:** named data source, purpose, duration, and approver.

When a heavy implementation is gated, ship a stable contract and typed
unavailable path if that creates real downstream value without pretending the
capability exists.

## Hard Rules

- No direct push to `main`, red merge, force push, or verification bypass.
- No secret, credential, customer data, or private endpoint in git.
- No paid call, dependency, migration, deploy edit, or production data without
  its gate.
- No removal or weakening of tests to make CI green.
- No completion claim without fresh evidence.
- No task larger than a quick human review unless the spec explains the split.
- No generated-state edits by hand.

## Escalation

Stop when the spec conflicts with product intent, a gate is required, existing
behavior fails for an unknown reason, or progress requires an unsafe
assumption. Record the question in the task and ask one precise question.

## Definition Of Shipped

A task is Shipped only after its PR is merged, main CI is green, acceptance
criteria and Tier-0 scenario pass, user-test instructions exist, the deployed
behavior is verified when applicable, rollback is documented, and ship sync
updates the roadmap and dashboard.
