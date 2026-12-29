"""Frame-set editing from the timeline, keyboard and touch-friendly frame panel."""
import base64
import unittest

from studio import Editor, OUT, pixels, remaining


class FrameSets(Editor):
    def pick(self, index, modifier=None):
        self.page.click(f'.frame[data-index="{index}"]', modifiers=[modifier] if modifier else [])

    def actions(self, action):
        self.page.click('#multiBtn')
        self.page.click(action)

    def point(self, x, y):
        r = self.page.locator('#editorCanvas').bounding_box()
        zoom = self.state()['zoom']
        return r['x'] + r['width']/2 + (x-1.5)*zoom, r['y'] + r['height']/2 + (y-1.5)*zoom

    def link_first_and_third(self):
        self.pick(2, 'Control')
        self.actions('#linkBtn')
        self.page.select_option('#linkSource', '1')
        self.page.click('#modalSubmit')
        self.pick(0)

    def test_keyboard_range_toggle_and_reorder_do_not_edit_pixels(self):
        p = self.page
        self.pick(1)
        p.keyboard.press('Shift+ArrowRight')
        p.keyboard.press('Shift+ArrowRight')
        p.keyboard.press('Shift+ArrowLeft')
        self.assertEqual(self.state()['selectedFrames'], [1, 2])
        self.assertEqual(p.locator('.frame[aria-selected=true]').count(), 2)
        self.assertEqual(p.evaluate('document.activeElement.dataset.index'), '2')
        p.keyboard.press('Control+a')
        self.assertEqual(self.state()['selectedFrames'], list(range(6)))
        self.assertIsNone(self.state()['selection'])
        p.keyboard.press('Escape')
        self.assertEqual(self.state()['selectedFrames'], [2])
        self.pick(4, 'Control')
        self.pick(1, 'Control')
        self.pick(4, 'Control')
        self.assertEqual(self.state()['selectedFrames'], [1, 2])
        self.assertEqual(self.project(), self.doc)
        p.click('#reverseFramesBtn')
        self.assertEqual(self.state()['selectedFrames'], [3, 4])
        self.assertEqual(self.state()['activeFrame'], 4)
        p.click('#undoBtn')
        self.assertEqual(self.state()['selectedFrames'], [1, 2])
        self.assertEqual(self.project(), self.doc)

    def test_holds_are_frame_metadata_even_for_linked_drawings(self):
        p = self.page
        self.link_first_and_third()
        self.pick(1, 'Shift')
        before = self.project()
        self.assertEqual(p.input_value('#frameDuration'), '')
        p.fill('#frameDuration', '347')
        p.press('#frameDuration', 'Tab')
        self.assertEqual([f['duration'] for f in self.project()['frames']], [347, 347, 120, 130, 140, 150])
        p.click('#undoBtn')
        self.assertEqual(self.project(), before)
        p.keyboard.press('Shift+f')
        self.assertIn('outside', p.inner_text('#pickImpact'))
        p.fill('#batchHold', '9')
        p.click('#setHolds')
        self.assertTrue(p.locator('#modal').is_visible())
        p.fill('#batchHold', '200')
        p.click('#setHolds')
        self.assertEqual([f['duration'] for f in self.project()['frames']][:3], [200, 200, 120])
        self.actions('#makeClip')
        self.assertEqual([p.input_value(s) for s in ['#clipFrom', '#clipTo']], ['1', '2'])
        p.fill('#clipName', 'Lead in')
        p.click('#modalSubmit')
        self.assertEqual(self.project()['clips'][-1], {'name': 'Lead in', 'from': 0, 'to': 1})

    def test_duplicate_reverse_and_delete_recompute_clips_atomically(self):
        p = self.page
        self.pick(1)
        self.pick(3, 'Control')
        self.actions('#reverseSelected')
        self.assertEqual([f['id'] for f in self.project()['frames']], [f'pose{i}' for i in [0, 3, 2, 1, 4, 5]])
        self.assertEqual(self.state()['activeFrame'], 1)
        p.click('#undoBtn')
        self.actions('#copyFrames')
        doc = self.project()
        self.assertEqual(len(set(f['id'] for f in doc['frames'])), 8)
        self.assertEqual(self.state()['selectedFrames'], [4, 5])
        self.assertEqual(pixels(doc, 4), pixels(doc, 1))
        self.assertEqual(pixels(doc, 5), pixels(doc, 3))
        self.assertEqual(doc['clips'][1]['from'], 6)
        p.click('#undoBtn')
        self.pick(4, 'Control')
        self.pick(5, 'Control')
        self.actions('#deleteSelected')
        self.assertIn('1 empty clip', p.inner_text('#modalBody'))
        p.click('#modalCancel')
        self.assertEqual(self.project(), self.doc)
        self.actions('#deleteSelected')
        p.click('#modalSubmit')
        self.assertEqual([f['id'] for f in self.project()['frames']], ['pose0', 'pose2'])
        self.assertEqual(self.project()['clips'], [{'name': 'Jump', 'from': 1, 'to': 1}])
        p.click('#undoBtn')
        self.assertEqual(self.state()['selectedFrames'], [1, 3, 4, 5])
        self.assertEqual(self.project(), self.doc)

    def test_draw_once_per_unique_cel_history_and_cancel(self):
        p = self.page
        self.link_first_and_third()
        self.pick(2, 'Shift')
        self.actions('#batchDrawBtn')
        p.locator('#brushOpacity').evaluate("e => e.value = 50")
        before = self.project()
        size = p.evaluate('PixelForge.diagnostics().historyBytes')
        depth = self.state()['undo']
        p.mouse.click(*self.point(1, 1))
        edited = self.project()
        self.assertEqual(self.state()['undo'], depth + 1)
        self.assertEqual([pixels(edited, i)[23] for i in range(6)], [128, 128, 128, 0, 0, 0])
        self.assertEqual(p.evaluate('PixelForge.diagnostics().historyBytes') - size, 2 * 4 * 4 * 4)
        p.click('[data-tool=rect]')
        p.mouse.move(*self.point(0, 0))
        p.mouse.down()
        p.mouse.move(*self.point(3, 3))
        p.keyboard.press('Escape')
        p.mouse.up()
        self.assertEqual(self.project(), edited)
        self.pick(4)
        p.click('#undoBtn')
        self.assertEqual(self.project(), before)
        self.assertFalse(self.state()['batchDraw'])
        p.click('#redoBtn')
        self.assertEqual(self.project(), edited)
        self.assertEqual(self.state()['activeFrame'], 4)

    def test_fill_respects_each_boundary_then_move_and_nudge(self):
        p = self.page
        lid = self.doc['layers'][0]['id']
        # A vertical wall only in the second pose must stop its fill.
        self.doc['frames'][1]['cels'][lid] = base64.b64encode(
            (bytes(4) + bytes([1, 2, 3, 255]) + bytes(8)) * 4).decode()
        self.load(self.doc)
        self.pick(1, 'Shift')
        self.actions('#batchDrawBtn')
        p.click('[data-tool=fill]')
        p.mouse.click(*self.point(0, 1))
        result = self.project()
        self.assertEqual([pixels(result, i)[31] for i in range(3)], [255, 0, 0])
        self.assertEqual(pixels(result, 0)[16:20], pixels(result, 1)[16:20])
        p.click('[data-tool=move]')
        p.mouse.move(*self.point(0, 0))
        p.mouse.down()
        p.mouse.move(*self.point(1, 0))
        p.mouse.up()
        moved = self.project()
        for i in [0, 1]:
            self.assertEqual(pixels(moved, i)[:16], bytes(4) + pixels(result, i)[:12])
        p.keyboard.press('ArrowDown')
        for i in [0, 1]:
            self.assertEqual(pixels(self.project(), i)[16:], pixels(moved, i)[:-16])
        self.assertEqual(pixels(self.project(), 2), pixels(self.doc, 2))

    def test_linked_peer_outside_selection_and_more_edits_scope(self):
        p = self.page
        self.link_first_and_third()
        self.pick(1, 'Shift')
        before = self.project()
        self.actions('[data-batch=flipX]')
        doc = self.project()
        for i in [0, 1, 2]:
            self.assertEqual(pixels(doc, i)[12:16], pixels(before, i)[:4])
        self.assertEqual(pixels(doc, 3), pixels(before, 3))
        self.actions('#moreTransforms')
        self.assertEqual(p.input_value('#adjustScope'), 'selected')
        self.assertIn('1 linked outside', p.inner_text('#adjustImpact'))
        p.click('[data-transform=flipX]')
        self.assertEqual(self.project(), before)
        self.assertFalse(self.state()['batchDraw'])

    def test_escape_disarms_before_deselecting_and_layer_changes_disarm(self):
        p = self.page
        self.pick(1, 'Shift')
        p.click('[data-tool=select]')
        p.mouse.click(*self.point(2, 2))
        rect = self.state()['selection']
        self.assertEqual(rect['w'], 1)
        self.actions('#batchDrawBtn')
        p.keyboard.press('Escape')
        self.assertFalse(self.state()['batchDraw'])
        self.assertEqual(self.state()['selection'], rect)
        p.click('[data-tool=pencil]')
        p.mouse.click(*self.point(2, 2))
        self.assertEqual(pixels(self.project(), 0), pixels(self.doc, 0))
        self.assertNotEqual(pixels(self.project(), 1), pixels(self.doc, 1))
        self.actions('#batchDrawBtn')
        p.click('#addLayerBtn')
        self.assertFalse(self.state()['batchDraw'])
        p.locator('.layer.active button').last.click()
        self.actions('#pickAll')
        self.assertTrue(all(p.is_disabled('#'+id) for id in ['linkBtn','batchDrawBtn','deleteSelected']))

    def test_duplicate_layer_is_separate_and_merge_preserves_matching_pairs(self):
        p = self.page
        self.link_first_and_third()
        p.click('#dupLayerBtn')
        doc = self.project()
        self.assertEqual(len(doc['links']), 2)
        p.mouse.click(*self.point(2, 2))
        painted = self.project()
        self.assertNotEqual(pixels(painted, 0, 1), pixels(painted, 0, 0))
        self.assertEqual(pixels(painted, 0, 1), pixels(painted, 2, 1))
        p.click('#mergeLayerBtn')
        self.assertEqual(self.project()['links'], doc['links'][:1])
        self.assertEqual(pixels(self.project(), 0), pixels(painted, 0, 1))
        p.click('#undoBtn')
        self.assertEqual(self.project(), painted)

    def test_thin_drawing_preview_and_large_linked_set_memory(self):
        p = self.page
        p.evaluate("""() => {
            const d = PixelForge.createProject(1,128,'Stripe');
            d.frames[0].cels[d.layers[0].id] = btoa('x'.repeat(512));
            PixelForge.loadProject(d);
        }""")
        self.assertTrue(p.locator('.frame canvas').evaluate("""c =>
            c.getContext('2d').getImageData(0,0,c.width,c.height).data.some(x => x > 0)"""))
        p.evaluate("""() => {
            const d = PixelForge.createProject(128,128,'Reuse');
            for(let i=1;i<64;i++) d.frames.push({...d.frames[0],id:'f'+i});
            PixelForge.loadProject(d);
        }""")
        self.assertEqual(p.evaluate('PixelForge.diagnostics().allocatedPixelBytes'), 4194304)
        self.actions('#pickAll')
        p.click('#linkBtn')
        p.click('#modalSubmit')
        d = p.evaluate('PixelForge.diagnostics()')
        self.assertEqual((d['pixelBytes'], d['allocatedPixelBytes']), (4194304, 65536))
        p.click('#undoBtn')
        self.assertEqual(p.evaluate('PixelForge.diagnostics().allocatedPixelBytes'), 4194304)

    def test_phone_picker_and_hold_are_reachable(self):
        p = self.page
        for width, height in [(320,640), (375,820), (390,844), (400,844), (667,375), (1024,768)]:
            p.set_viewport_size(dict(width=width, height=height))
            for control in ['libraryBtn', 'multiBtn', 'frameDuration', 'editFrameBtn']:
                self.assertTrue(p.locator('#'+control).evaluate("""e => {
                    const r=e.getBoundingClientRect();
                    return e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2));
                }"""), (control, width))
        p.set_viewport_size(dict(width=390, height=844))
        p.tap('#multiBtn')
        p.fill('#pickFrom', '2')
        p.fill('#pickTo', '5')
        p.tap('#pickRange')
        p.locator('#pickStrip button').nth(3).tap()
        self.assertEqual(self.state()['selectedFrames'], [1, 2, 4])
        self.assertTrue(p.is_disabled('#makeClip'))
        self.assertTrue(p.locator('#modalBody').evaluate('el => el.scrollWidth <= el.clientWidth'))
        p.screenshot(path=OUT / 'frame-picker-390.png')
        p.tap('#batchDrawBtn')
        self.assertTrue(self.state()['batchDraw'])
        p.tap('.frame[data-index="0"]')
        self.assertFalse(self.state()['batchDraw'])


if __name__ == '__main__':
    unittest.main(argv=['multiframe.py', *remaining], verbosity=2)
