"""Turn a natural-language goal into a safe, reviewable Harness task card."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from harness.handoff import build_human_step


_SIDE_EFFECTS = {
    "send": ("send", "发送", "发给", "发邮件", "邮件", "message", "短信"),
    "publish": ("publish", "发布", "发帖", "上传"),
    "approve": ("approve", "审批", "同意", "批准"),
    "pay": ("pay", "payment", "付款", "支付", "转账"),
    "delete": ("delete", "删除", "清空"),
}

_MUTATION_WORDS = ("create", "update", "modify", "write", "record", "修改", "更新", "写入", "录入", "提交", "创建")
_REMOTE_CONTEXT_WORDS = (
    "remote", "crm", "website", "account", "system", "server", "cloud", "form", "record",
    "远端", "网页", "网站", "账号", "系统", "后台", "服务器", "云端", "表单", "工单", "记录",
)


def _contains(goal: str, keywords: tuple[str, ...]) -> bool:
    lowered = goal.lower()
    return any(keyword.lower() in lowered for keyword in keywords)


def classify_task_type(goal: str) -> str:
    """Choose a conservative execution surface without calling an LLM."""
    if _contains(goal, ("iphone", "ios", "苹果手机", "iPhone")):
        return "ios"
    if _contains(goal, ("android", "adb", "安卓", "手机")):
        return "android"
    if _contains(goal, ("excel", "xlsx", "csv", "word", "docx", "ppt", "pptx", "文件", "表格数据")):
        return "data"
    if _contains(goal, ("桌面", "desktop", "本地软件", "客户端", "窗口", "app")):
        return "desktop"
    return "browser"


def detect_side_effects(goal: str) -> list[str]:
    detected = [name for name, keywords in _SIDE_EFFECTS.items() if _contains(goal, keywords)]
    if _contains(goal, _MUTATION_WORDS) and _contains(goal, _REMOTE_CONTEXT_WORDS):
        detected.append("remote_change")
    return detected


def _human_steps(task_type: str) -> list[dict[str, Any]]:
    if task_type == "android":
        return [build_human_step(
            reason="device_ready",
            message="Connect and unlock the Android device before exploration starts.",
            action="Connect one authorized Android device by USB or approved wireless ADB, then keep it unlocked.",
            resume_condition="android_devices reports the intended device as online.",
            step_id="device_ready",
        )]
    if task_type == "ios":
        return [build_human_step(
            reason="device_ready",
            message="Connect and unlock the iPhone before the assisted workflow starts.",
            action="Connect the intended iPhone, unlock it, and trust this computer if prompted.",
            resume_condition="ios_devices can identify the intended iPhone.",
            step_id="device_ready",
        )]
    if task_type == "data":
        return [build_human_step(
            reason="input_ready",
            message="Confirm the local input files before processing starts.",
            action="Place a copy of the input file in a local working folder and confirm the expected output format.",
            resume_condition="The input path and expected output are known.",
            step_id="input_ready",
        )]
    if task_type == "desktop":
        return [build_human_step(
            reason="target_context",
            message="Open the target desktop application in the state where work should begin.",
            action="Open the intended application and leave the target window visible.",
            resume_condition="The target window is visible and ready for the first read-only step.",
            step_id="target_context",
        )]
    return [build_human_step(
        reason="target_context",
        message="Open the target page in the dedicated browser before exploration starts.",
        action="Start the dedicated Chrome profile, complete any required login, and stop on the page where the task should begin.",
        resume_condition="The target page is open and no longer shows a login or MFA screen.",
        step_id="target_context",
    )]


def _next_command() -> str:
    return 'python run.py harness/agent -- --goal "<reviewed goal>" --dry-run'


def build_task_card(goal: str) -> dict[str, Any]:
    """Build a reviewable card; this function never accesses devices or the network."""
    clean_goal = goal.strip()
    if not clean_goal:
        raise ValueError("goal must not be empty")

    task_type = classify_task_type(clean_goal)
    side_effects = detect_side_effects(clean_goal)
    requires_confirmation = bool(side_effects)
    card = {
        "status": "needs_confirmation" if requires_confirmation else "ready_to_plan",
        "goal": clean_goal,
        "task_type": task_type,
        "recommended_mode": "plan_only",
        "success_criteria": "Review the plan and confirm the visible result before saving a reusable Skill.",
        "safety": {
            "detected_side_effects": side_effects,
            "requires_explicit_confirmation": requires_confirmation,
            "policy": "No external action is authorized by task clarification.",
        },
        "human_steps": _human_steps(task_type),
        "next_command": _next_command(),
    }
    if requires_confirmation:
        card["execution_requirement"] = (
            "Review the dry-run plan. A later execution that creates an external side effect requires --confirm-external."
        )
    return card


def _argv() -> list[str]:
    try:
        return sys.argv[sys.argv.index("--") + 1:]
    except ValueError:
        return sys.argv[1:]


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a safe, reviewable Harness task card.")
    parser.add_argument("--goal", required=True, help="Natural-language automation goal; this command does not execute it.")
    args = parser.parse_args(_argv())
    print(json.dumps(build_task_card(args.goal), ensure_ascii=False, indent=2))
