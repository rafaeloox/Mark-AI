"""Test the portable artifact in Chromium, blocking every subresource."""
import sys
from pathlib import Path
from shutil import which
from playwright.sync_api import expect, sync_playwright

artifact = Path(sys.argv[1]).read_text()
states = ['idle', 'thinking', 'executing', 'complete', 'interacting', 'error']
poses = ['neutral', 'curious', 'surprised', 'happy', 'focused', 'confused', 'worried']
proof_ids = {3, 10, 20}


def run(browser, touch):
    page = browser.new_page(viewport={'width':390 if touch else 1280,'height':844},
                            has_touch=touch, reduced_motion='reduce')
    def serve(route):
        assert route.request.resource_type == 'document', route.request.url
        route.fulfill(body=artifact, content_type='text/html')
    page.route('**/*', serve)
    for number in (sorted(proof_ids) if touch else range(1, 25)):
        page.goto(f'http://private.test/study.html?flower=flower-{number:02d}')
        stage = page.locator('#stage')
        expect(stage).to_be_enabled()
        selector = page.locator('#expression')
        target = page.locator('#rig svg')
        expect(selector.locator('option')).to_have_count(7)
        expect(target.locator('.expression-eye')).to_have_count(2)
        baseline = target.locator('.eyes path').evaluate_all('paths=>paths.map(p=>p.getAttribute("d"))')
        for state in states:
            page.locator(f'#controls button[value="{state}"]').click()
            expect(stage).to_have_attribute('data-state',state)
            expect(target).to_have_attribute('data-expression','neutral')
        page.locator('#controls button[value="complete"]').click()
        if number in proof_ids:
            for key in poses:
                if touch:
                    selector.tap()
                    selector.select_option(key)
                    page.keyboard.press('Escape')
                else:
                    selector.focus()
                    selector.press('Home')
                    for _ in range(poses.index(key)):
                        selector.press('ArrowDown')
                expect(target).to_have_attribute('data-expression',key)
                expect(stage).to_have_attribute('data-state','complete')
                assert target.evaluate('s=>s.getAnimations({subtree:true}).length') == 0
                for tone in ['light','dark']:
                    for size in [48,160]:
                        sample = page.locator(f'.{tone} figure[data-size="{size}"]')
                        expect(sample.locator('svg')).to_have_attribute('data-expression',key)
                        expect(sample.locator('figcaption')).to_contain_text(key.capitalize())
                        if not touch:
                            sample.locator('svg').screenshot(path=f'/tmp/expr-{number}-{key}-{tone}-{size}.png')
            selector.select_option('neutral')
            assert target.locator('.eyes path').evaluate_all('ps=>ps.map(p=>p.getAttribute("d"))') == baseline
        else:
            selector.select_option('surprised')
            expect(target).to_have_attribute('data-expression','surprised')
        page.locator('#controls button[value="error"]').click()
        page.get_by_role('button', name='Retry', exact=True).click()
        expect(stage).to_have_attribute('data-state','thinking')
    page.close()


with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=which('chromium'))
    run(browser, False)
    run(browser, True)
    browser.close()
print('PASS 24 rigs, six operational states; seven expressions on 03/10/20; two sizes and surfaces; keyboard and emulated touch.')
