"""Time the same pointer handlers on two editor files. No pass/fail speed threshold."""
import argparse
import json
from pathlib import Path
from statistics import median

from playwright.sync_api import sync_playwright

parser = argparse.ArgumentParser()
parser.add_argument('html', nargs='*', type=Path, default=[Path(__file__).resolve().parents[1] / 'index.html'])
parser.add_argument('--chromium')
args = parser.parse_args()


def measure(page, html):
    page.set_content(html.read_text(encoding='utf-8'))
    page.wait_for_function('!!window.PixelForge')
    page.evaluate("""() => {
        const p = PixelForge.createProject(128, 128, 'Benchmark');
        for (let i=1; i<64; i++) p.frames.push({...p.frames[0], id:'frame'+i});
        PixelForge.loadProject(p);
        document.getElementById('editorCanvas').addEventListener('pointerdown', e => window.pid = e.pointerId);
    }""")
    page.locator('[data-tool=rect]').click()
    page.locator('#filledShape').check()
    page.locator('#brushSize').fill('16')
    page.locator('#roundBrush').check()
    page.locator('#mirrorX').check()
    box = page.locator('#editorCanvas').bounding_box()
    zoom = page.evaluate('PixelForge.getState().zoom')
    x, y = box['x'] + box['width']/2, box['y'] + box['height']/2
    before = page.evaluate('PixelForge.diagnostics().historyBytes')
    page.mouse.move(x - 63*zoom, y - 63*zoom)
    page.mouse.down()
    # Use the captured pointer ID. Exclude Playwright transport, GPU and frame scheduling.
    times = page.evaluate("""([x,y,z]) => {
        const canvas = document.getElementById('editorCanvas'), samples = [];
        for (let i=0; i<7; i++) {
            const event = new PointerEvent('pointermove', {
                pointerId:window.pid, clientX:x+(62+i%2)*z, clientY:y+62*z, buttons:1, cancelable:true
            });
            const start = performance.now();
            canvas.dispatchEvent(event);
            samples.push(performance.now()-start);
        }
        return samples;
    }""", [x, y, zoom])
    page.mouse.up()
    history = page.evaluate('PixelForge.diagnostics().historyBytes') - before
    assert history > 0
    return {'version': page.evaluate('PixelForge.version'), 'median_ms': round(median(times[1:]), 2),
            'samples_ms': [round(t, 2) for t in times], 'added_history_bytes': history}


with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=args.chromium)
    print(browser.version)
    for html in args.html:
        page = browser.new_page(viewport={'width': 1440, 'height': 960})
        print(json.dumps(measure(page, html)))
        page.close()
    browser.close()
