"""Regression coverage for persisted traces and external-action boundaries."""

import json
from pathlib import Path

from harness.solidify import solidify_trace
from harness.trace import export_trace_json, load_trace


FIXTURE = Path(__file__).parent / "fixtures" / "safety_trace_redacted.json"


def test_exported_trace_redacts_runtime_secrets_and_personal_data(tmp_path):
    email = "fixture.user" + "@" + "example.invalid"
    phone = "138" + "0013" + "8000"
    api_key = "sk-" + "fixture-value-123456"
    output = tmp_path / "trace.json"

    export_trace_json(
        f"Contact {email} or {phone}",
        [{
            "label": "browser",
            "trace": [{
                "tool": "browser_navigate",
                "args": {"url": f"https://example.com/?token={api_key}", "api_key": api_key},
                "is_error": False,
            }],
        }],
        str(output),
    )

    persisted = output.read_text(encoding="utf-8")
    assert email not in persisted
    assert phone not in persisted
    assert api_key not in persisted
    assert "<redacted-email>" in persisted
    assert "<redacted-phone>" in persisted
    assert "<redacted>" in persisted


def test_redacted_fixture_cannot_be_solidified_without_review(tmp_path):
    record = load_trace(FIXTURE)
    result = solidify_trace(str(FIXTURE), str(tmp_path / "unsafe_skill.py"))

    assert record["version"] == 1
    assert result["status"] == "needs_review"
    assert result["review"]["external_action_risk"] == "external_action_review_required"
    assert any("redacted runtime data" in reason for reason in result["review_reasons"])
    assert any("external side effect" in reason for reason in result["review_reasons"])

    manifest = json.loads((tmp_path / "unsafe_skill.manifest.json").read_text(encoding="utf-8"))
    assert manifest["status"] == "needs_review"
    assert manifest["review"]["last_supervised_run"] is None
