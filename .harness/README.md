# Harness State

- `config.json` contains non-secret project and tool choices.
- `deferred_tasks.txt` protects gated Backlog tasks from cron promotion.
- `runs.jsonl` is an append-only, hash-chained agent-run ledger.

Never put credentials, account identifiers, cookies, customer data, or private
URLs in this directory.
