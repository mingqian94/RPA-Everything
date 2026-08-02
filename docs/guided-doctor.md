# Guided doctor

Use guided doctor when an Agent or a first-time user needs one concrete next action instead of a raw list of environment checks.

```bash
python run.py harness/doctor --guided --target browser --json
```

Supported targets are `auto`, `browser`, `desktop`, `android`, `ios`, and `local`. Selecting a target makes its prerequisite blocking. For example, Chrome is optional in a general check but required for a browser workflow.

Model configuration is optional when a desktop Agent drives MCP or CLI tools. To check the framework's built-in Planner or LLM vision fallback, opt in explicitly:

```bash
python run.py harness/doctor --guided --target browser --require-llm --json
```

The result contains:

- `blocking_items`: checks that must pass for the selected target.
- `warnings`: unavailable capabilities that do not block the selected target.
- `next_action`: the first action to take, its `owner`, a safe command when one exists, and a completion condition.
- `actions`: the remaining blocking actions in priority order.

An `agent` action may be executed locally after normal review. A `user` action requires physical access, account configuration, login, trust confirmation, or a secret. The command never asks an Agent to paste, print, or commit a key.

After each action, rerun the same command. When `status` is `ready`, pass the real workflow to `harness/clarify` before planning execution.
