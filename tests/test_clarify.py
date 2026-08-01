"""Tests for the no-side-effect task clarification entrypoint."""

from harness.clarify import build_task_card
from harness.handoff import build_human_step


def test_clarify_browser_task_returns_a_safe_planning_card():
    card = build_task_card("从已打开的网页提取本周订单表格")

    assert card["status"] == "ready_to_plan"
    assert card["task_type"] == "browser"
    assert card["safety"]["requires_explicit_confirmation"] is False
    assert "--dry-run" in card["next_command"]
    assert any(item["id"] == "target_context" for item in card["human_steps"])


def test_clarify_detects_external_side_effects_without_authorizing_them():
    card = build_task_card("汇总今天的 Excel 销售数据后发送给财务")

    assert card["task_type"] == "data"
    assert card["status"] == "needs_confirmation"
    assert card["safety"]["requires_explicit_confirmation"] is True
    assert "send" in card["safety"]["detected_side_effects"]
    assert "--confirm-external" not in card["next_command"]
    assert "--confirm-external" in card["execution_requirement"]


def test_clarify_routes_phone_tasks_to_android_preflight():
    card = build_task_card("用 Android 手机录入三条客户回访记录")

    assert card["task_type"] == "android"
    assert card["human_steps"][0]["id"] == "device_ready"


def test_clarify_does_not_treat_local_file_creation_as_a_remote_change():
    card = build_task_card("Read a local Word input and create a local report")

    assert card["task_type"] == "data"
    assert card["status"] == "ready_to_plan"
    assert "remote_change" not in card["safety"]["detected_side_effects"]


def test_clarify_detects_mutation_when_a_remote_system_is_named():
    card = build_task_card("Create a customer record in the CRM")

    assert card["status"] == "needs_confirmation"
    assert "remote_change" in card["safety"]["detected_side_effects"]


def test_human_step_has_one_action_and_a_safe_resume_condition():
    handoff = build_human_step(
        reason="login_required",
        message="Complete login in the local browser.",
        action="Complete login or MFA in the browser window.",
        resume_condition="The target page is no longer a login page.",
        resume_command="python run.py harness/agent -- --goal \"...\" --handoff-on-login",
    )

    assert handoff["status"] == "needs_human_step"
    assert handoff["action"] == "Complete login or MFA in the browser window."
    assert handoff["resume_condition"] == "The target page is no longer a login page."
