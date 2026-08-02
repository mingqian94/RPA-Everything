"""Environment doctor for first-time RPA-Everything users."""

from __future__ import annotations

import argparse
import importlib.util
import json
import shutil
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

ROOT = Path(__file__).parent.parent
_TARGET_CHECK = {
    "browser": "chrome_cdp",
    "android": "android_adb",
    "ios": "ios_pymobiledevice3",
}


@dataclass
class Check:
    name: str
    ok: bool
    detail: str
    fix: str = ""
    required: bool = True


def _argv() -> list[str]:
    try:
        sep = sys.argv.index("--")
        return sys.argv[sep + 1:]
    except ValueError:
        return sys.argv[1:]


def _has_module(name: str) -> bool:
    return importlib.util.find_spec(name) is not None


def check_python() -> Check:
    version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    ok = sys.version_info >= (3, 11)
    return Check(
        "python",
        ok,
        version,
        "Install Python 3.11+ and rerun tools/setup.ps1 or tools/setup.sh.",
    )


def check_python_packages() -> Check:
    modules = {
        "playwright": "playwright",
        "anthropic": "anthropic",
        "mcp": "mcp",
        "yaml": "pyyaml",
        "requests": "requests",
    }
    missing = [label for module, label in modules.items() if not _has_module(module)]
    return Check(
        "python_packages",
        not missing,
        "ok" if not missing else "missing: " + ", ".join(missing),
        "Run: pip install -r requirements.txt",
    )


def check_config() -> Check:
    config = ROOT / "config.yaml"
    if not config.exists():
        return Check(
            "config_yaml",
            False,
            "config.yaml not found",
            "Optional: copy config.yaml.example to config.yaml for the built-in planner or vision fallback.",
            required=False,
        )
    text = config.read_text(encoding="utf-8", errors="replace")
    placeholder = "<your-anthropic-api-key>" in text
    has_key_hint = "api_key:" in text
    ok = has_key_hint and not placeholder
    return Check(
        "config_yaml",
        ok,
        "exists" if ok else "exists but still looks like a template",
        "Optional: configure a local model key only for the built-in planner or vision fallback.",
        required=False,
    )


def check_chrome(cdp_url: str = "http://127.0.0.1:9222/json/version") -> Check:
    try:
        with urllib.request.urlopen(cdp_url, timeout=2) as resp:
            body = resp.read().decode("utf-8", "replace")
        ok = '"Browser"' in body or "Chrome" in body
        return Check(
            "chrome_cdp",
            ok,
            "ready at 127.0.0.1:9222" if ok else "port responded but did not look like Chrome DevTools",
            "Run tools\\start_chrome.bat on Windows or sh tools/start_chrome.sh on macOS.",
        )
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        return Check(
            "chrome_cdp",
            False,
            str(e),
            "Run tools\\start_chrome.bat on Windows or sh tools/start_chrome.sh on macOS.",
            required=False,
        )


def check_android() -> Check:
    try:
        from core.android import list_devices

        devices = list_devices(include_offline=True)
        online = [d for d in devices if d.state == "device"]
        if online:
            return Check("android_adb", True, f"{len(online)} online device(s)", required=False)
        if devices:
            return Check("android_adb", False, "adb sees devices but none are online", "Authorize USB debugging.", False)
        return Check("android_adb", False, "no adb devices", "Connect a phone or skip Android tasks.", False)
    except Exception as e:
        return Check("android_adb", False, str(e), "Install platform-tools or set android.adb_path in config.yaml.", False)


def check_ios() -> Check:
    if not _has_module("pymobiledevice3"):
        return Check("ios_pymobiledevice3", False, "not installed", "pip install pymobiledevice3", False)
    try:
        from core.ios import list_devices

        devices = list_devices(include_wifi=False)
        if devices:
            return Check("ios_pymobiledevice3", True, f"{len(devices)} USB iPhone(s)", required=False)
        return Check("ios_pymobiledevice3", False, "installed but no USB iPhone found", "Connect and trust an iPhone.", False)
    except Exception as e:
        return Check("ios_pymobiledevice3", False, str(e), "Check Apple Mobile Device Support and trust prompt.", False)


def run_checks(include_optional: bool = True) -> list[Check]:
    checks = [check_python(), check_python_packages(), check_config(), check_chrome()]
    if include_optional:
        checks.extend([check_android(), check_ios()])
    return checks


def _action_for_check(check: Check) -> dict[str, Any]:
    """Return one concrete next action without embedding user secrets."""
    if check.name == "python":
        return {
            "id": "install_python",
            "check": check.name,
            "owner": "user",
            "action": "Install Python 3.11 or newer, then reopen the terminal.",
            "command": "",
            "completion": "python --version reports 3.11 or newer.",
        }
    if check.name == "python_packages":
        return {
            "id": "install_python_packages",
            "check": check.name,
            "owner": "agent",
            "action": "Install the repository dependencies in the active Python environment.",
            "command": "python -m pip install -r requirements.txt",
            "completion": "The python_packages check reports OK.",
        }
    if check.name == "config_yaml" and "not found" in check.detail:
        return {
            "id": "create_config_template",
            "check": check.name,
            "owner": "agent",
            "action": "Create the local config template without adding a key.",
            "command": "python run.py harness/doctor --fix --required-only",
            "completion": "config.yaml exists locally and remains excluded from Git.",
        }
    if check.name == "config_yaml":
        return {
            "id": "configure_model_key",
            "check": check.name,
            "owner": "user",
            "action": "Set llm.api_key and llm.model in local config.yaml. Do not paste the key into chat or commit it.",
            "command": "",
            "completion": "The config_yaml check reports OK without exposing the key.",
        }
    if check.name == "chrome_cdp":
        command = "tools\\start_chrome.bat" if sys.platform == "win32" else "sh tools/start_chrome.sh"
        return {
            "id": "start_browser",
            "check": check.name,
            "owner": "agent",
            "action": "Start the dedicated Chrome profile and wait for the DevTools endpoint.",
            "command": command,
            "commands": {
                "Windows": "tools\\start_chrome.bat",
                "macOS": "sh tools/start_chrome.sh",
            },
            "completion": "http://127.0.0.1:9222/json/version responds with Chrome metadata.",
        }
    if check.name == "android_adb":
        return {
            "id": "connect_android",
            "check": check.name,
            "owner": "user",
            "action": "Connect, unlock, and authorize the intended Android device.",
            "command": "python run.py showcase/mobile/android/adb_basics/adb_basics -- --devices",
            "completion": "Exactly the intended device is listed as online.",
        }
    if check.name == "ios_pymobiledevice3":
        return {
            "id": "prepare_iphone",
            "check": check.name,
            "owner": "user",
            "action": "Install the helper if needed, then connect, unlock, and trust the intended iPhone.",
            "command": "python run.py showcase/mobile/ios/iphone_assist/iphone_assist -- --devices",
            "completion": "The intended USB iPhone is detected.",
        }
    return {
        "id": f"fix_{check.name}",
        "check": check.name,
        "owner": "user",
        "action": check.fix or f"Resolve the {check.name} check.",
        "command": "",
        "completion": f"The {check.name} check reports OK.",
    }


def build_guidance(checks: list[Check], target: str = "auto", require_llm: bool = False) -> dict[str, Any]:
    """Prioritize environment work for an Agent or a non-technical user."""
    if target not in {"auto", "browser", "desktop", "android", "ios", "local"}:
        raise ValueError(f"Unsupported target: {target}")

    target_check = _TARGET_CHECK.get(target)
    blocking = [
        check for check in checks
        if not check.ok and (
            (check.required and check.name != "config_yaml")
            or check.name == target_check
            or (require_llm and check.name == "config_yaml")
        )
    ]
    warnings = [
        check for check in checks
        if not check.ok and check not in blocking
    ]
    actions = [_action_for_check(check) for check in blocking]

    if actions:
        next_action = actions[0]
        status = "blocked"
        summary = f"{len(blocking)} blocking check(s) remain for target '{target}'."
    else:
        next_action = {
            "id": "clarify_first_task",
            "check": "ready",
            "owner": "agent",
            "action": "Turn the user's first workflow into a read-only task card before planning execution.",
            "command": 'python run.py harness/clarify -- --goal "<user workflow>"',
            "completion": "The task card names the target, human preparation step, and external-action boundary.",
        }
        status = "ready"
        summary = f"Environment is ready for target '{target}'."

    return {
        "version": 1,
        "target": target,
        "require_llm": require_llm,
        "status": status,
        "ready": not blocking,
        "summary": summary,
        "blocking_items": [
            {"check": check.name, "detail": check.detail, "fix": check.fix}
            for check in blocking
        ],
        "warnings": [
            {"check": check.name, "detail": check.detail, "fix": check.fix}
            for check in warnings
        ],
        "next_action": next_action,
        "actions": actions,
    }


def apply_safe_fixes(checks: list[Check]) -> list[str]:
    """Apply deterministic local fixes that never require user secrets."""
    actions: list[str] = []
    names = {check.name: check for check in checks}
    config_check = names.get("config_yaml")
    config = ROOT / "config.yaml"
    example = ROOT / "config.yaml.example"

    if config_check and not config_check.ok and not config.exists():
        if example.exists():
            shutil.copyfile(example, config)
            actions.append(
                "Created config.yaml from config.yaml.example. Model settings are optional and only needed for the built-in planner/vision."
            )
        else:
            actions.append("Could not create config.yaml: config.yaml.example is missing.")
    return actions


def _print_human(checks: list[Check], guidance: dict[str, Any] | None = None) -> None:
    required_failed = [c for c in checks if c.required and not c.ok]
    optional_failed = [c for c in checks if not c.required and not c.ok]

    print("RPA-Everything doctor\n")
    for check in checks:
        status = "OK" if check.ok else ("WARN" if not check.required else "FAIL")
        print(f"[{status}] {check.name}: {check.detail}")
        if not check.ok and check.fix:
            print(f"      fix: {check.fix}")

    print("\nNext step:")
    if guidance:
        action = guidance["next_action"]
        print(f"  Owner: {action['owner']}")
        print(f"  Action: {action['action']}")
        if action.get("command"):
            print(f"  Command: {action['command']}")
        print(f"  Done when: {action['completion']}")
    elif required_failed:
        print("  Fix the FAIL items above, then rerun: python run.py harness/doctor")
    else:
        config_ready = any(c.name == "config_yaml" and c.ok for c in checks)
        if config_ready:
            print('  Use the optional built-in Planner to draft a first Skill:')
            print('  python run.py harness/agent -- --goal "Open the target system and do X" --dry-run')
            print('  python run.py harness/agent -- --goal "Open the target system and do X" --export skills/my_workflow.py')
        else:
            print("  Ask your desktop Agent to read AGENTS.md, then clarify the workflow:")
            print('  python run.py harness/clarify -- --goal "Describe the user workflow"')
    if optional_failed:
        print("\nOptional capabilities can stay WARN until you need that device type.")


def main():
    parser = argparse.ArgumentParser(description="Check whether RPA-Everything is ready to use.")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON.")
    parser.add_argument("--required-only", action="store_true", help="Skip Android/iPhone optional checks.")
    parser.add_argument("--guided", action="store_true", help="Return one prioritized next action for a user or Agent.")
    parser.add_argument(
        "--require-llm",
        action="store_true",
        help="Treat local model configuration as required for the built-in planner or vision fallback.",
    )
    parser.add_argument(
        "--target",
        choices=("auto", "browser", "desktop", "android", "ios", "local"),
        default="auto",
        help="Treat the selected task surface as required when building guided next actions.",
    )
    parser.add_argument(
        "--fix",
        action="store_true",
        help="Apply safe local fixes only; never fills secrets or executes external actions.",
    )
    args = parser.parse_args(_argv())

    include_optional = not args.required_only or args.target in {"android", "ios"}
    checks = run_checks(include_optional=include_optional)
    actions: list[str] = []
    if args.fix:
        actions = apply_safe_fixes(checks)
        if actions:
            checks = run_checks(include_optional=include_optional)
    if args.require_llm:
        checks = [
            replace(check, required=True) if check.name == "config_yaml" else check
            for check in checks
        ]
    guidance = build_guidance(checks, target=args.target, require_llm=args.require_llm) if args.guided else None
    if args.json:
        payload: object
        if guidance:
            payload = {
                **guidance,
                "checks": [c.__dict__ for c in checks],
            }
            if args.fix:
                payload["fixes"] = actions
        else:
            payload = [c.__dict__ for c in checks]
        if args.fix and not guidance:
            payload = {"checks": payload, "fixes": actions}
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        if actions:
            print("Applied safe fixes:")
            for action in actions:
                print(f"  - {action}")
            print()
        _print_human(checks, guidance=guidance)

    if guidance and not guidance["ready"]:
        raise SystemExit(1)
    if not guidance and any(c.required and not c.ok for c in checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
