"""Real-origin recovery tests. Run python tests/recovery.py [--chromium PATH]."""
import argparse
import http.server
from pathlib import Path
import threading
import unittest

from playwright.sync_api import sync_playwright


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(Path(__file__).resolve().parents[1]), **kwargs)

    def log_message(self, *args):
        pass


# Use a real IndexedDB transaction for both fixtures and observations.
RECORD = """async change => {
  const request = indexedDB.open('pixel-forge-studio', 1);
  const db = await new Promise((ok, fail) => {
    request.onsuccess = () => ok(request.result);
    request.onerror = () => fail(request.error);
  });
  const result = await new Promise((ok, fail) => {
    const tx = db.transaction('projects', change ? 'readwrite' : 'readonly');
    const store = tx.objectStore('projects');
    if (change) store.put(change, 'autosave');
    const read = store.get('autosave');
    tx.oncomplete = () => ok(read.result);
    tx.onabort = () => fail(tx.error);
  });
  db.close();
  return result;
}"""

# Delay delivery of a real database connection to force the startup race.
DELAY_OPEN = """{
  const open = indexedDB.open.bind(indexedDB);
  indexedDB.open = (...args) => {
    const request = open(...args);
    request.addEventListener('success', event => {
      event.stopImmediatePropagation();
      window.notifyBlocked = () => request.onblocked();
      window.releaseOpen = () => request.onsuccess(event);
    }, {once: true});
    return request;
  };
}"""


class Recovery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        cls.addClassCleanup(server.server_close)
        cls.addClassCleanup(server.shutdown)
        cls.url = f'http://127.0.0.1:{server.server_port}/index.html'
        pw = sync_playwright().start()
        cls.addClassCleanup(pw.stop)
        cls.browser = pw.chromium.launch(
            executable_path=args.chromium if Path(args.chromium).exists() else None
        )
        cls.addClassCleanup(cls.browser.close)
        print('Chromium', cls.browser.version, flush=True)

    def setUp(self):
        self.context = self.browser.new_context()
        self.context.set_default_timeout(6000)
        self.addCleanup(self.context.close)
        self.errors = []

    def tearDown(self):
        self.assertEqual(self.errors, [])

    def tab(self, init=None, ready=True):
        page = self.context.new_page()
        page.on('pageerror', lambda error: self.errors.append(str(error)))
        if init:
            page.add_init_script(init)
        page.goto(self.url)
        if ready:
            page.wait_for_function('PixelForge.getState().storageReady')
        return page

    def edit(self, page, name):
        page.evaluate('name => PixelForge.loadProject(PixelForge.createProject(7, 9, name))', name)

    def test_idle_tab_and_navigation_do_not_replace_newer_edits(self):
        first, stale = self.tab(), self.tab()
        self.edit(first, 'Newer')
        first.wait_for_function("document.querySelector('#saveState').textContent === 'Recovery saved'")
        stale.evaluate("window.dispatchEvent(new Event('pagehide'))")
        self.assertTrue(stale.evaluate('PixelForge.saveLocal()'))
        self.assertEqual(first.evaluate(RECORD, None)['project']['name'], 'Newer')
        self.assertEqual(self.tab().evaluate('PixelForge.getProject().name'), 'Newer')

    def test_stale_writer_can_cancel_download_open_and_undo(self):
        first, stale = self.tab(), self.tab()
        self.edit(first, 'Winner')
        self.assertTrue(first.evaluate('PixelForge.saveLocal()'))
        self.edit(stale, 'Other')
        self.assertFalse(stale.evaluate('PixelForge.saveLocal()'))
        stale.set_viewport_size({'width': 320, 'height': 640})
        stale.locator('#recoveryAction').click()
        stale.keyboard.press('Escape')
        stale.locator('#recoveryAction').click()
        with stale.expect_download() as download:
            stale.locator('#downloadTab').click()
        self.assertEqual(download.value.suggested_filename, 'Other.spriteforge.json')
        stale.locator('#modalSubmit').click()
        self.assertEqual(stale.evaluate('PixelForge.getProject().name'), 'Winner')
        self.assertEqual(first.evaluate(RECORD, None)['project']['name'], 'Winner')
        stale.locator('#undoBtn').evaluate('(button) => button.click()')
        self.assertEqual(stale.evaluate('PixelForge.getProject().name'), 'Other')

    def test_replace_rechecks_version_at_confirmation(self):
        first, stale = self.tab(), self.tab()
        self.edit(first, 'First')
        self.assertTrue(first.evaluate('PixelForge.saveLocal()'))
        self.edit(stale, 'Second')
        self.assertFalse(stale.evaluate('PixelForge.saveLocal()'))
        stale.locator('#recoveryAction').click()
        stale.locator('#replaceRecovery').click()
        self.edit(first, 'Third')
        self.assertTrue(first.evaluate('PixelForge.saveLocal()'))
        stale.locator('#modalSubmit').click()
        self.assertFalse(stale.evaluate('PixelForge.saveLocal()'))
        self.assertEqual(first.evaluate(RECORD, None)['project']['name'], 'Third')
        stale.locator('#recoveryAction').click()
        self.assertIn('Third', stale.locator('#modalBody').inner_text())
        stale.locator('#replaceRecovery').click()
        stale.locator('#modalSubmit').click()
        self.assertTrue(stale.evaluate('PixelForge.saveLocal()'))
        self.assertEqual(first.evaluate(RECORD, None)['project']['name'], 'Second')

    def test_legacy_record_clamps_frame_and_survives_startup_stroke(self):
        seed = self.tab()
        project = seed.evaluate("PixelForge.createProject(5, 6, 'Saved')")
        project['frames'].append({**project['frames'][0], 'id': 'second'})
        legacy = {'project': project, 'frame': 0.25, 'layer': 'missing', 'savedAt': 123}
        seed.evaluate(RECORD, legacy)
        restored = self.tab()
        self.assertEqual(restored.evaluate('PixelForge.getProject()'), project)
        self.assertEqual(restored.evaluate('PixelForge.getState().activeFrame'), 0)
        page = self.tab(DELAY_OPEN, ready=False)
        page.wait_for_function('!!window.releaseOpen')
        rect = page.locator('#editorCanvas').bounding_box()
        page.mouse.move(rect['x'] + rect['width']/2, rect['y'] + rect['height']/2)
        page.mouse.down()
        during = page.evaluate('PixelForge.getProject()')
        page.evaluate('releaseOpen()')
        page.wait_for_function('PixelForge.getState().storageReady')
        page.mouse.up()
        self.assertEqual(page.evaluate('PixelForge.getProject()'), during)
        self.assertTrue(page.locator('#recoveryAction').is_visible())
        self.assertFalse(page.evaluate('PixelForge.saveLocal()'))
        self.assertEqual(seed.evaluate(RECORD, None), legacy)

    def test_hidden_tab_rolls_back_preview_before_flush(self):
        page = self.tab()
        self.edit(page, 'Committed')
        before = page.evaluate('PixelForge.getProject()')
        rect = page.locator('#editorCanvas').bounding_box()
        page.mouse.move(rect['x'] + rect['width']/2, rect['y'] + rect['height']/2)
        page.mouse.down()
        self.assertNotEqual(page.evaluate('PixelForge.getProject()'), before)
        page.evaluate("window.dispatchEvent(new Event('pagehide'))")
        page.mouse.up()
        self.assertTrue(page.evaluate('PixelForge.saveLocal()'))
        self.assertEqual(self.tab().evaluate('PixelForge.getProject()'), before)

    def test_aborted_write_can_retry_without_mutating_previous_copy(self):
        page = self.tab()
        self.edit(page, 'Previous')
        self.assertTrue(page.evaluate('PixelForge.saveLocal()'))
        page.evaluate("""() => {
          const put = IDBObjectStore.prototype.put;
          IDBObjectStore.prototype.put = function(...args) {
            IDBObjectStore.prototype.put = put;
            const result = put.apply(this, args);
            this.transaction.abort();
            return result;
          };
        }""")
        self.edit(page, 'Next')
        self.assertFalse(page.evaluate('PixelForge.saveLocal()'))
        self.assertEqual(page.evaluate(RECORD, None)['project']['name'], 'Previous')
        page.get_by_role('button', name='Retry recovery').click()
        self.assertTrue(page.evaluate('PixelForge.saveLocal()'))
        self.assertEqual(self.tab().evaluate('PixelForge.getProject().name'), 'Next')

    def test_invalid_record_is_preserved_and_disk_save_still_works(self):
        seed = self.tab()
        bad = {'project': {'format': 'unknown'}, 'savedAt': 123}
        seed.evaluate(RECORD, bad)
        page = self.tab(ready=False)
        page.locator('#recoveryAction').wait_for()
        self.edit(page, 'Local only')
        self.assertFalse(page.evaluate('PixelForge.saveLocal()'))
        self.assertEqual(seed.evaluate(RECORD, None), bad)
        with page.expect_download() as download:
            page.locator('#recoveryAction').click()
        self.assertEqual(download.value.suggested_filename, 'Local-only.spriteforge.json')

    def test_blocked_open_can_resume_without_replacing_a_slider_edit(self):
        seed = self.tab()
        self.edit(seed, 'Earlier project')
        self.assertTrue(seed.evaluate('PixelForge.saveLocal()'))
        page = self.tab(DELAY_OPEN, ready=False)
        page.wait_for_function('!!window.releaseOpen')
        # Simulate the blocked notification without changing the database schema.
        page.evaluate('notifyBlocked()')
        self.assertIn('blocked', page.locator('#recoveryAction').inner_text())
        page.locator('#layerOpacity').evaluate("""input => {
          input.value = 25;
          input.dispatchEvent(new Event('input'));
        }""")
        during = page.evaluate('PixelForge.getProject()')
        page.evaluate('releaseOpen()')
        page.wait_for_function('PixelForge.getState().storageReady')
        page.evaluate("window.dispatchEvent(new Event('blur'))")
        self.assertEqual(page.evaluate('PixelForge.getProject()'), during)
        self.assertGreater(page.evaluate('PixelForge.getState().undo'), 0)
        self.assertFalse(page.evaluate('PixelForge.saveLocal()'))
        self.assertEqual(seed.evaluate(RECORD, None)['project']['name'], 'Earlier project')

    def test_storage_denied_still_allows_editing(self):
        page = self.tab("""Object.defineProperty(window, 'indexedDB', {get() {
          throw new DOMException('Denied', 'SecurityError');
        }});""", ready=False)
        page.locator('#recoveryAction').wait_for()
        self.edit(page, 'Offline')
        self.assertFalse(page.evaluate('PixelForge.saveLocal()'))
        self.assertEqual(page.evaluate('PixelForge.getProject().name'), 'Offline')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--chromium', default='/usr/bin/chromium')
    args, remaining = parser.parse_known_args()
    unittest.main(argv=[__file__, *remaining], verbosity=2)
