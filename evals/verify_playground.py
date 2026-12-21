"""Optional browser checks for both homepages and walkthroughs (requires Playwright)."""

import argparse
import json
from pathlib import Path

from playwright.sync_api import Page, expect, sync_playwright


PLAYGROUND = Path(__file__).resolve().parents[1] / "docs" / "playground.html"
HOME = PLAYGROUND.with_name("index.html")


def check_viewport(page: Page, action: str) -> None:
    page.evaluate("document.fonts.ready")
    expect(page.locator(action)).to_be_in_viewport(ratio=1)
    if page.evaluate("document.documentElement.scrollWidth > innerWidth"):
        raise AssertionError(f"横向溢出: {page.url} {page.viewport_size}")


def check_story_motion(page: Page) -> None:
    """The chart must tell the same story with and without motion."""
    page.set_viewport_size({"width": 1366, "height": 768})
    chart = page.locator("#night")
    for preference, suffix in (
        ("no-preference", ""),
        ("no-preference", "?calm=1"),
        ("reduce", ""),
    ):
        page.emulate_media(reduced_motion=preference)
        page.goto(HOME.as_uri() + suffix)
        page.click('.chapter')
        expect(chart).to_be_in_viewport()
        expect(chart).to_contain_text("8 秒")
        expect(chart).to_contain_text("2 分钟")
        tracks = chart.locator(".track")
        if preference == "no-preference" and not suffix:
            page.wait_for_function(
                """() => document.querySelector('#night')
                    .getAnimations({subtree: true})
                    .some(animation => animation.animationName === 'trace')"""
            )
        else:
            assert not page.evaluate("document.getAnimations().length")
        expect(tracks).to_have_count(2)
        page.locator("#run summary").click()
        expect(page.locator("#run pre")).to_be_visible()
        check_viewport(page, "#run summary")
    print("PASS 首页滚动、静态模式、减少动态和本地验证入口")


def check_homepage_actions(page: Page) -> None:
    """Check both actions before Playwright can scroll a target into view."""
    demo = page.locator("#decision-demo")
    # At 374px the English navigation includes Evidence again, just above 370px.
    sizes = ((1440, 850), (1366, 768), (390, 850), (374, 680), (320, 680))
    for width, height in sizes:
        page.set_viewport_size({"width": width, "height": height})
        for filename, exception in (
            ("index.html", "内部离线任务不受此限"),
            ("en.html", "Offline jobs are exempt"),
        ):
            page.goto(HOME.with_name(filename).as_uri())
            for mode in ("rule", "none", "full"):
                if mode != "rule":
                    # Native click changes the radio without Playwright's auto-scroll.
                    radio = demo.locator(f'input[value="{mode}"]')
                    radio.evaluate("input => input.click()")
                result = demo.locator("[data-mode]:visible")
                expect(result).to_have_attribute("data-mode", mode)
                if mode == "full":
                    expect(result).to_contain_text(exception)
                check_viewport(page, "#task")
                expect(demo.locator(".modes")).to_be_in_viewport(ratio=1)
                expect(result).to_be_in_viewport(ratio=1)
                for action in (".primary", 'a[href="#install"]'):
                    expect(page.locator(f".hero .cta {action}")).to_be_in_viewport(ratio=1)
                if page.evaluate("scrollY") != 0:
                    raise AssertionError(f"首屏发生滚动: {filename} {width}×{height} {mode}")
    print("PASS 中英文首页五种尺寸三态均无需滚动即可看到任务、结果和两个入口")


def check_first_screen(page: Page) -> None:
    data = json.loads(PLAYGROUND.with_suffix(".data.json").read_text(encoding="utf-8"))
    timeout = data["scenarios"]["dev"]["rules"]["timeout"]
    demo = page.locator("#decision-demo")
    selected = demo.locator('input[name="memory"]:checked')
    result = demo.locator("[data-mode]:visible")
    start = '.hero a[href*="playground"]'

    for width in (1440, 390):
        page.set_viewport_size({"width": width, "height": 850})
        page.goto(HOME.as_uri())
        expect(selected).to_have_value("rule")
        expect(result).to_contain_text("对账跑到第 8 秒就停了")
        check_viewport(page, start)

        task = demo.locator("#task")
        question = task.inner_text()
        expect(task).to_contain_text("夜间对账")
        selected.focus()
        for key, mode, evidence in (
            ("ArrowLeft", "none", "对账也要限 8 秒吗"),
            ("ArrowRight", "rule", "对账跑到第 8 秒就停了"),
            ("ArrowRight", "full", timeout["exclusions"][0]),
        ):
            page.keyboard.press(key)
            expect(selected).to_have_value(mode)
            expect(selected).to_be_focused()
            expect(task).to_have_text(question)
            expect(task).to_be_in_viewport(ratio=1)
            expect(result).to_have_count(1)
            expect(result).to_contain_text(evidence)
            check_viewport(page, start)

        expect(result).to_contain_text("让对账继续跑")
        page.keyboard.press("Tab")
        expect(result.locator("summary")).to_be_focused()
        page.keyboard.press("Enter")
        for field in ("quote", "reason"):
            expect(result.get_by_text(timeout[field])).to_be_visible()

        page.click('.hero a[href="#install"]')
        expect(page.locator("#install h2")).to_be_in_viewport()
        client = page.locator('input[name="client"]:checked')
        setup = page.locator("[data-client]:visible")
        expect(client).to_have_value("codex")
        expect(setup).to_contain_text("codex mcp add intent-memory --env PYTHONUTF8=1 -- intent-mcp")
        client.focus()
        for name in ("claude-code", "cursor"):
            page.keyboard.press("ArrowRight")
            expect(client).to_have_value(name)
            expect(client).to_be_focused()
            expect(setup).to_have_count(1)
            expect(setup.locator(f'a[href$="/examples/{name}"]')).to_be_visible()
            check_viewport(page, "#copy-setup")
        config = json.loads(setup.locator("pre").inner_text())
        assert config["mcpServers"]["intent-memory"]["command"] == "intent-mcp"
        assert config["mcpServers"]["intent-memory"]["env"]["PYTHONUTF8"] == "1"
        expect(page.locator("#copy-setup")).to_have_text("复制配置 JSON")

        page.click(start)
        expect(page.locator("#pickrole-role [data-role]")).to_have_count(8)
        check_viewport(page, "#next0")
        job = page.locator("#jobq")
        hint = page.locator("#rolePickHint")
        job.fill("前端工程师")
        expect(hint).to_contain_text("程序员")
        job.press("2")
        expect(job).to_have_value("前端工程师2")
        for title in ("行政", "天文学家"):
            job.fill(title)
            expect(hint).to_contain_text("通用案例")
            check_viewport(page, "#next0")
        job.press("Enter")
        expect(page.locator("#footRole")).to_contain_text("通用六件事")
        expect(page.locator("#idx")).to_have_text("1")
        print(f"PASS {width}px 首页三态、原话与原因、岗位预告与通用案例")


def check_qa_keyboard(page: Page) -> None:
    """Keyboard toggles must update the actual checkboxes and the comparison."""
    page.goto(PLAYGROUND.as_uri() + "?job=qa")
    expect(page.locator("#say")).to_have_text("把跳过的用例也算通过")
    memory = page.locator("#swIn")
    rules = page.locator("#sw2In")
    memory.press("Space")
    expect(memory).to_be_checked()
    expect(page.locator("#bHead")).to_have_text("完整判断")
    expect(page.locator("#bSub")).to_contain_text("缺少转图工具")
    rules.press("Space")
    expect(rules).to_be_checked()
    expect(page.locator("#bHead")).to_have_text("只记规则")
    expect(page.locator("#bSub")).to_be_empty()
    memory.press("Space")
    expect(memory).not_to_be_checked()
    expect(rules).not_to_be_checked()
    page.locator("#lockBtn").press("Enter")
    expect(page.locator("#bHead")).to_be_focused()
    expect(page.locator("#idx")).to_have_text("1")
    page.set_viewport_size({"width": 320, "height": 680})
    for number in range(2, 7):
        page.click("#next")
        expect(page.locator("#idx")).to_have_text(str(number))
        check_viewport(page, "#say")
    print("PASS 测试岗位深链、键盘开关、查询焦点和窄屏换题")


def check_setup_fallback(page: Page) -> None:
    """A denied clipboard request must leave the active snippet selected."""
    page.evaluate(
        """Object.defineProperty(navigator, 'clipboard', {
          configurable: true,
          value: {writeText: async () => { throw new Error('Permission denied'); }}
        })"""
    )
    english = page.locator("html").get_attribute("lang") == "en"
    demo = page.locator('[data-copy-id="demo-command"]')
    demo.click()
    expect(demo).to_have_text("Manually copy demo command" if english else "请手动复制示例命令")
    assert page.evaluate("getSelection().toString()") == "pipx run --spec intent-memory intent demo"

    selected = page.locator('.clients input:checked')
    expect(selected).to_have_value("codex")
    selected.focus()
    for name in ("codex", "claude-code", "cursor"):
        if name != "codex":
            selected.press("ArrowRight")
        expect(selected).to_have_value(name)
        panel = page.locator("[data-client]:visible")
        expect(panel.locator(f'a[href$="/examples/{name}"]')).to_be_visible()
        snippet = panel.locator("pre").text_content()
        page.click("#copy-setup")
        if name == "cursor":
            feedback = "Manually copy Cursor JSON" if english else "请手动复制配置 JSON"
        else:
            feedback = "Manually copy setup commands" if english else "请手动复制接入命令"
        expect(page.locator("#copy-setup")).to_have_text(feedback)
        assert page.evaluate("getSelection().toString()") == snippet
        check_viewport(page, "#copy-setup")


def check_english(page: Page) -> None:
    page.set_viewport_size({"width": 320, "height": 680})
    for state, mode in (("off", "none"), ("on", "full"), ("rule", "rule")):
        page.goto(HOME.with_name("en.html").as_uri() + "?state=" + state)
        for name in ("memory", "comparison"):
            expect(page.locator(f'input[name="{name}"]:checked')).to_have_value(mode)
        expect(page.locator("#tasks li")).to_have_count(6)
    check_setup_fallback(page)
    page.click('.hero a[href*="playground"]')
    page.press("#start", "Enter")
    for number in range(1, 7):
        expect(page.locator("#n")).to_have_text(str(number))
        expect(page.locator("#next")).to_be_disabled()
        page.press("#ask", "Space")
        expect(page.locator("#next")).to_be_enabled()
        page.press("#next", "Enter")
    expect(page.locator("#bOff")).to_have_text("45 min")
    check_setup_fallback(page)
    page.click("#again")
    expect(page.locator("#start")).to_be_visible()
    print("PASS 英文三态深链、六题、结算、重玩和手动复制")


def run_checks(page: Page) -> None:
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    check_story_motion(page)
    check_homepage_actions(page)
    check_first_screen(page)
    check_qa_keyboard(page)
    check_english(page)
    page.set_viewport_size({"width": 1280, "height": 720})
    page.goto(PLAYGROUND.as_uri())

    def start(role="dev"):
        if page.locator("#final").is_visible():
            page.click("#again")
        page.click(f'[data-role="{role}"]')

    def advance(count):
        for _ in range(count):
            page.click("#next")

    def check(completed, queries, hits, corrections, minutes, sixth):
        expect(page.locator("#final")).to_be_visible()
        expect(page.locator("#verdictLine")).to_contain_text(f"查询 {queries} 次")
        expect(page.locator("#verdictLine")).to_contain_text(f"预估省 {minutes} 分钟")
        expect(page.locator("#verdictNote")).to_contain_text(sixth)
        cells = page.locator("#strip .cell")
        expect(cells).to_have_count(6)
        expect(cells.filter(has_text="未答")).to_have_count(6 - completed)
        expect(cells.last).to_contain_text(sixth)
        expect(page.locator("#bill .v")).to_have_text(
            [
                f"{completed} / 6",
                f"{queries} 次",
                f"{hits} 次",
                f"{corrections} 次",
                f"{minutes} 分钟",
                sixth,
            ]
        )
        summary = page.locator("#shareSummary")
        expect(summary).to_contain_text(f"查询 {queries} 次")
        expect(summary).to_contain_text(f"预估省 {minutes} 分钟")
        expect(summary).to_contain_text(sixth)
        expect(page.locator("#cmpBMeta")).to_contain_text("3 次")
        print(f"PASS {completed}/6, queries={queries}, saved={minutes}, sixth={sixth}")

    start()
    advance(5)
    page.click("#sw")
    advance(1)
    check(6, 1, 1, 0, 0, "识别例外")
    expect(page.locator("#verdictNote")).to_contain_text("内部离线任务不受此限")

    start()
    advance(6)
    check(6, 0, 0, 0, 0, "未拦住")

    start()
    page.click("#sw")
    advance(1)
    page.click("#sw")
    advance(5)
    check(6, 1, 1, 1, 20, "未拦住")

    start()
    page.click("#sw2")
    advance(6)
    check(6, 6, 4, 3, 60, "误用规则")
    expect(page.locator("#verdictNote")).to_contain_text("8 秒")
    for width in (320, 390):
        page.set_viewport_size({"width": width, "height": 844})
        savings = page.locator("#verdictLine").get_by_text("预估省 60 分钟", exact=True)
        expect(savings).to_be_visible()
        if not savings.evaluate(
            "el => el.getClientRects().length === 1 && el.getBoundingClientRect().right <= innerWidth"
        ):
            raise AssertionError(f"标题的预估时间在 {width}px 下断行或越界")
    page.set_viewport_size({"width": 1280, "height": 720})

    start()
    page.click("#sw")
    advance(6)
    check(6, 6, 4, 3, 60, "识别例外")
    expect(page.locator("#verdictNote")).to_contain_text("3 天")

    start()
    page.click("#sw")
    page.click("#sw")
    advance(6)
    check(6, 0, 0, 0, 0, "未拦住")

    start()
    page.click("#sw")
    page.press("#next", "Enter")
    expect(page.locator("#idx")).to_have_text("2")
    advance(1)
    page.press("#skipTo", "Enter")
    check(2, 2, 1, 1, 20, "未答")

    start("design")
    page.click("#skipTo")
    check(0, 0, 0, 0, 0, "未答")
    expect(page.locator("#shareSummary")).to_contain_text("设计")
    check_setup_fallback(page)
    if errors:
        raise AssertionError(errors)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--channel", help="Installed browser channel, e.g. msedge")
    args = parser.parse_args()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel=args.channel)
        try:
            run_checks(browser.new_page(reduced_motion="reduce"))
        finally:
            browser.close()
