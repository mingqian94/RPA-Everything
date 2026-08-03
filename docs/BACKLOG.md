# RPA-Everything Backlog

This is the working backlog for a local-first Harness Agent: an Agent explores a repeated task once, then the result becomes a reviewed deterministic Skill. Priorities are ordered by user value and evidence, not by feature count.

For the dated handoff snapshot, verified evidence, and user/Agent responsibilities, read [Project Status](PROJECT-STATUS.md) or [项目当前状态](PROJECT-STATUS.zh-CN.md).

## Current Milestone: First Reliable User Workflow

The next milestone is not broader platform coverage. It is one non-technical user completing a useful workflow from plain-language description to a reviewed, repeatable Skill with clear evidence and recovery behavior.

### P0: Product Readiness

- [ ] Record a real 30-60 second browser workflow: task card -> dry-run -> trace -> solidified Skill -> supervised result evidence. Do not present generated art as execution evidence.
- [ ] Verify the default desktop-Agent path from a fresh checkout: install the repository Skill, connect MCP/CLI, describe one workflow, generate a deterministic Skill, and complete one supervised run without a second model key.
- [x] Reduce first-run configuration to a guided doctor result with precise next actions; desktop-Agent users are not blocked on a second model key.
- [ ] Verify the macOS install path with a real user or CI-capable maintainer. Do not upgrade the support claim without evidence.
- [ ] Publish the next tagged GitHub release after the guided onboarding and real workflow demo are complete; include a concise changelog and verified platform statement.
- [x] Add a reproducible public browser lifecycle that validates a declared result artifact without login, an LLM key, or external writes.
- [x] Run a clean Windows installation check: setup, doctor, task clarification/no-key preview, and one local showcase. Evidence: `docs/platform-compatibility.md`.
- [x] Turn the clean-install results into a platform compatibility matrix: Windows, macOS, Android, iPhone assist, Linux, and HarmonyOS.

### P1: User Validation

- [ ] Convert the three most common user goals into copy-paste workflow templates and reproducible Skills.
- [ ] Record recurring setup failures and requested automation targets as reproducible GitHub issues.
- [ ] Review user feedback weekly and reflect accepted fixes in the changelog.
- [x] Add issue templates for failed setup and new automation targets.
- [x] Add a contribution-ready example that starts as an SOP, captures a trace, and lands as a reviewed Skill.

## Product Backlog

### P1: Trustworthy Skill Lifecycle

- [x] Make Skill manifests easier to inspect: input assumptions, target platform, required permissions, external-action risk, and last supervised run.
- [x] Record the evidence level used by each solidified step (network/API, DOM selector, template, coordinate), its fallback, and the latest supervised proof.
- [x] Add regression fixtures for trace solidification and redaction so a framework change cannot weaken safety boundaries unnoticed.
- [x] Improve run history export for bug reports while keeping screenshots, URLs, and secrets opt-in and redacted by default.
- [x] Add a clear recovery path when a deterministic Skill detects UI drift: stop, capture redacted evidence, and return a repair task to the Agent.
- [x] Return `needs_human_step` for browser login/MFA, including evidence, the requested user action, and a resume condition. Extend this to other interaction types only when their detection is reliable.

### P1: Non-Developer Onboarding

- [x] Reduce first-run diagnosis to one prioritized action with an owner, safe command, and completion condition.
- [x] Add a safe Agent bootstrap and no-key lifecycle preview: install dependencies, create only a template config, then inspect a bundled trace without network or external actions.
- [x] Add a read-only Agent runtime snapshot: available Skills, connected browser/device state, safety policy, and the recommended next command.
- [x] Add a plain-language Skill review checklist before a user enables scheduling or external actions.
- [x] Provide a minimal "first useful task" walkthrough that takes under ten minutes and has no external side effect.

### P2: Evidence and Showcase Coverage

- [ ] Add a repeatable desktop showcase that uses template matching instead of coordinates and documents the asset-maintenance cost.
- [ ] Add a browser showcase that demonstrates UI drift detection and safe refusal to continue.
- [ ] Prototype a compact browser exploration-state view; use it only to guide exploration and convert it into durable selectors during solidification.
- [ ] Add an Android evidence run that uses UI nodes and deliberately stops before final publishing.
- [ ] Keep iPhone support explicitly assistive until a reliable, reviewable remote-control path exists.

### P2: Ecosystem and Community

- [x] Publish a short contributor guide for the full path: SOP -> trace -> Skill -> manifest -> supervised verification.
- [ ] Curate accepted community Skills by evidence quality, maintenance status, and safety boundary, not by raw quantity.

## Explicitly Deferred

- Full autonomous publishing, approval, payment, deletion, or remote-data mutation without an explicit confirmation step.
- Claiming Linux or HarmonyOS desktop automation support before a real verified target exists.
- Turning the project into a broad no-code automation platform or a hosted SaaS before the local Harness workflow is proven.
- Expanding platform count at the cost of reproducible demos, clear diagnostics, and safe recovery.

## Triage Rules

1. A P0 item blocks the current project milestone or weakens user trust.
2. A P1 item removes repeated onboarding, maintenance, or review friction.
3. A P2 item expands demonstrated coverage after the core workflow is stable.
4. Every new item must state the user outcome, evidence required, platform assumptions, and external-action boundary before implementation begins.
