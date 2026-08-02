# Agent Bootstrap

Use this path with Codex, Claude Code, or another desktop Agent that can run local commands. The Agent installs dependencies, checks readiness, and runs a safe demo; the user keeps control of accounts, secrets, and final external actions.

## Prompt For The Agent

```text
In the RPA-Everything repository root, perform the safe Agent bootstrap.

1. Read AGENTS.md and SECURITY.md first.
2. On Windows run: powershell -ExecutionPolicy Bypass -File tools\agent-bootstrap.ps1.
   On macOS/Linux run: sh tools/agent-bootstrap.sh.
3. Use the desktop Agent's own model capability by default. Do not require llm.api_key. Mention local model configuration only if I explicitly choose the built-in Planner or vision fallback. Never guess, request, write, or print a secret.
4. Read the result of python run.py harness/demo and confirm that it did not use the network, perform an external action, or open a browser.
5. After setup, use harness/clarify only to create a read-only task card. Do not submit, publish, send, approve, pay, delete, or modify remote data.
6. Report completed steps, unmet prerequisites, and the next safe command. Do not install third-party MCP servers, upload local files, or reuse browser cookies without approval.
```

## Bootstrap Boundaries

- Installs Python dependencies and Playwright Chromium, and creates a local `config.yaml` template when missing.
- Does not write an LLM/API key, open a login flow, start the dedicated Chrome profile, or call a real business system.
- Missing model configuration is an optional doctor warning and does not block desktop-Agent use through MCP/CLI.
- Local model configuration is required only for the built-in `harness/agent` Planner or LLM vision fallback. Review a dry-run and the exported Skill before a real run.

[中文](agent-bootstrap.zh-CN.md)
