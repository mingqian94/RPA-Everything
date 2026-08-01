# Task clarification

Before an Agent plans or touches a browser, app, phone, or local file, turn the request into a reviewable task card:

```bash
python run.py harness/clarify -- --goal "Extract today's order table from my CRM"
```

This command is local and read-only. It does not call an LLM, open an application, access an account, or authorize an external action.

The card identifies a likely execution surface (`browser`, `desktop`, `android`, `ios`, or `data`), the one preparation step a person needs to perform, and a safe next command that plans without executing.

If the goal includes a possible external side effect such as sending, publishing, approving, paying, deleting, or changing remote data, the card returns `needs_confirmation`. Clarification never grants permission: review with `--dry-run` first, then use `--confirm-external` only for the intentional execution.

For Agent integrations, call the read-only MCP tool `clarify_task` before `orchestrate` when the user request is ambiguous or requires a new environment.
