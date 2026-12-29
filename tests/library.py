"""Browser library transactions. Run python tests/library.py [--chromium PATH] [--url URL]."""
import argparse
import http.server
import json
from pathlib import Path
import threading
import unittest

from playwright.sync_api import expect, sync_playwright


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(Path(__file__).resolve().parents[1]), **kwargs)

    def log_message(self, *args):
        pass


class Library(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        cls.addClassCleanup(server.server_close)
        cls.addClassCleanup(server.shutdown)
        cls.url = args.url or f'http://127.0.0.1:{server.server_port}/index.html'
        pw = sync_playwright().start()
        cls.addClassCleanup(pw.stop)
        # Navigation and IndexedDB startup can take longer on a busy Windows host.
        expect.set_options(timeout=30000)
        cls.browser = pw.chromium.launch(executable_path=args.chromium)
        cls.addClassCleanup(cls.browser.close)
        print('Chromium', cls.browser.version, flush=True)

    def setUp(self):
        self.context = self.browser.new_context()
        self.context.set_default_navigation_timeout(60000)
        self.context.set_default_timeout(30000)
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

    def library(self, page):
        page.locator('#libraryBtn').click()
        page.locator('#libraryRows').wait_for()

    def save_as(self, page, name):
        page.locator('#libraryName').fill(name)
        page.locator('#librarySave').click()
        expect(page.locator('#libraryNotice')).to_contain_text('Saved')
        expect(page.locator('.lib-item strong').first).to_have_text(name)

    def update(self, page):
        page.locator('[data-action=save]').first.click()
        page.locator('#libraryConfirm').click()
        expect(page.locator('#libraryNotice')).to_contain_text('Saved')

    def test_round_trip_search_order_and_undo(self):
        page = self.tab()
        page.evaluate("""() => {
          const p = PixelForge.getProject();
          const id = p.layers[1].id;
          p.frames[2].cels[id] = p.frames[0].cels[id];
          p.links = [{layer:id, frames:[p.frames[0].id, p.frames[2].id]}];
          p.clips = [{name: 'Idle', from: 0, to: 2}];
          PixelForge.loadProject(p);
        }""")
        original = page.evaluate('PixelForge.getProject()')
        self.library(page)
        with page.expect_download() as downloaded:
            page.locator('#libraryBackup').click()
        self.assertEqual(json.loads(downloaded.value.path().read_bytes()), original)
        name = 'Idle <b> & "blue"'
        self.save_as(page, name)
        self.save_as(page, 'Second')
        self.assertEqual(page.locator('.lib-item strong').all_text_contents(), ['Second', name])
        self.assertEqual(page.locator('.lib-item strong b').count(), 0)
        page.locator('#librarySearch').fill('IDLE')
        expect(page.locator('.lib-item')).to_have_count(1)
        page.locator('.lib-item img').evaluate('img => img.decode()')
        self.assertEqual(page.locator('.lib-item img').evaluate('img => img.naturalWidth'), 48)
        page.locator('#modalCancel').click()
        self.assertEqual(page.evaluate('PixelForge.getProject()'), original)
        self.edit(page, 'Other')
        before = page.evaluate('PixelForge.getProject()')
        self.library(page)
        page.locator('[data-action=open]').last.click()
        expect(page.locator('#modal')).to_be_hidden()
        self.assertEqual(page.evaluate('PixelForge.getProject()'), {**original, 'name': name})
        page.keyboard.press('Control+z')
        self.assertEqual(page.evaluate('PixelForge.getProject()'), before)

    def test_update_retains_latest_five_and_opening_older_is_read_only(self):
        page = self.tab()
        self.library(page)
        self.save_as(page, 'Hero')
        page.locator('[data-action=save]').click()
        page.locator('#libraryCancel').click()
        for version in range(2, 7):
            page.locator('#modalCancel').click()
            page.evaluate("n => PixelForge.loadProject(PixelForge.createProject(n, 6, 'Other'))", version)
            self.library(page)
            self.update(page)
        page.locator('[data-action=details]').click()
        expect(page.locator('.lib-version')).to_have_count(5)
        expect(page.locator('.lib-version').last).to_contain_text('v2')
        page.get_by_role('button', name='Open version 2').click()
        expect(page.locator('#modal')).to_be_hidden()
        self.assertEqual(page.evaluate('PixelForge.getProject().width'), 2)
        self.library(page)
        page.locator('[data-action=open]').click()
        expect(page.locator('#modal')).to_be_hidden()
        self.assertEqual(page.evaluate('PixelForge.getProject().width'), 6)

    def test_rename_trash_restore_conflict_and_delete(self):
        page = self.tab()
        self.library(page)
        self.save_as(page, 'Before')
        page.locator('[data-action=details]').click()
        page.locator('#libraryName').fill('After')
        page.locator('#librarySave').click()
        expect(page.locator('.lib-item strong')).to_have_text('After')
        page.locator('[data-action=details]').click()
        page.locator('#libraryRemove').click()
        expect(page.locator('#libraryTrash')).to_contain_text('1')
        self.save_as(page, 'After')
        page.locator('#libraryTrash').click()
        page.locator('[data-action=restore]').click()
        expect(page.locator('.lib-item strong').first).to_have_text('After (2)')
        page.locator('[data-action=details]').first.click()
        page.locator('#libraryRemove').click()
        page.locator('#libraryTrash').click()
        page.locator('[data-action=erase]').click()
        page.locator('#libraryCancel').click()
        expect(page.locator('.lib-item strong')).to_have_text('After (2)')
        page.locator('[data-action=erase]').click()
        page.locator('#libraryConfirm').click()
        expect(page.locator('#libraryRows')).to_have_text('Trash is empty.')
        page.locator('#libraryTrash').click()
        expect(page.locator('.lib-item strong')).to_have_text('After')

    def test_stale_tab_cannot_overwrite_and_duplicate_titles_are_safe(self):
        first, stale = self.tab(), self.tab()
        self.library(first)
        self.save_as(first, 'Runner')
        self.library(stale)
        stale.locator('[data-action=save]').click()
        self.update(first)
        stale.locator('#libraryConfirm').click()
        expect(stale.locator('#libraryNotice')).to_contain_text('another tab')
        stale.locator('#libraryName').fill('runner')
        stale.locator('#librarySave').click()
        expect(stale.locator('#libraryNotice')).to_contain_text('already used')
        stale.locator('[data-action=details]').click()
        expect(stale.locator('.lib-version')).to_have_count(2)

    def test_aborted_update_preserves_catalogue_and_copy(self):
        page = self.tab()
        self.library(page)
        original = page.evaluate('PixelForge.getProject()')
        self.save_as(page, 'Intact')
        page.locator('#modalCancel').click()
        self.edit(page, 'Changed')
        self.library(page)
        page.evaluate("""() => {
          const put = IDBObjectStore.prototype.put;
          IDBObjectStore.prototype.put = function(value, key) {
            const result = put.call(this, value, key);
            if (String(key).startsWith('library:v1:item:')) {
              IDBObjectStore.prototype.put = put;
              this.transaction.abort();
            }
            return result;
          };
        }""")
        page.locator('[data-action=save]').click()
        page.locator('#libraryConfirm').click()
        expect(page.locator('#libraryNotice')).to_contain_text('Storage')
        page.locator('#modalCancel').click()
        self.library(page)
        page.locator('[data-action=details]').click()
        expect(page.locator('.lib-version')).to_have_count(1)
        page.get_by_role('button', name='Open version 1').click()
        expect(page.locator('#modal')).to_be_hidden()
        self.assertEqual(page.evaluate('PixelForge.getProject()'), {**original, 'name': 'Intact'})

    def test_storage_denied_offers_disk_save(self):
        page = self.tab("""Object.defineProperty(window, 'indexedDB', {get() {
          throw new DOMException('Denied', 'SecurityError');
        }});""", ready=False)
        page.locator('#libraryBtn').click()
        page.locator('#libraryRetry').click()
        expect(page.locator('#libraryNotice')).to_contain_text('unavailable')
        with page.expect_download() as download:
            page.locator('#libraryDownload').click()
        self.assertTrue(download.value.suggested_filename.endswith('.spriteforge.json'))

    def test_metadata_only_listing_and_invalid_snapshot(self):
        page = self.tab()
        self.library(page)
        self.save_as(page, 'Damaged')
        page.locator('#modalCancel').click()
        # Seed an invalid document in the otherwise valid catalogue. Record
        # subsequent reads to check that browsing never loads editable data.
        page.evaluate("""async () => {
          const db = await new Promise((ok, fail) => {
            const req = indexedDB.open('pixel-forge-studio', 1);
            req.onsuccess = () => ok(req.result);
            req.onerror = () => fail(req.error);
          });
          await new Promise((ok, fail) => {
            const tx = db.transaction('projects', 'readwrite');
            const store = tx.objectStore('projects');
            const req = store.getAllKeys();
            req.onsuccess = () => {
              const key = req.result.find(key => key.startsWith('library:v1:copy:'));
              store.put({format: 'bad'}, key);
            };
            tx.oncomplete = ok;
            tx.onabort = () => fail(tx.error);
          });
          db.close();
          window.documentReads = 0;
          for (const method of ['get', 'getAll']) {
            const read = IDBObjectStore.prototype[method];
            IDBObjectStore.prototype[method] = function(key, ...args) {
              if (key == null || String(key.lower ?? key).startsWith('library:v1:copy:'))
                documentReads++;
              return read.call(this, key, ...args);
            };
          }
        }""")
        before = page.evaluate('PixelForge.getProject()')
        self.library(page)
        self.assertEqual(page.evaluate('documentReads'), 0)
        page.locator('[data-action=open]').click()
        expect(page.locator('#libraryNotice')).to_contain_text('Could not open')
        self.assertEqual(page.evaluate('documentReads'), 1)
        self.assertEqual(page.evaluate('PixelForge.getProject()'), before)

    def test_corrupt_recovery_leaves_library_readable(self):
        page = self.tab()
        page.keyboard.press('Control+Shift+s')
        self.save_as(page, 'Protected')
        page.keyboard.press('Escape')
        page.evaluate("""async () => {
          const db = await new Promise(resolve => {
            const req = indexedDB.open('pixel-forge-studio');
            req.onsuccess = () => resolve(req.result);
          });
          await new Promise((resolve, reject) => {
            const tx = db.transaction('projects', 'readwrite');
            tx.objectStore('projects').put({project:{format:'bad'}}, 'autosave');
            tx.oncomplete = resolve;
            tx.onabort = () => reject(tx.error);
          });
          db.close();
        }""")
        page.reload()
        expect(page.locator('#saveState')).to_have_text('Save files manually')
        self.library(page)
        page.locator('[data-action=open]').click()
        expect(page.locator('#modal')).to_be_hidden()
        self.assertEqual(page.evaluate('PixelForge.getProject().name'), 'Protected')
        self.assertFalse(page.evaluate('PixelForge.saveLocal()'))

    def test_layout_at_phone_and_desktop_widths(self):
        page = self.tab()
        self.library(page)
        self.save_as(page, 'A' * 80)
        for width, height in [(320, 640), (667, 375), (1440, 900)]:
            page.set_viewport_size({'width': width, 'height': height})
            for selector in ('#libraryRows', '.lib-version'):
                if selector == '.lib-version':
                    page.locator('[data-action=details]').click()
                page.locator(selector).first.wait_for()
                self.assertTrue(page.locator('#modalBody').evaluate(
                    'body => body.scrollWidth <= body.clientWidth + 1'
                ), (width, selector))
            page.locator('#libraryBack').click()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--chromium')
    parser.add_argument('--url')
    args, remaining = parser.parse_known_args()
    unittest.main(argv=[__file__, *remaining], verbosity=2)
