# Security Policy

## Reporting A Vulnerability

Do not open a public issue for a suspected vulnerability. Use GitHub's private
security advisory flow for this repository and include reproduction steps,
impact, and any suggested mitigation. Maintainers will acknowledge a report
within seven days.

## Supported Versions

Security fixes are applied to the latest release and the default branch.

## Credential Safety

Jumpstart never needs credential values in tracked files. Use your agent's
connector, local credential store, environment, or GitHub Actions secrets.
Before publishing a fork, run:

```bash
make release-check
```

If a credential is committed, revoke it first, remove it from all reachable
history, and document the incident privately. Deleting only the working-tree
file is not sufficient.
