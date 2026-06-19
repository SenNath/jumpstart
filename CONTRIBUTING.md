# Contributing

Contributions are welcome when they preserve Jumpstart's product-neutral and
secure-by-default contract.

1. Open an issue for behavioral or workflow changes.
2. Create an isolated branch or worktree.
3. Keep the change focused and add tests.
4. Run `make check`, `make scenarios`, and `make release-check`.
5. Open a PR with evidence, rollback notes, and any security implications.

Never include credentials, private project information, customer data, or a
generated sample project in a contribution.

## Review And Merge

- All changes arrive through a pull request; direct pushes to `main` are blocked.
- At least one CODEOWNER approval is required, stale approvals are dismissed,
  and every review conversation must be resolved.
- CI, CodeQL, and the generated-dashboard drift guard must pass.
- Maintainers may ask for a smaller change when a PR mixes unrelated behavior.
- First-time contributors retain credit in the squash commit and release notes.

## Finding Work

Issues labeled `good first issue` have bounded scope and a maintainer-approved
direction. Issues labeled `help wanted` are ready for community design or
implementation discussion. For usage questions, start a GitHub Discussion
instead of opening a bug.

By participating, you agree to follow the [Code of Conduct](CODE_OF_CONDUCT.md).
