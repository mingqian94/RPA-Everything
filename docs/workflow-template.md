# Workflow Description Template

Give the following template to the desktop Agent and replace the placeholders with the real workflow.

```text
Turn this repeated job into an RPA Skill. Plan it first without performing the final submit, publish, or send action.

Task name:
(For example: export today's CRM follow-ups every morning.)

System to operate:
(Website URL / desktop application / Android app / iPhone assistive flow.)

What I will prepare:
(For example: Chrome is logged in; the phone is connected; source files are in a named folder.)

Exact manual steps:
1. Open ...
2. Click ...
3. Enter or select ...
4. Check ...
5. The final step is ... (If this sends, publishes, approves, pays, or deletes, stop and request my explicit confirmation.)

Success criteria:
(For example: an Excel file is downloaded; the page shows "Submitted"; the phone stops on the final publish screen.)

Do not:
(For example: do not publish; do not delete data; do not write accounts, customer data, or screenshots into code.)

Save the reviewed Skill under:
skills/<short-english-name>.py
```

Recommended desktop-Agent flow:

1. Create a read-only task card with `python run.py harness/clarify -- --goal "<the workflow above>"` or the MCP `clarify_task` tool.
2. Let the desktop Agent inspect the target and draft the Skill through MCP/CLI.
3. Review the generated code and any accompanying manifest.
4. Run once under supervision, stopping before any external action unless explicitly confirmed.
5. Schedule only after the supervised result matches the success criteria.

The optional built-in Planner can use `harness/agent --dry-run`, but it requires local model configuration. See [SECURITY.md](../SECURITY.md) before enabling any external action.

[中文](workflow-template.zh-CN.md)
