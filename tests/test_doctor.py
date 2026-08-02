import pytest
import runpy
import sys

from harness import doctor


@pytest.mark.unit
def test_check_python_requires_modern_version(monkeypatch):
    class Version:
        major = 3
        minor = 10
        micro = 9

        def __ge__(self, other):
            return (self.major, self.minor, self.micro) >= other

    monkeypatch.setattr(doctor.sys, "version_info", Version())

    result = doctor.check_python()

    assert result.name == "python"
    assert not result.ok
    assert result.required


@pytest.mark.unit
def test_check_config_missing_is_required_failure(monkeypatch, tmp_path):
    monkeypatch.setattr(doctor, "ROOT", tmp_path)

    result = doctor.check_config()

    assert result.name == "config_yaml"
    assert not result.ok
    assert result.required
    assert "config.yaml.example" in result.fix


@pytest.mark.unit
def test_check_config_rejects_template_key(monkeypatch, tmp_path):
    (tmp_path / "config.yaml").write_text("llm:\n  api_key: \"<your-anthropic-api-key>\"\n", encoding="utf-8")
    monkeypatch.setattr(doctor, "ROOT", tmp_path)

    result = doctor.check_config()

    assert not result.ok
    assert "template" in result.detail


@pytest.mark.unit
def test_apply_safe_fixes_creates_missing_config(monkeypatch, tmp_path):
    (tmp_path / "config.yaml.example").write_text("llm:\n  api_key: '<your-anthropic-api-key>'\n", encoding="utf-8")
    monkeypatch.setattr(doctor, "ROOT", tmp_path)

    actions = doctor.apply_safe_fixes([doctor.check_config()])

    assert (tmp_path / "config.yaml").exists()
    assert len(actions) == 1
    assert "Add llm.api_key" in actions[0]


@pytest.mark.unit
def test_run_entrypoint_dispatches_doctor(monkeypatch):
    called = []

    monkeypatch.setattr(sys, "argv", ["run.py", "harness/doctor", "--required-only"])
    monkeypatch.setattr(doctor, "main", lambda: called.append(list(sys.argv)))
    runpy.run_path(str(doctor.ROOT / "run.py"), run_name="__main__")

    assert len(called) == 1
    assert called[0][1:] == ["--required-only"]


@pytest.mark.unit
def test_run_checks_can_skip_optional(monkeypatch):
    calls = []

    monkeypatch.setattr(doctor, "check_python", lambda: calls.append("python") or doctor.Check("python", True, "ok"))
    monkeypatch.setattr(
        doctor,
        "check_python_packages",
        lambda: calls.append("packages") or doctor.Check("python_packages", True, "ok"),
    )
    monkeypatch.setattr(doctor, "check_config", lambda: calls.append("config") or doctor.Check("config", True, "ok"))
    monkeypatch.setattr(
        doctor,
        "check_chrome",
        lambda: calls.append("chrome") or doctor.Check("chrome", False, "off", required=False),
    )
    monkeypatch.setattr(
        doctor,
        "check_android",
        lambda: calls.append("android") or doctor.Check("android", False, "off", required=False),
    )
    monkeypatch.setattr(doctor, "check_ios", lambda: calls.append("ios") or doctor.Check("ios", False, "off", required=False))

    checks = doctor.run_checks(include_optional=False)

    assert [c.name for c in checks] == ["python", "python_packages", "config", "chrome"]
    assert calls == ["python", "packages", "config", "chrome"]


@pytest.mark.unit
def test_guidance_returns_one_prioritized_agent_action_for_missing_packages():
    guidance = doctor.build_guidance([
        doctor.Check("python", True, "3.12"),
        doctor.Check("python_packages", False, "missing: playwright", "Run: pip install -r requirements.txt"),
        doctor.Check("config_yaml", False, "exists but still looks like a template", "Add a local key."),
        doctor.Check("chrome_cdp", False, "off", "Start Chrome.", required=False),
    ], target="browser")

    assert not guidance["ready"]
    assert guidance["status"] == "blocked"
    assert guidance["next_action"]["id"] == "install_python_packages"
    assert guidance["next_action"]["owner"] == "agent"
    assert "requirements.txt" in guidance["next_action"]["command"]
    assert {item["check"] for item in guidance["blocking_items"]} == {
        "python_packages", "config_yaml", "chrome_cdp",
    }


@pytest.mark.unit
def test_guidance_makes_target_browser_readiness_explicit():
    guidance = doctor.build_guidance([
        doctor.Check("python", True, "3.12"),
        doctor.Check("python_packages", True, "ok"),
        doctor.Check("config_yaml", True, "exists"),
        doctor.Check("chrome_cdp", False, "off", "Start Chrome.", required=False),
    ], target="browser")

    assert not guidance["ready"]
    assert guidance["next_action"]["id"] == "start_browser"
    assert guidance["next_action"]["owner"] == "agent"
    assert "Windows" in guidance["next_action"]["commands"]


@pytest.mark.unit
def test_guidance_ready_state_routes_agent_to_safe_task_clarification():
    guidance = doctor.build_guidance([
        doctor.Check("python", True, "3.12"),
        doctor.Check("python_packages", True, "ok"),
        doctor.Check("config_yaml", True, "exists"),
        doctor.Check("chrome_cdp", True, "ready", required=False),
    ], target="browser")

    assert guidance["ready"]
    assert guidance["status"] == "ready"
    assert guidance["next_action"]["id"] == "clarify_first_task"
    assert "harness/clarify" in guidance["next_action"]["command"]


@pytest.mark.unit
def test_guided_phone_target_overrides_required_only(monkeypatch):
    include_optional_values = []
    monkeypatch.setattr(sys, "argv", [
        "doctor.py", "--guided", "--required-only", "--target", "android", "--json",
    ])
    monkeypatch.setattr(doctor, "run_checks", lambda include_optional: (
        include_optional_values.append(include_optional)
        or [doctor.Check("android_adb", False, "offline", "Connect device.", required=False)]
    ))

    with pytest.raises(SystemExit):
        doctor.main()

    assert include_optional_values == [True]
