"""Public lifecycle demo must remain safe, reproducible, and evidence-driven."""

import json
import sys

import pytest

from harness import public_demo
from harness.doctor import Check


def test_public_demo_preview_has_full_lifecycle_without_execution(monkeypatch):
    monkeypatch.setattr(
        public_demo,
        "supervise_manifest",
        lambda *args, **kwargs: (_ for _ in ()).throw(AssertionError("preview must not execute")),
    )

    result = public_demo.run_public_demo(execute=False)

    assert result["status"] == "preview"
    assert [stage["id"] for stage in result["stages"]] == [
        "task_card", "trace_preview", "solidify", "supervised_run", "result_review",
    ]
    assert result["guarantees"] == {
        "login_required": False,
        "external_write": False,
        "llm_key_required": False,
    }


def test_public_demo_stops_when_browser_preflight_fails(monkeypatch):
    monkeypatch.setattr(public_demo, "check_chrome", lambda: Check("chrome_cdp", False, "off", "Start Chrome."))

    result = public_demo.run_public_demo(execute=True)

    assert result["status"] == "preflight_failed"
    assert result["next_action"]["id"] == "start_browser"


def test_public_demo_executes_reviewed_skill_and_validates_result(monkeypatch, tmp_path):
    result_artifact = tmp_path / "browser-result.json"
    result_artifact.write_text(json.dumps({
        "url": "https://www.iana.org/help/example-domains",
        "title": "Example Domains",
        "external_write": False,
    }), encoding="utf-8")

    monkeypatch.setattr(public_demo, "check_chrome", lambda: Check("chrome_cdp", True, "ready"))
    monkeypatch.setattr(public_demo, "OUTPUT_ROOT", tmp_path)
    monkeypatch.setattr(public_demo, "run_output_dir", lambda _name: tmp_path / "demo")
    monkeypatch.setattr(public_demo, "solidify_trace", lambda trace, output: {
        "status": "ready_for_supervised_run",
        "manifest": str(tmp_path / "generated.manifest.json"),
        "skill": str(tmp_path / "generated.py"),
    })
    monkeypatch.setattr(public_demo, "supervise_manifest", lambda manifest, execute: {
        "status": "needs_result_review",
        "exit_code": 0,
        "evidence": f"Result evidence: {result_artifact}",
    })

    result = public_demo.run_public_demo(execute=True)

    assert result["status"] == "passed"
    assert result["result"]["url"].startswith("https://www.iana.org/")
    assert result["result"]["external_write"] is False
    saved = json.loads((tmp_path / "demo" / "demo-summary.json").read_text(encoding="utf-8"))
    assert saved["artifacts"]["summary"].endswith("demo-summary.json")


def test_public_demo_rejects_result_paths_outside_output_root(monkeypatch, tmp_path):
    allowed = tmp_path / "allowed"
    allowed.mkdir()
    outside = tmp_path / "outside.json"
    outside.write_text("{}", encoding="utf-8")
    monkeypatch.setattr(public_demo, "OUTPUT_ROOT", allowed)

    assert public_demo._result_path(f"Result evidence: {outside}") is None


def test_public_demo_cli_returns_nonzero_when_evidence_validation_fails(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["public_demo.py"])
    monkeypatch.setattr(public_demo, "run_public_demo", lambda execute: {"status": "failed"})

    with pytest.raises(SystemExit) as exc:
        public_demo.main()

    assert exc.value.code == 1
