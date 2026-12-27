"""Production-build browser smoke test; no external service or real user data."""
import re
import time
from urllib.request import urlopen
from playwright.sync_api import expect, sync_playwright

BASE = "http://127.0.0.1:3000"


def wait_for_server():
    for _ in range(60):
        try:
            with urlopen(BASE, timeout=2) as response:
                if response.status == 200:
                    return
        except OSError:
            time.sleep(1)
    raise RuntimeError("Production server did not become ready")


def check(browser, mobile):
    context = browser.new_context(
        viewport={"width": 390 if mobile else 1440, "height": 844 if mobile else 900},
        is_mobile=mobile,
        has_touch=mobile,
        device_scale_factor=1,
    )
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    try:
        response = page.goto(BASE)
        assert response and response.ok
        expect(page.locator("h1").first).to_be_visible()
        response = page.goto(BASE + "/matches")
        assert response and response.ok
        links = page.locator('a[href$="/briefing"]')
        expect(links.first).to_be_visible()
        routes = list(dict.fromkeys(links.evaluate_all("(links) => links.map(a => a.getAttribute('href'))")))
        assert routes, "No manager missions on matches page"
        completed = False
        for route in routes:
            page.goto(BASE + route)
            page.locator('a[href$="/tactics"]').first.click()
            expect(page).to_have_url(re.compile(r"/tactics$"))
            expect(page.get_by_role("heading", name="필드에서 OUT 선수를 선택")).to_be_visible()
            finish = page.get_by_role("button", name=re.compile("선수와 역할을 선택하세요|결정 확정|가능한 교체가 없습니다"))
            expect(finish).to_be_disabled()
            if "가능한 교체가 없습니다" in finish.inner_text():
                continue
            page.get_by_role("button", name=re.compile("교체할 선수로 선택")).first.click()
            bench = page.get_by_role("button", name=re.compile("투입 선수로 클릭 선택"))
            for i in range(bench.count()):
                bench.nth(i).click()
                roles = page.locator('label:has(input[name="role"])')
                if roles.count():
                    roles.first.click()
                    expect(finish).to_be_enabled()
                    finish.click()
                    expect(page).to_have_url(re.compile(r"/result$"))
                    expect(page.locator("#breakdown-title")).to_be_visible()
                    page.reload()
                    expect(page.locator("#breakdown-title")).to_be_visible()
                    completed = True
                    break
            if completed:
                break
        assert completed, "No playable substitution completed"
        result_url = page.url
        fresh = browser.new_context()
        try:
            missing = fresh.new_page()
            missing.goto(result_url)
            expect(missing.get_by_role("heading", name="결정을 다시 확인해 주세요")).to_be_visible()
        finally:
            fresh.close()
        assert not errors, "Browser page errors: " + "; ".join(errors)
        print(f"{'mobile viewport' if mobile else 'desktop'}: mission, decision, reload and missing-state recovery passed")
    finally:
        context.close()


if __name__ == "__main__":
    wait_for_server()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            check(browser, mobile=False)
            check(browser, mobile=True)
        finally:
            browser.close()
