"""Static checks that keep public docs aligned with callable framework entrypoints."""

import re
from urllib.parse import unquote

import mcp_server
from core.skills import ROOT


def test_documented_tool_counts_match_mcp_server():
    patterns = {
        "AGENTS.md": r"连接后可用工具（(\d+) 个）",
        "README.md": r"Available tools \((\d+)\)",
        "README.zh-CN.md": r"可用工具（(\d+) 个）",
    }
    for filename, pattern in patterns.items():
        text = (ROOT / filename).read_text(encoding="utf-8")
        match = re.search(pattern, text)
        assert match, f"{filename} should document the MCP tool count."
        assert int(match.group(1)) == len(mcp_server.ALL_TOOLS)


def test_public_agent_docs_list_every_mcp_tool():
    tool_names = {tool["name"] for tool in mcp_server.ALL_TOOLS}

    for filename in ("README.md", "README.zh-CN.md", "AGENTS.md"):
        text = (ROOT / filename).read_text(encoding="utf-8")
        missing = sorted(name for name in tool_names if f"`{name}`" not in text)
        assert not missing, f"{filename} is missing MCP tools: {missing}"


def test_harness_trace_export_is_documented():
    for filename in ("README.md", "README.zh-CN.md", "AGENTS.md"):
        text = (ROOT / filename).read_text(encoding="utf-8")
        assert "--export-trace" in text


def test_xiaohongshu_showcase_tools_are_documented():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for skill in (
        "showcase/web/xhs/user_posts",
        "showcase/web/xhs/search_posts",
        "showcase/web/xhs/post_detail",
    ):
        assert skill in readme


def test_security_policy_is_linked_from_agent_docs():
    security = (ROOT / "SECURITY.md").read_text(encoding="utf-8")
    assert "External Side Effects" in security
    assert "Prompt Injection" in security
    for filename in ("README.md", "README.zh-CN.md", "AGENTS.md"):
        text = (ROOT / filename).read_text(encoding="utf-8")
        assert "SECURITY.md" in text


def test_evals_trace_replay_and_android_smoke_are_documented():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "evals/run.py" in readme
    assert "harness/replay" in readme
    assert "showcase/mobile/android/smoke_test/smoke_test" in readme


def test_non_developer_onboarding_is_documented():
    for filename in ("README.md", "README.zh-CN.md"):
        text = (ROOT / filename).read_text(encoding="utf-8")
        assert "setup.ps1" in text
        assert "tools/setup.sh" in text
        assert "harness/doctor" in text
        assert "harness/runtime" in text
    assert "workflow-template.md" in (ROOT / "README.md").read_text(encoding="utf-8")
    assert "workflow-template.zh-CN.md" in (ROOT / "README.zh-CN.md").read_text(encoding="utf-8")


def test_first_use_guides_are_bilingual_and_linked():
    for filename in ("README.md", "README.zh-CN.md", "QUICKSTART.zh-CN.md"):
        text = (ROOT / filename).read_text(encoding="utf-8")
        assert "first-use" in text

    assert (ROOT / "docs" / "first-use.md").exists()
    assert (ROOT / "docs" / "first-use.zh-CN.md").exists()


def test_agent_bootstrap_and_supervised_run_are_documented():
    for filename in ("README.md", "README.zh-CN.md", "QUICKSTART.zh-CN.md", "AGENTS.md"):
        text = (ROOT / filename).read_text(encoding="utf-8")
        assert "agent-bootstrap" in text
        assert "harness/demo" in text
        assert "harness/supervise" in text

    assert (ROOT / "docs" / "agent-bootstrap.zh-CN.md").exists()
    assert (ROOT / "docs" / "supervised-run.zh-CN.md").exists()


def test_task_clarification_is_bilingual_and_documented():
    for filename in ("README.md", "README.zh-CN.md", "AGENTS.md"):
        text = (ROOT / filename).read_text(encoding="utf-8")
        assert "harness/clarify" in text

    assert (ROOT / "docs" / "task-clarification.md").exists()
    assert (ROOT / "docs" / "task-clarification.zh-CN.md").exists()


def test_windows_first_use_acceptance_is_repeatable():
    assert (ROOT / "tools" / "verify-first-use.ps1").exists()
    assert "verify-first-use.ps1" in (ROOT / "QUICKSTART.zh-CN.md").read_text(encoding="utf-8")


def test_guided_doctor_and_public_demo_are_bilingual_and_documented():
    for filename in ("README.md", "README.zh-CN.md", "QUICKSTART.zh-CN.md", "AGENTS.md"):
        text = (ROOT / filename).read_text(encoding="utf-8")
        assert "doctor --guided" in text
        assert "harness/public-demo" in text
    assert (ROOT / "docs" / "guided-doctor.md").exists()
    assert (ROOT / "docs" / "guided-doctor.zh-CN.md").exists()
    assert (ROOT / "docs" / "demos" / "public-lifecycle.md").exists()
    assert (ROOT / "docs" / "demos" / "public-lifecycle.zh-CN.md").exists()


def test_desktop_agent_path_does_not_imply_a_second_model_key():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_zh = (ROOT / "README.zh-CN.md").read_text(encoding="utf-8")
    agent_guide = (ROOT / "AGENTS.md").read_text(encoding="utf-8")

    assert "No separate model key is required" in readme
    assert "built-in Planner path" in readme
    assert "不需要另外配置模型 Key" in readme_zh
    assert "可选的内置 Planner 路径" in readme_zh
    assert "可选的内置 Planner 路径" in agent_guide


def test_user_templates_have_english_and_chinese_versions():
    for stem in ("agent-bootstrap", "workflow-template", "external-action-confirmation"):
        assert (ROOT / "docs" / f"{stem}.md").exists()
        assert (ROOT / "docs" / f"{stem}.zh-CN.md").exists()


def test_project_handoff_is_bilingual_and_linked_from_agent_guide():
    status_en = ROOT / "docs" / "PROJECT-STATUS.md"
    status_zh = ROOT / "docs" / "PROJECT-STATUS.zh-CN.md"
    agent_guide = (ROOT / "AGENTS.md").read_text(encoding="utf-8")

    assert status_en.exists()
    assert status_zh.exists()
    assert "PROJECT-STATUS.zh-CN.md" in agent_guide
    assert "desktop Agent" in status_en.read_text(encoding="utf-8")
    assert "桌面端 Agent" in status_zh.read_text(encoding="utf-8")


def test_active_local_markdown_links_resolve():
    broken: list[str] = []
    for path in ROOT.rglob("*.md"):
        if any(part in {".git", ".venv"} for part in path.parts):
            continue
        text = re.sub(r"<!--.*?-->", "", path.read_text(encoding="utf-8"), flags=re.DOTALL)
        for match in re.finditer(r"!?\[[^\]]*\]\(([^)]+)\)", text):
            target = match.group(1).strip().strip("<>")
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            relative = unquote(target.split("#", 1)[0])
            if relative and not (path.parent / relative).exists():
                broken.append(f"{path.relative_to(ROOT)} -> {target}")

    assert not broken, "Broken local Markdown links:\n" + "\n".join(broken)


def test_repository_docs_exclude_campaign_specific_material():
    assert not (ROOT / "docs" / "marketing").exists()


def test_runtime_evidence_outputs_are_ignored_by_git():
    gitignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
    assert "data/outputs/" in gitignore


def test_app_routes_distinguish_direct_integrations_from_desktop_fallbacks():
    text = (ROOT / "showcase" / "app" / "README.md").read_text(encoding="utf-8")
    integration = (ROOT / "showcase" / "app" / "integration" / "README.md").read_text(encoding="utf-8")

    assert "integration/" in text
    assert "desktop/" in text
    assert "视觉识别" in text
    assert "MCP Server、CLI 或 API" in integration
