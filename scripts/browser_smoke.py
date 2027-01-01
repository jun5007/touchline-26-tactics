"""Browser smoke test for a local production build or explicitly supplied origin."""
import argparse
import re
import sys
import time
from urllib.parse import urlsplit
from urllib.request import urlopen
from playwright.sync_api import expect, sync_playwright

LOCAL_BASE = "http://127.0.0.1:3000"
ENGINES = ("chromium", "firefox", "webkit")


def wait_for_server(base):
    for _ in range(60):
        try:
            with urlopen(base, timeout=2) as response:
                if response.status == 200:
                    return
        except OSError:
            time.sleep(1)
    raise RuntimeError("Production server did not become ready")


def check(browser, engine, base, mobile):
    # Firefox does not implement Playwright mobile emulation. Its narrow
    # viewport still exercises responsive layout, with desktop input semantics.
    emulate_mobile = mobile and engine != "firefox"
    context = browser.new_context(
        viewport={"width": 390 if mobile else 1440, "height": 844 if mobile else 900},
        is_mobile=emulate_mobile,
        has_touch=emulate_mobile,
        device_scale_factor=1,
    )
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    try:
        response = page.goto(base)
        assert response and response.ok
        expect(page.locator("h1").first).to_be_visible()
        response = page.goto(base + "/matches")
        assert response and response.ok
        links = page.locator('a[href$="/briefing"]')
        expect(links.first).to_be_visible()
        routes = list(dict.fromkeys(links.evaluate_all("(links) => links.map(a => a.getAttribute('href'))")))
        assert routes, "No manager missions on matches page"
        completed = False
        for route in routes:
            response = page.goto(base + route)
            assert response and response.ok, f"Mission route failed: {route}"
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
            response = missing.goto(result_url)
            assert response and response.ok
            expect(missing.get_by_role("heading", name="결정을 다시 확인해 주세요")).to_be_visible()
        finally:
            fresh.close()
        response = page.goto(base + "/__touchline_smoke_missing_route__")
        assert response and response.status == 404, "Missing route must return HTTP 404"
        assert not errors, "Browser page errors: " + "; ".join(errors)
        print(f"{engine} / {'narrow viewport' if mobile else 'desktop'}: mission, decision, reload, missing-state recovery and HTTP 404 passed")
    finally:
        context.close()


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser", choices=ENGINES, action="append",
                        help="Repeat to check multiple engines (default: chromium).")
    parser.add_argument("--base-url", default=LOCAL_BASE,
                        help="HTTP(S) origin to check; defaults to the local production build.")
    args = parser.parse_args()
    try:
        origin = urlsplit(args.base_url)
        if (origin.scheme not in ("http", "https") or not origin.hostname
                or origin.username is not None or origin.password is not None
                or origin.path not in ("", "/") or origin.query or origin.fragment):
            raise ValueError("expected an HTTP(S) origin without credentials, path or query")
        _ = origin.port
    except ValueError as exc:
        parser.error(str(exc))
    args.base_url = args.base_url.rstrip("/")
    return args


def main():
    args = parse_args()
    if args.base_url == LOCAL_BASE:
        wait_for_server(args.base_url)
    failures = []
    with sync_playwright() as playwright:
        for engine in dict.fromkeys(args.browser or ("chromium",)):
            try:
                browser = getattr(playwright, engine).launch()
            except Exception as error:
                failures.append(f"{engine}: failed to launch: {error}")
                continue
            try:
                for mobile in (False, True):
                    try:
                        check(browser, engine, args.base_url, mobile)
                    except Exception as error:
                        failures.append(f"{engine} / {'narrow viewport' if mobile else 'desktop'}: {error}")
            finally:
                browser.close()
    for failure in failures:
        print(failure, file=sys.stderr)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
