"""Structured, human-readable pauses for Harness workflows."""

from __future__ import annotations

from typing import Any


def build_human_step(
    *,
    reason: str,
    message: str,
    action: str,
    resume_condition: str,
    step_id: str = "",
    resume_command: str = "",
    evidence: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Return a handoff that asks the user to take exactly one bounded action."""
    handoff: dict[str, Any] = {
        "status": "needs_human_step",
        "id": step_id or reason,
        "reason": reason,
        "message": message,
        "action": action,
        "resume_condition": resume_condition,
        "evidence": evidence or {},
    }
    if resume_command:
        handoff["resume_command"] = resume_command
    return handoff
