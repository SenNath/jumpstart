# Tool Access

Jumpstart records capability needs, never credentials.

## Discovery Order

1. Local language, package, test, and build tools.
2. Git and the repository host CLI.
3. Browser automation for any user interface.
4. Deployment CLI only when hosted deployment is selected.
5. Database, observability, design, issue tracker, and communication connectors
   only when the product or task benefits from them.

## Agent Behavior

- Check whether a connector or CLI is already available.
- Request authorization through the agent's permission flow.
- Explain the minimum action and scope requested.
- Do not ask users to paste tokens, cookies, secret values, or production data.
- Use a local fake when access is optional or gated.
- Record the provider and status in `.harness/config.json`, not the credential.

## Deployment Choice

Deployment is opt-in during bootstrap. If enabled, the agent proposes a provider
based on the stack and constraints, records the choice, requests the provider
CLI only when needed, and treats configuration changes as a human gate.
