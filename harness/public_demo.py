"""Reproducible public Harness lifecycle demo with local result evidence."""

from __future__ import annotations

import argparse
import contextlib
import io
import json
import re
import shutil
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

from core.artifacts import OUTPUT_ROOT, run_output_dir
from harness.clarify import build_task_card
from harness.doctor import build_guidance, check_chrome
from harness.solidify import solidify_trace
from harness.supervise import supervise_manifest
from harness.trace import load_trace, replay_trace_sync

ROOT = Path(__file__).parent.parent
TRACE = ROOT / "examples" / "contributor-lifecycle" / "trace.json"
REVIEWED_SKILL = ROOT / "examples" / "contributor-lifecycle" / "public_link.py"
REVIEWED_MANIFEST = ROOT / "examples" / "contributor-lifecycle" / "public_link.manifest.json"
GOAL = "Open a public example page and follow its documentation link without any external write action."

_STAGES = (
    ("task_card", "Create a read-only task card"),
    ("trace_preview", "Preview the recorded browser actions"),
    ("solidify", "Generate and assess a deterministic Skill draft"),
    ("supervised_run", "Run the reviewed Skill once under supervision"),
    ("result_review", "Read the declared result artifact and verify the outcome"),
)


def _display_path(path: Path) -> str:
    resolved = path.resolve()
    try:
        return resolved.relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        return str(resolved)


def _preview() -> dict:
    record = load_trace(TRACE)
    trace_steps = replay_trace_sync(record, dry_run=True)
    return {
        "version": 1,
        "status": "preview",
        "goal": GOAL,
        "stages": [
            {"id": stage_id, "label": label, "status": "planned"}
            for stage_id, label in _STAGES
        ],
        "task_card": build_task_card(GOAL),
        "trace_steps": trace_steps,
        "guarantees": {
            "login_required": False,
            "external_write": False,
            "llm_key_required": False,
        },
        "next_command": "python run.py harness/public-demo",
    }


def _copy_reviewed_manifest(output_dir: Path) -> Path:
    manifest_path = output_dir / "reviewed.manifest.json"
    shutil.copyfile(REVIEWED_MANIFEST, manifest_path)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["skill"] = REVIEWED_SKILL.relative_to(ROOT).as_posix()
    manifest.setdefault("review", {})["last_supervised_run"] = None
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest_path


def _result_path(evidence: str) -> Path | None:
    match = re.search(r"^Result evidence:\s*(.+?)\s*$", evidence, flags=re.MULTILINE)
    if not match:
        return None
    candidate = Path(match.group(1).strip()).resolve()
    if not candidate.is_relative_to(OUTPUT_ROOT.resolve()):
        return None
    return candidate


def _valid_result(result: object) -> bool:
    if not isinstance(result, dict):
        return False
    parsed = urlparse(str(result.get("url", "")))
    host = (parsed.hostname or "").lower()
    return (
        parsed.scheme == "https"
        and (host == "iana.org" or host.endswith(".iana.org"))
        and result.get("external_write") is False
    )


def run_public_demo(execute: bool = True) -> dict:
    """Preview or execute the public lifecycle; execution never writes remotely."""
    preview = _preview()
    if not execute:
        return preview

    chrome = check_chrome()
    if not chrome.ok:
        guidance = build_guidance([chrome], target="browser")
        return {
            **preview,
            "status": "preflight_failed",
            "preflight": chrome.__dict__,
            "next_action": guidance["next_action"],
        }

    started = time.perf_counter()
    output_dir = run_output_dir("harness_public_demo")
    output_dir.mkdir(parents=True, exist_ok=True)
    record = load_trace(TRACE)
    trace_steps = replay_trace_sync(record, dry_run=True)

    generated_skill = output_dir / "generated" / "public_link.py"
    with contextlib.redirect_stdout(io.StringIO()):
        solidified = solidify_trace(str(TRACE), str(generated_skill))

    reviewed_manifest = _copy_reviewed_manifest(output_dir)
    supervised = supervise_manifest(str(reviewed_manifest), execute=True)
    evidence_path = _result_path(str(supervised.get("evidence", "")))
    result = None
    if evidence_path and evidence_path.exists():
        result = json.loads(evidence_path.read_text(encoding="utf-8"))

    passed = (
        solidified.get("status") == "ready_for_supervised_run"
        and supervised.get("status") == "needs_result_review"
        and supervised.get("exit_code") == 0
        and _valid_result(result)
    )
    stages = [
        {"id": "task_card", "status": "passed", "evidence": "Task card created without accessing an account."},
        {"id": "trace_preview", "status": "passed", "evidence": f"{len(trace_steps)} read-only browser steps."},
        {
            "id": "solidify",
            "status": "passed" if solidified.get("status") == "ready_for_supervised_run" else "failed",
            "evidence": _display_path(Path(str(solidified.get("manifest", "")))),
        },
        {
            "id": "supervised_run",
            "status": "passed" if supervised.get("exit_code") == 0 else "failed",
            "evidence": supervised.get("status", "unknown"),
        },
        {
            "id": "result_review",
            "status": "passed" if _valid_result(result) else "failed",
            "evidence": _display_path(evidence_path) if evidence_path else "Result artifact was not declared.",
        },
    ]
    summary = {
        "version": 1,
        "status": "passed" if passed else "failed",
        "goal": GOAL,
        "executed_at": datetime.now(timezone.utc).isoformat(),
        "elapsed_seconds": round(time.perf_counter() - started, 3),
        "stages": stages,
        "result": result,
        "artifacts": {
            "output_dir": _display_path(output_dir),
            "generated_skill": _display_path(generated_skill),
            "reviewed_manifest": _display_path(reviewed_manifest),
            "result_evidence": _display_path(evidence_path) if evidence_path else "",
        },
        "guarantees": preview["guarantees"],
        "next": (
            "The public lifecycle passed. Use a real user workflow next, preserving the same review and evidence gates."
            if passed else
            "Inspect the failed stage. Do not treat process exit as proof without a valid result artifact."
        ),
    }
    summary_path = output_dir / "demo-summary.json"
    summary["artifacts"]["summary"] = _display_path(summary_path)
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


def _argv() -> list[str]:
    try:
        return sys.argv[sys.argv.index("--") + 1:]
    except ValueError:
        return sys.argv[1:]


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a public, no-login Harness lifecycle demo.")
    parser.add_argument("--dry-run", action="store_true", help="Preview all lifecycle stages without opening a browser.")
    args = parser.parse_args(_argv())
    result = run_public_demo(execute=not args.dry_run)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result["status"] not in {"preview", "passed"}:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
