"""Linked-cel invariants. Run python tests/linked.py [--chromium PATH] [--url URL]."""
import json
import unittest

from studio import Editor, pixels, remaining


class LinkedCels(Editor):
    def link(self, contiguous=False):
        p = self.page
        p.click('.frame[data-index="0"]')
        p.click('.frame[data-index="2"]', modifiers=['Shift' if contiguous else 'Control'])
        indices = [0, 1, 2] if contiguous else [0, 2]
        self.assertEqual(self.state()['selectedFrames'], indices)
        p.click('#multiBtn')
        p.click('#linkBtn')
        p.select_option('#linkSource', index=0)  # Deliberately override the last-clicked source.
        p.click('#modalSubmit')
        doc = self.project()
        expected = [self.doc['frames'][i]['id'] for i in indices]
        self.assertEqual(doc['links'], [{'layer': doc['layers'][0]['id'], 'frames': expected}])
        self.assertEqual(pixels(doc, 2), pixels(self.doc, 0))
        p.click('.frame[data-index="0"]')
        return doc

    def point(self, x, y):
        box = self.page.locator('#editorCanvas').bounding_box()
        doc, zoom = self.project(), self.state()['zoom']
        return (box['x'] + (box['width'] - doc['width'] * zoom) / 2 + (x + .5) * zoom,
                box['y'] + (box['height'] - doc['height'] * zoom) / 2 + (y + .5) * zoom)

    def paint_pair(self, x, y):
        before = self.project()
        self.page.mouse.click(*self.point(x, y))
        after = self.project()
        self.assertNotEqual(pixels(after), pixels(before))
        self.assertEqual(pixels(after, 2), pixels(after))
        self.assertEqual(pixels(after, 1), pixels(before, 1))
        return after

    def test_brush_refreshes_peer_and_undo_targets_original_layer(self):
        p = self.page
        self.link()
        p.click('#addLayerBtn')
        p.locator('.layername').last.click()
        before = self.project()
        thumbs = p.locator('.frame canvas')
        before_peer = thumbs.nth(2).evaluate('e => e.toDataURL()')
        painted = self.paint_pair(1, 1)
        thumb = thumbs.evaluate_all('els => els.map(e => e.toDataURL())')
        self.assertNotEqual(thumb[2], before_peer)
        self.assertEqual(thumb[0], thumb[2])
        p.locator('.layername').first.click()
        p.click('.frame[data-index="1"]')
        p.click('#undoBtn')
        self.assertEqual(self.project(), before)
        p.click('#redoBtn')
        self.assertEqual(self.project(), painted)

    def test_cancel_and_commit_move_and_shape(self):
        p = self.page
        self.link()
        for tool in ['move', 'rect']:
            p.click(f'[data-tool={tool}]')
            before, depth = self.project(), self.state()['undo']
            for cancel in [True, False]:
                p.mouse.move(*self.point(0, 0))
                p.mouse.down()
                p.mouse.move(*self.point(1, 1))
                preview = self.project()
                self.assertNotEqual(pixels(preview), pixels(before))
                self.assertEqual(pixels(preview), pixels(preview, 2))
                if cancel:
                    p.keyboard.press('Escape')
                p.mouse.up()
                self.assertEqual(self.project(), before if cancel else preview)
                self.assertEqual(self.state()['undo'], depth + int(not cancel))

    def test_unlink_one_of_three_and_duplicate_remains_independent(self):
        p = self.page
        linked = self.link(contiguous=True)
        p.click('.frame[data-index="1"]')
        p.click('#multiBtn')
        p.click('#unlinkBtn')
        split = self.project()
        self.assertEqual(split['frames'], linked['frames'])
        self.assertEqual(split['links'][0]['frames'], ['pose0', 'pose2'])
        p.click('.frame[data-index="0"]')
        self.paint_pair(1, 1)
        p.click('#dupFrameBtn')
        p.mouse.click(*self.point(2, 1))
        doc = self.project()
        self.assertEqual(doc['links'], split['links'])
        self.assertEqual(pixels(doc, 0), pixels(doc, 3))
        self.assertNotEqual(pixels(doc, 0), pixels(doc, 1))

    def test_flip_once_per_buffer_resize_and_crop(self):
        p = self.page
        linked = self.link()
        p.click('#adjustTab')
        p.select_option('#adjustScope', 'all')
        p.click('[data-transform=flipX]')
        for i in [0, 1, 2]:
            self.assertEqual(pixels(self.project(), i), bytes(12) + pixels(linked, i)[:4] + bytes(48))
        p.click('#resizeBtn')
        p.fill('#resizeW', '8')
        p.fill('#resizeH', '8')
        p.select_option('#resizeMode', 'scale')
        p.click('#modalSubmit')
        self.assertEqual(self.project()['links'], linked['links'])
        p.click('[data-tool=select]')
        p.mouse.move(*self.point(2, 0))
        p.mouse.down()
        p.mouse.move(*self.point(7, 5))
        p.mouse.up()
        p.click('#cropBtn')
        p.click('#modalSubmit')
        self.assertEqual(self.project()['width'], 6)
        self.assertEqual(self.project()['links'], linked['links'])
        p.click('[data-tool=pencil]')
        self.paint_pair(2, 2)

    def test_download_reopen_and_indexeddb_restore_live_links(self):
        p = self.page
        linked = self.link()
        with p.expect_download() as downloaded:
            p.click('#saveBtn')
        data = downloaded.value.path().read_bytes()
        self.assertEqual(json.loads(data), linked)
        self.load(self.doc)
        p.set_input_files('#fileInput', {'name': downloaded.value.suggested_filename,
                                        'mimeType': 'application/json', 'buffer': data})
        p.click('#modalSubmit')
        self.assertEqual(self.project(), linked)
        painted = self.paint_pair(1, 2)
        self.assertTrue(p.evaluate('PixelForge.saveLocal()'))
        p.reload()
        p.wait_for_function('window.PixelForge && PixelForge.getState().storageReady')
        self.assertEqual(self.project(), painted)
        self.paint_pair(2, 1)

    def test_reject_invalid_links_without_mutation(self):
        before = self.link()
        depth = self.state()['undo']
        group = before['links'][0]
        invalid = [None, [{}], [dict(group, layer='missing')], [group, group]]
        # The last pair has valid IDs but different artwork.
        for ids in [['pose0'], ['pose0', 'pose0'], ['pose0', 'missing'], ['pose0', 'pose1']]:
            invalid.append([dict(group, frames=ids)])
        for bad in invalid:
            with self.subTest(links=bad):
                rejected = self.page.evaluate("""links => {
                    try { PixelForge.loadProject({...PixelForge.getProject(), links}); return false; }
                    catch { return true; }
                }""", bad)
                self.assertTrue(rejected)
                self.assertEqual(self.project(), before)
                self.assertEqual(self.state()['undo'], depth)


if __name__ == '__main__':
    unittest.main(argv=['linked.py', *remaining], verbosity=2)
