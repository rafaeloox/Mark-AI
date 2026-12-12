"""Run with Python Playwright and a system Chromium installation."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from shutil import which
from threading import Thread

from playwright.sync_api import expect, sync_playwright


def check(browser, mobile, reduced):
    width, height = (390, 844) if mobile else (1280, 800)
    page = browser.new_page(viewport={"width": width, "height": height},
                            has_touch=mobile, is_mobile=mobile,
                            reduced_motion="reduce" if reduced else "no-preference")
    page.clock.install()
    page.goto(url)
    stage = page.locator("#stage")
    expect(stage).to_have_attribute("data-state", "idle")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    expect(stage).to_have_accessible_name("Interact with Lotus")
    page.keyboard.press("Tab")
    expect(stage).to_be_focused()
    assert stage.evaluate("el => el.matches(':focus-visible') && getComputedStyle(el).outlineStyle !== 'none'")
    stage.press("Enter")
    expect(stage).to_have_attribute("data-state", "interacting")
    page.clock.run_for(900)
    def event(name, expected):
        button = page.get_by_role("button", name=name, exact=True)
        if mobile:
            button.tap()
        else:
            button.focus()
            button.press("Enter")
        expect(stage).to_have_attribute("data-state", expected)
        if reduced:
            assert not stage.evaluate("(el) => el.getAnimations({subtree:true}).length")
    event("Start activity", "thinking")
    event("Continue", "executing")
    event("Simulate failure", "error")
    event("Retry", "thinking")
    event("Cancel", "idle")
    event("Start activity", "thinking")
    event("Continue", "executing")
    event("Continue", "complete")
    page.clock.run_for(1450)
    expect(stage).to_have_attribute("data-state", "idle")
    page.locator("summary").click()
    for state in ("thinking", "executing", "complete", "interacting", "error", "idle"):
        control = page.locator(f'button[value="{state}"]')
        control.tap() if mobile else control.click()
        expect(stage).to_have_attribute("data-state", state)
        for sample in page.locator(".sample figure").all():
            size = int(sample.get_attribute("data-size"))
            assert abs(sample.locator("svg").bounding_box()["width"] - size) < 1
            expect(sample.locator("figcaption")).to_have_text(f"{control.inner_text()} · {size} px")
        expect(control).to_have_attribute("aria-pressed", "true")
        if reduced:
            assert not stage.evaluate("(el) => el.getAnimations({subtree:true}).length")
    stage.focus()
    stage.press("Enter")
    expect(stage).to_have_attribute("data-state", "interacting")
    page.clock.run_for(500)
    stage.tap() if mobile else stage.press("Space")
    page.clock.run_for(500)
    expect(stage).to_have_attribute("data-state", "interacting")
    page.clock.run_for(400)
    expect(stage).to_have_attribute("data-state", "idle")
    page.locator('[value="complete"]').click()
    page.clock.run_for(1450)
    expect(stage).to_have_attribute("data-state", "idle")
    stage.click()
    page.locator('[value="error"]').click()
    page.clock.run_for(1500)
    expect(stage).to_have_attribute("data-state", "error")
    page.locator('[value="idle"]').click()
    page.screenshot(path=f"/tmp/lotus-{width}-{reduced}.png", full_page=True)
    page.close()
    print(f"PASS {width}x{height}, reduced motion={reduced}")


if __name__ == "__main__":
    handler = partial(SimpleHTTPRequestHandler, directory=Path(__file__).parent)
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{server.server_port}/"
        browser = pw.chromium.launch(executable_path=which("chromium"))
        for mobile in (False, True):
            for reduced in (False, True):
                check(browser, mobile, reduced)
        browser.close()
        server.shutdown()
