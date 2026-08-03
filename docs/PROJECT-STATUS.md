# Project Status

[中文](PROJECT-STATUS.zh-CN.md)

Last updated: 2026-08-03.

## Product Goal

RPA-Everything helps a non-technical user describe repeated computer work to a desktop Agent. The Agent uses MCP/CLI to explore the permitted scope, writes a reviewable deterministic Skill, and hands it back for a supervised run and later scheduling.

The desktop Agent is the default intelligence layer. It does not need a second model key. Local model configuration is optional and used only by the built-in Planner or LLM vision fallback.

## Confirmed State

- The MCP server exposes 35 tools across browser, desktop, Android, iPhone assist, task clarification, Skill management, and Harness inspection.
- Setup, doctor, task clarification, the no-key demo, local DOCX generation, and the public browser lifecycle have been verified on Windows.
- macOS browser and desktop code paths exist, but the latest clean-install acceptance has not been repeated on a real Mac.
- Android uses ADB and requires device- and app-specific verification. iPhone support remains assistive only and does not claim remote touch.
- Linux and HarmonyOS are unverified and are not claimed as supported desktop targets.
- English and Chinese onboarding now distinguish the default desktop-Agent path from the optional built-in Planner path.
- The hero GIF reference is intentionally hidden until a real recording is available, so the README does not render a broken image.
- The package version is `0.2.0`; the latest published Git tag is `v0.1.0`.

## Current Evidence

- Local verification on Windows: `180 passed, 2 skipped` on 2026-08-03.
- CI status and history: [GitHub Actions](https://github.com/mingqian94/RPA-Everything/actions/workflows/ci.yml).
- Repeatable first-use acceptance: `powershell -ExecutionPolicy Bypass -File tools/verify-first-use.ps1`.
- Repeatable public browser lifecycle: `python run.py harness/public-demo --dry-run`, then `python run.py harness/public-demo`.
- Detailed evidence and limitations: [Capability Proof](CAPABILITY-PROOF.md) and [Platform Compatibility](platform-compatibility.md).

## Next Recommended Sequence

1. Verify the default desktop-Agent path from a fresh checkout: install the repository Skill, connect MCP/CLI, describe one workflow, generate a deterministic Skill, and complete one supervised run without a second model key.
2. Record a real 30-60 second workflow showing task clarification, Skill creation or solidification, terminal completion evidence, and the visible result.
3. Convert the recording to `docs/media/demo.gif`, keep it under 10 MB, and unhide the README image references.
4. Repeat setup and first-use acceptance on a real Mac and update the compatibility matrix with evidence.
5. Publish `v0.2.0` only after the desktop-Agent acceptance and real demo are complete; include the verified platform statement and concise changelog.

After these P0 items, prioritize a browser UI-drift refusal demo and an Android UI-node evidence run. Do not broaden platform claims before reproducible evidence exists.

## User And Agent Responsibilities

The Agent can complete repository changes, automated tests, local public demos, sensitive-information scans, commits, pushes, and release preparation. The user is needed for account login or MFA, approval of real external actions, an account-specific recording, and access to a real Mac or mobile device.

Only project code and durable project documentation belong in Git. Keep campaign materials, promotion operations, external-project research, private notes, run artifacts, screenshots with personal data, credentials, cookies, tokens, customer data, and private URLs out of the repository.

Before committing, run the test suite, lint, Markdown-link checks, and a sensitive-information scan. Do not report a platform or real workflow as verified unless current evidence exists.

The detailed ordered backlog is in [BACKLOG.md](BACKLOG.md).
