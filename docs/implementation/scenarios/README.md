# Scenario Contracts

Every customer-visible task adds a Tier-0 markdown scenario named
`SC-NNN-short-name.md` with these exact metadata lines:

```markdown
# SC-001: Short outcome

- **Owner task:** T-001
- **Tier:** 0

## Given

## When

## Then

## Automated Evidence
```

The matching executable assertion belongs in the project's test suite. The
markdown contract stays readable to product, engineering, and agents.
