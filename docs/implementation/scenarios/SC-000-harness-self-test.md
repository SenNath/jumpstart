# SC-000: Harness lifecycle remains deterministic

- **Owner task:** T-000
- **Tier:** 0

## Given

A clean temporary checkout of Jumpstart.

## When

The disposable lifecycle test initializes a product, drafts a task, records a
run, registers a user test, ships the task, and regenerates the dashboard.

## Then

State is internally consistent, the ledger chain verifies, the dashboard has no
drift, and the temporary project is deleted by the test runner.

## Automated Evidence

`python -m unittest tests.test_lifecycle`
