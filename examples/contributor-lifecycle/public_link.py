"""
[自动生成] Harness 执行轨迹初稿
原始目标：Open a public example page and follow its documentation link without any external write action.

请 review 后再用于生产：桌面坐标和真实外部副作用步骤尤其需要人工确认。
"""

import asyncio
from core.artifacts import write_json_artifact
from core.browser import open_page
from core.logger import SkillLogger


async def main():
    log = SkillLogger("public_link")

    # ── Follow the public documentation link ──
    # route: browser_dom -> browser_vision_with_review, human_confirmation
    async with open_page("https://example.com") as page:
        await page.click("a[href='https://iana.org/domains/example']")
        final_url = page.url
        final_title = await page.title()
        if "iana.org" not in final_url.lower():
            raise RuntimeError(f"Expected the IANA documentation page, got: {final_url}")
    evidence_path = write_json_artifact(
        {"url": final_url, "title": final_title, "external_write": False},
        "examples/contributor_lifecycle",
    )
    print(f"Result evidence: {evidence_path}")
    log.finish({"exported_from_trace": True, "evidence": str(evidence_path)})


if __name__ == "__main__":
    asyncio.run(main())
