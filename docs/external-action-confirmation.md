# External Action Confirmation

Use this record for sending, publishing, approving, paying, deleting, or modifying remote data. Exploration and first-run debugging must stop before the final action.

## Confirmation Record

```text
Task name:
Skill being run:
Environment and account:

Final action allowed for this run:
(Be exact, for example: send one reviewed notice to the named group. Do not write "process all messages".)

Target and scope:
(Recipients / page / orders / files / time range. Never include a password, cookie, API key, or token.)

Maximum number of executions:
Visible success signal:
How the Skill must stop on failure:
Can it be reversed? If yes, how:

Approved by:
Approval time:
Confirmation statement: I reviewed the target, scope, and content and approve this one final action.
```

## Execution Rules

1. Without the exact confirmation statement, the Skill stops before the final submit, send, publish, approve, pay, or delete action.
2. Approval covers only the recorded target, scope, and execution count. Any scope change requires a new confirmation.
3. Harness exploration must also receive `--confirm-external` before an external action. The flag records a runtime choice; it does not replace this review.
4. Keep only the minimum result evidence. Do not retain accounts, secrets, cookies, customer data, or full sensitive screenshots.

See [SECURITY.md](../SECURITY.md) for the complete policy.

[中文](external-action-confirmation.zh-CN.md)
