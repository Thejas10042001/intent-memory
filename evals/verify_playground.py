"""Optional interaction checks for the generated Chinese demo (requires Playwright)."""

import argparse
from pathlib import Path

from playwright.sync_api import Page, expect, sync_playwright


PLAYGROUND = Path(__file__).resolve().parents[1] / "docs" / "playground.html"


def run_checks(page: Page) -> None:
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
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
