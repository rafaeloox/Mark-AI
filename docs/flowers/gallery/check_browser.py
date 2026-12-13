"""Run with Python Playwright and a system Chromium installation."""
import argparse
import json
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from shutil import which
from threading import Thread

from playwright.sync_api import expect, sync_playwright


def check(browser, mobile, reduced, flower):
    width, height = (390, 844) if mobile else (1280, 800)
    page = browser.new_page(viewport={"width": width, "height": height},
                            has_touch=mobile, is_mobile=mobile,
                            reduced_motion="reduce" if reduced else "no-preference")
    page.clock.install(time=1000000000000)
    page.clock.pause_at(1000000001000)
    page.goto(url + "?flower=" + flower["id"])
    stage = page.locator("#stage")
    expect(stage).to_have_attribute("data-state", "idle")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    expect(stage).to_have_accessible_name("Interact with " + flower["name"])
    page.locator("#cast").focus()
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
    if not page.locator("details").evaluate("el => el.open"):
        page.locator("summary").click()
    for state in ("thinking", "executing", "complete", "interacting", "error", "idle"):
        control = page.locator(f'button[value="{state}"]')
        control.tap() if mobile else control.click()
        expect(stage).to_have_attribute("data-state", state)
        samples = page.locator(".sample figure").evaluate_all("""
            figures => figures.map(figure => ({
                size: Number(figure.dataset.size),
                width: figure.querySelector('svg').getBoundingClientRect().width,
                caption: figure.querySelector('figcaption').textContent
            }))
        """)
        assert [sample["size"] for sample in samples] == [32, 48, 160] * 2
        label = control.inner_text()
        for sample in samples:
            assert abs(sample["width"] - sample["size"]) < 1
            assert sample["caption"] == f"{label} · {sample['size']} px"
        if reduced and state == "executing":
            joints = stage.locator("svg g:not(.eyes):not(.character)")
            assert joints.evaluate_all("nodes => nodes.some(n => getComputedStyle(n).transform !== 'none')")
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
    page.screenshot(path=f"/tmp/{flower['id']}-{width}-{reduced}.png", full_page=True)
    page.close()
    print(f"PASS {flower['name']} {width}x{height}, reduced motion={reduced}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("ids", nargs="*", choices=None, help="Optional canonical flower IDs")
    requested = set(parser.parse_args().ids)
    handler = partial(SimpleHTTPRequestHandler, directory=Path(__file__).parent)
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{server.server_port}/"
        browser = pw.chromium.launch(executable_path=which("chromium"))
        catalog = json.loads(Path(__file__).with_name("catalog.json").read_text())
        assert len({entry["id"] for entry in catalog}) == len(catalog) == 24
        page = browser.new_page()
        page.goto(url)
        assert requested <= {entry["id"] for entry in catalog}, "Unknown flower ID"
        for entry in catalog:
            if requested and entry["id"] not in requested:
                continue
            page.locator("#cast").select_option(entry["id"])
            expect(page.locator("#name")).to_have_text(entry["name"])
            if entry["review"] == "awaiting-rig":
                expect(page.locator("#viewer")).to_be_hidden()
                expect(page.locator("#rig svg")).to_have_count(0)
                continue
            for mobile, reduced in [(False, False), (True, True)]:
                check(browser, mobile, reduced, entry)
        page.close()
        browser.close()
        server.shutdown()

