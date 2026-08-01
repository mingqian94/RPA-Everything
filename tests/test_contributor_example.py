"""The public contributor example must remain reproducible and reviewable."""

import json
from pathlib import Path

from harness.solidify import assess_trace, summarize_evidence
from harness.trace import load_trace


ROOT = Path(__file__).parent.parent
EXAMPLE = ROOT / "examples" / "contributor-lifecycle"


def test_contributor_trace_is_selector_based_and_has_no_detected_side_effect():
    record = load_trace(EXAMPLE / "trace.json")
    assessment = assess_trace(record)

    assert assessment["status"] == "ready_for_supervised_run"
    assert summarize_evidence(record)["counts"] == {"browser_command": 1, "dom_selector": 1}


def test_contributor_reviewed_skill_and_manifest_keep_result_evidence():
    skill = (EXAMPLE / "public_link.py").read_text(encoding="utf-8")
    manifest = json.loads((EXAMPLE / "public_link.manifest.json").read_text(encoding="utf-8"))

    assert "write_json_artifact" in skill
    assert "async with open_page" in skill
    assert '"iana.org" not in final_url.lower()' in skill
    assert manifest["status"] == "ready_for_supervised_run"
    assert manifest["review"]["external_action_risk"] == "none_detected"
