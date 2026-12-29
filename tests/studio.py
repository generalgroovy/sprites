"""Cross-feature checks for playback, file interchange and cel history."""
import argparse
import base64
import io
import json
from pathlib import Path
import unittest
import zipfile

from PIL import Image, ImageSequence
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'tests' / 'artifacts'
OUT.mkdir(exist_ok=True)
parser = argparse.ArgumentParser()
parser.add_argument('--chromium')
parser.add_argument('--url', default=(ROOT / 'index.html').as_uri())
args, remaining = parser.parse_known_args()


def pixels(project, frame=0, layer=0):
    return base64.b64decode(project['frames'][frame]['cels'][project['layers'][layer]['id']])


def export(page, kind, **settings):
    return bytes(page.evaluate("""async options => {
        const {blob} = await PixelForge.export(options);
        return Array.from(new Uint8Array(await blob.arrayBuffer()));
    }""", {'format': kind, **settings}))


def fixture(page):
    doc = page.evaluate('PixelForge.createProject(4,4,"Motion")')
    layer_id = doc['layers'][0]['id']
    frames = []
    for i in range(6):
        color = bytes([20 + i * 30, 50, 90, 255])
        cel = base64.b64encode(color + bytes(60)).decode()
        frames.append({'id': f'pose{i}', 'name': f'Pose {i}', 'duration': 100 + 10 * i, 'cels': {layer_id: cel}})
    doc['frames'] = frames
    doc['clips'] = [{'name': 'Jump', 'from': 1, 'to': 3}, {'name': 'Rest', 'from': 4, 'to': 5}]
    return doc


class Editor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pw = sync_playwright().start()
        cls.addClassCleanup(pw.stop)
        cls.browser = pw.chromium.launch(executable_path=args.chromium)
        cls.addClassCleanup(cls.browser.close)
        print(cls.browser.version, flush=True)

    def setUp(self):
        context = self.browser.new_context(viewport={'width': 1440, 'height': 960}, has_touch=True)
        self.addCleanup(context.close)
        self.page = page = context.new_page()
        self.errors = []
        page.on('pageerror', lambda error: self.errors.append(str(error)))
        page.goto(args.url, timeout=60000)
        page.wait_for_function('!!window.PixelForge')
        page.wait_for_function("document.getElementById('saveState').textContent !== 'Starting studio…'")
        page.set_default_timeout(10000)
        self.doc = fixture(page)
        self.load(self.doc)

    def tearDown(self):
        self.assertEqual(self.errors, [])

    def load(self, doc):
        self.page.evaluate('(p) => PixelForge.loadProject(p)', doc)

    def state(self):
        return self.page.evaluate('PixelForge.getState()')

    def project(self):
        return self.page.evaluate('PixelForge.getProject()')

    def choose(self, index=1):
        self.page.click('#clipsBtn')
        self.page.click(f'[data-choose="{index}"]')


class Studio(Editor):
    def test_impact_generation_is_editable_and_undoable(self):
        p = self.page
        p.evaluate("PixelForge.loadProject(PixelForge.createProject(32,32,'Original'))")
        original = self.project()
        p.emulate_media(reduced_motion='reduce')
        p.click('#generateTab')
        self.assertFalse(p.is_visible('#genElement'))
        p.click('[data-recipe=impact]')
        p.select_option('#genElement', 'water')
        self.assertEqual(p.input_value('#genPrimary'), '#238de3')
        p.select_option('#genElement', 'all')
        self.assertFalse(p.is_visible('#genAccent'))
        p.fill('#genFrames', '22')
        p.click('#generateBtn')
        self.assertEqual(self.project(), original)
        p.fill('#genFrames', '8')
        self.assertIn('48 frames', p.inner_text('#genDescription'))
        p.click('#generateBtn')
        self.assertIn('48 impact', p.inner_text('#modalBody'))
        p.click('#modalSubmit')
        generated = self.project()
        self.assertEqual([layer['name'] for layer in generated['layers']], ['Wave', 'Impact', 'Sparks'])
        self.assertEqual(len(generated['frames']), 48)
        self.assertEqual(generated['loop'], 'once')
        p.click('#undoBtn')
        self.assertEqual(self.project(), original)
        p.click('#redoBtn')
        self.assertEqual(self.project(), generated)
        p.click('[data-recipe=robot]')
        self.assertTrue(p.is_visible('#genAccent'))
        self.assertFalse(p.is_visible('#genElement'))

    def test_impact_atlas_has_six_distinct_timed_clips(self):
        p = self.page
        doc = p.evaluate("PixelForge.generate('impact',8,{element:'all',seed:42})")
        self.load(doc)
        with zipfile.ZipFile(io.BytesIO(export(p, 'sheet', columns=8))) as z:
            meta = json.loads(z.read(next(name for name in z.namelist() if name.endswith('.json'))))
            sheet = Image.open(io.BytesIO(z.read(meta['meta']['image']))).convert('RGBA')
        self.assertEqual(sheet.size, (256, 192))
        silhouettes = set()
        for row, name in enumerate(['Fire', 'Water', 'Air', 'Earth', 'Light', 'Dark']):
            start = row * 8
            clip = {'name': name, 'from': start, 'to': start + 7}
            self.assertEqual(doc['clips'][row], clip)
            self.assertEqual(meta['meta']['frameTags'][row], dict(clip, direction='forward'))
            frames = meta['frames'][start:start + 8]
            self.assertEqual([f['duration'] for f in frames], [60, 60, 70, 80, 80, 70, 60, 60])
            for layer in range(3):
                self.assertTrue(any(pixels(doc, start + 2, layer)[3::4]), (name, layer))
            poses = set()
            for col in range(8):
                x, y = col * 32, row * 32
                pose = sheet.crop((x,y,x+32,y+32))
                poses.add(pose.tobytes())
                box = pose.getbbox()
                self.assertIsNotNone(box)
                self.assertTrue(min(box[:2]) >= 1 and max(box[2:]) <= 31, (name, col, box))
                if col == 2:
                    silhouettes.add(pose.getchannel('A').tobytes())
            self.assertEqual(len(poses), 8)
        self.assertEqual(len(silhouettes), 6)

    def test_impact_custom_defaults_and_still(self):
        p = self.page
        def flame(count=8, **settings):
            return p.evaluate("([n,opts]) => PixelForge.generate('impact',n,opts)", [count, settings])
        doc = flame()
        for count, frame in [(1, 0), (2, 0), (3, 1), (8, 2)]:
            sample = flame(count, seed=42)
            for layer in range(3):
                self.assertEqual(pixels(doc, 2, layer), pixels(sample, frame, layer))
        self.assertNotEqual(pixels(doc, 2, 2), pixels(flame(seed=123), 2, 2))
        self.assertNotEqual(pixels(doc, 2, 1), pixels(flame(primary='#008811'), 2, 1))
        self.assertNotEqual(pixels(doc, 2, 1), pixels(flame(motion=0), 2, 1))
        original = self.project()
        from playwright.sync_api import Error
        with self.assertRaisesRegex(Error, 'Unknown impact element'):
            flame(element='constructor')
        with self.assertRaisesRegex(Error, '128 frames'):
            flame(22, element='all')
        self.assertEqual(self.project(), original)

    def test_create_save_reopen_remove(self):
        p = self.page
        self.doc.pop('clips')
        self.load(self.doc)
        p.click('#clipsBtn')
        p.fill('#clipName', 'Step & turn')
        p.fill('#clipFrom', '2')
        p.fill('#clipTo', '4')
        self.assertEqual(p.locator('#clipStrip canvas').count(), 3)
        p.click('#modalSubmit')
        self.assertEqual(self.state()['currentClip'], 'Step & turn')
        self.assertEqual(self.project()['frames'], self.doc['frames'])
        self.assertEqual(p.locator('.in-clip').count(), 3)
        self.assertIn('0.36 s', p.inner_text('#timelineSummary'))
        with p.expect_download() as downloaded:
            p.click('#saveBtn')
        backup = OUT / 'clip.spriteforge.json'
        downloaded.value.save_as(backup)
        saved = json.loads(backup.read_text(encoding='utf-8'))
        p.click('#undoBtn')
        self.assertEqual(self.project()['clips'], [])
        p.set_input_files('#fileInput', backup)
        p.click('#modalSubmit')
        self.assertEqual(self.project(), saved)
        p.click('#clipsBtn')
        p.click('[data-edit="1"]')
        p.fill('#clipName', 'Stride')
        p.click('#modalSubmit')
        self.assertEqual(self.project()['clips'][0]['name'], 'Stride')
        p.click('#clipsBtn')
        p.click('[data-edit="1"]')
        p.click('#deleteClip')
        self.assertEqual(self.project()['clips'], [])
        p.click('#undoBtn')
        self.assertEqual(self.state()['currentClip'], 'Stride')

    def test_clip_structure_and_history(self):
        p = self.page
        before = self.state()['undo']
        self.choose()
        self.assertEqual(self.state()['undo'], before)
        p.click('#prevBtn')
        self.assertEqual(self.state()['activeFrame'], 3)
        p.click('#dupFrameBtn')
        self.assertEqual(self.project()['clips'], [{'name': 'Jump', 'from': 1, 'to': 4},
                                                    {'name': 'Rest', 'from': 5, 'to': 6}])
        p.click('#deleteFrameBtn')
        p.click('#modalSubmit')
        self.assertEqual(self.project(), self.doc)
        p.click('#reverseFramesBtn')
        self.assertEqual(self.project()['clips'][0], {'name': 'Jump', 'from': 2, 'to': 4})
        p.click('#undoBtn')
        self.assertEqual(self.project(), self.doc)
        p.click('.frame[data-index="0"]')
        self.assertEqual(self.state()['currentClip'], '')
        p.click('#addFrameBtn')
        self.assertEqual(self.project()['clips'][0]['from'], 2)

    def test_invalid_ranges_and_names_are_atomic(self):
        p = self.page
        for bad in [None, [{}], [{'name': 'A', 'from': 3, 'to': 1}], [{'name': 'X', 'from': 0, 'to': 6}],
                    [{'name': 'X', 'from': 0, 'to': 0}, {'name': 'x', 'from': 1, 'to': 2}]]:
            result = p.evaluate("""clips => {
                try { PixelForge.loadProject({...PixelForge.getProject(), clips}); return false; }
                catch { return true; }
            }""", bad)
            self.assertTrue(result)
            self.assertEqual(self.project(), self.doc)
        p.click('#clipsBtn')
        p.click('#newClipBtn')
        p.fill('#clipName', 'jump')
        p.click('#modalSubmit')
        self.assertIn('unique', p.inner_text('#clipInfo'))
        self.assertEqual(self.project(), self.doc)

    def test_clip_pingpong_and_zip_atlas(self):
        p = self.page
        p.select_option('#loopMode', 'pingpong')
        self.choose()
        self.assertIn('0.48 s', p.inner_text('#timelineSummary'))
        for kind in ['gif', 'apng']:
            animation = Image.open(io.BytesIO(export(p, kind, clip='Jump')))
            poses = [(f.convert('RGBA').getpixel((0, 0))[0], f.info['duration']) for f in ImageSequence.Iterator(animation)]
            self.assertEqual(poses, [(50, 110), (80, 120), (110, 130), (80, 120)])
        for kind in ['sheet', 'frames']:
            with zipfile.ZipFile(io.BytesIO(export(p, kind))) as z:
                self.assertIsNone(z.testzip())
                doc = json.loads(z.read(next(n for n in z.namelist() if n.endswith('.json'))))
                tags = doc.get('meta', doc)['frameTags']
                self.assertEqual(tags, [dict(c, direction='pingpong') for c in self.doc['clips']])
        p.click('#exportBtn')
        p.select_option('#exportFormat', 'sheet')
        self.assertEqual(p.input_value('#exportClip'), 'Jump')
        p.fill('#exportColumns', '2')
        p.fill('#exportPadding', '1')
        self.assertIn('12 × 12 px', p.inner_text('#exportEstimate'))
        with p.expect_download() as downloaded:
            p.click('#modalSubmit')
        with zipfile.ZipFile(downloaded.value.path()) as z:
            tags = json.loads(z.read('Motion-Jump-atlas.json'))['meta']['frameTags']
            self.assertEqual(tags, [{'name': 'Jump', 'from': 0, 'to': 2, 'direction': 'pingpong'}])
            sheet = Image.open(io.BytesIO(z.read('Motion-Jump-sheet.png')))
            self.assertEqual(sheet.size, (12, 12))
            self.assertEqual([sheet.getpixel(pos)[0] for pos in [(1, 1), (7, 1), (1, 7)]], [50, 80, 110])

    def test_once_playback_and_edit_target(self):
        p = self.page
        p.select_option('#loopMode', 'once')
        self.choose()
        p.click('#playBtn')
        p.wait_for_function('!PixelForge.getState().playing')
        self.assertEqual(self.state()['activeFrame'], 3)
        self.assertEqual(p.locator('.frame.playing').count(), 0)
        # Hold the last frame long enough to edit it during preview.
        self.doc['frames'][2]['duration'] = 10000
        self.load(self.doc)
        self.choose()
        p.click('#adjustTab')
        for action in ['[data-transform=flipX]', '#deleteFrameBtn']:
            p.click('#playBtn')
            p.wait_for_function('PixelForge.getState().playIndex === 2')
            p.click(action)
            if action == '#deleteFrameBtn':
                self.assertIn('Frame 3', p.inner_text('#modalBody'))
                p.click('#modalSubmit')
                self.assertNotIn('pose2', [f['id'] for f in self.project()['frames']])
            else:
                self.assertEqual(pixels(self.project(), 1), pixels(self.doc, 1))
                self.assertEqual(pixels(self.project(), 2)[12:16], pixels(self.doc, 2)[:4])
            p.click('#undoBtn')
            self.assertEqual(self.project(), self.doc)
            self.choose()

    def test_cel_undo_across_focus_and_structure(self):
        p = self.page
        self.choose()
        p.click('#addLayerBtn')
        before = self.project()
        count = p.evaluate('PixelForge.diagnostics().historyBytes')
        p.click('#editorCanvas')
        painted = self.project()
        self.assertNotEqual(painted, before)
        self.assertEqual(p.evaluate('PixelForge.diagnostics().historyBytes') - count, 4*4*4)
        p.click('#addFrameBtn')
        p.click('#undoBtn')
        p.click('.frame[data-index="4"]')
        p.locator('.layername').last.click()
        p.click('#undoBtn')
        self.assertEqual(self.project(), before)
        p.click('#redoBtn')
        self.assertEqual(self.project(), painted)
        self.assertEqual(self.state()['activeFrame'], 4)
        p.click('#redoBtn')
        self.assertEqual(len(self.project()['frames']), 7)
        self.assertEqual(pixels(self.project(), 1, 1), pixels(painted, 1, 1))

    def test_export_budget_preflight_and_reset(self):
        p = self.page
        p.evaluate("PixelForge.loadProject(PixelForge.createProject(256,256,'Large'))")
        p.click('#dupFrameBtn')
        p.click('#dupFrameBtn')
        p.click('#exportBtn')
        p.select_option('#exportFormat', 'sheet')
        p.select_option('#exportScale', '16')
        self.assertTrue(p.is_disabled('#modalSubmit'))
        self.assertIn('megapixels', p.inner_text('#exportEstimate'))
        p.keyboard.press('Escape')
        p.click('#newBtn')
        self.assertTrue(p.is_enabled('#modalSubmit'))

    def test_api_exposes_independent_project_data(self):
        self.page.evaluate("""() => {
            const p=PixelForge.getProject();
            p.layers[0].visible=false;
            p.palette[0]='#cccccc';
            p.clips[0].name='Changed';
        }""")
        self.assertEqual(self.project(),self.doc)

    def test_animation_import_and_decode_failure(self):
        page = self.page
        for kind, mime in [('gif','image/gif'), ('apng','image/png')]:
            data = export(page, kind, clip='Jump')
            page.set_input_files('#fileInput', {'name': f'motion.{kind}', 'mimeType': mime, 'buffer': data})
            page.wait_for_selector('#importMode')
            self.assertEqual(page.input_value('#importMode'), 'animation')
            page.click('#modalSubmit')
            page.wait_for_selector('#modal', state='hidden')
            result = self.project()
            self.assertEqual(len(result['layers']), 1)
            self.assertEqual([f['duration'] for f in result['frames']], [110, 120, 130])
            self.assertEqual([pixels(result, i) for i in range(3)], [pixels(self.doc, i) for i in (1, 2, 3)])
            page.click('#undoBtn')
            self.assertEqual(self.project(), self.doc)
        page.evaluate("""() => {
            const decode = ImageDecoder.prototype.decode;
            ImageDecoder.prototype.decode = function(options) {
                if (options.frameIndex===1) return Promise.reject(Error('Interrupted import'));
                return decode.call(this, options);
            };
        }""")
        page.set_input_files('#fileInput', {'name': 'interrupted.apng', 'mimeType': 'image/png', 'buffer': data})
        page.click('#modalSubmit')
        self.assertIn('Interrupted import', page.inner_text('#modalError'))
        self.assertEqual(self.project(), self.doc)
        page.click('#modalCancel')
        page.evaluate("Object.defineProperty(window, 'ImageDecoder', {value:undefined})")
        page.set_input_files('#fileInput', {'name': 'fallback.apng', 'mimeType': 'image/png', 'buffer': data})
        page.wait_for_selector('#importMode')
        self.assertEqual(page.locator('#importMode option[value=animation]').count(), 0)
        page.select_option('#importMode', 'project')
        page.click('#modalSubmit')
        self.assertEqual(len(self.project()['frames']), 1)

    def test_pending_opacity_undo(self):
        page = self.page
        before = self.project()
        page.evaluate("""() => {
            const slider = document.getElementById('layerOpacity');
            slider.value=40;
            slider.dispatchEvent(new Event('input'));
            document.getElementById('undoBtn').click();
            slider.dispatchEvent(new Event('change'));
        }""")
        self.assertEqual(self.project(), before)
        page.click('#redoBtn')
        self.assertAlmostEqual(self.project()['layers'][0]['opacity'], .4)

    def test_far_history_eviction_keeps_redo(self):
        # A project resize makes a redo step larger than the just-popped undo.
        page = self.page
        page.evaluate("""() => {
            const p=PixelForge.createProject(128,128,'Large');
            for(let i=1;i<64;i++) p.frames.push({...p.frames[0],id:'f'+i});
            PixelForge.loadProject(p);
            for(let i=0;i<11;i++){
                const name=document.getElementById('projectName');
                name.value='Step '+i;
                name.dispatchEvent(new Event('change'));
            }
        }""")
        page.click('#adjustTab')
        page.click('#resizeBtn')
        page.fill('#resizeW','256')
        page.fill('#resizeH','256')
        page.click('#modalSubmit')
        page.click('#undoBtn')
        self.assertTrue(page.is_enabled('#redoBtn'))
        self.assertLessEqual(page.evaluate('PixelForge.diagnostics().historyBytes'), 48*1024*1024)
        page.click('#redoBtn')
        self.assertEqual(page.evaluate('PixelForge.diagnostics().pixelBytes'), 16*1024*1024)

    def test_filled_brush_coverage(self):
        # Independent stamp union, including selection, both mirrors and 50% alpha.
        p = self.page
        p.evaluate("PixelForge.loadProject(PixelForge.createProject(16,16,'Shape'))")
        p.click('[data-tool=ellipse]')
        p.fill('#brushSize','4')
        p.check('#roundBrush')
        p.check('#filledShape')
        p.check('#mirrorX')
        p.check('#mirrorY')
        p.locator('#brushOpacity').evaluate('e=>e.value=50')
        box, zoom = p.locator('#editorCanvas').bounding_box(), self.state()['zoom']
        def point(x,y):
            return box['x'] + round((box['width']-16*zoom)/2) + (x+.5)*zoom, box['y'] + round((box['height']-16*zoom)/2) + (y+.5)*zoom
        def drag(a,b):
            p.mouse.move(*point(*a))
            p.mouse.down()
            p.mouse.move(*point(*b))
            p.mouse.up()
        p.click('[data-tool=select]')
        drag((1,1),(13,14))
        p.click('[data-tool=ellipse]')
        drag((2,2),(8,6))
        expected = set()
        for x in range(2,9):
            for y in range(2,7):
                if ((x-5)/3.5)**2+((y-4)/2.5)**2>1:
                    continue
                for a in range(4):
                    for b in range(4):
                        if (a-1.5)**2+(b-1.5)**2>4:
                            continue
                        for i in [x+a-2,17-x-a]:
                            for j in [y+b-2,17-y-b]:
                                if 1<=i<=13 and 1<=j<=14:
                                    expected.add(j*16+i)
        self.assertEqual(pixels(self.project())[3::4], bytes(128 if i in expected else 0 for i in range(256)))

    def test_mobile_controls_and_touch(self):
        p = self.page
        p.evaluate("PixelForge.loadProject(PixelForge.createProject(32,32,'Small'))")
        for width, height in [(320,640), (390,844), (640,360), (844,390)]:
            p.set_viewport_size({'width': width, 'height': height})
            p.click('#fitBtn')
            self.assertGreaterEqual(self.state()['zoom'], 3)
            if width <= 800:
                for control in ['quickColor', 'propertiesBtn', 'clipsBtn', 'dupFrameBtn']:
                    self.assertTrue(p.locator('#'+control).evaluate("""e => {
                        const r=e.getBoundingClientRect();
                        return e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2));
                    }"""), control)
                p.tap('#quickColor')
                p.locator('.swatch').nth(3).tap()
                self.assertEqual(p.input_value('#fgColor'), p.locator('#quickColor').evaluate(
                    "e=>e.style.getPropertyValue('--foreground')"))
                p.tap('#closePanelsBtn')
            box = p.locator('#editorCanvas').bounding_box()
            p.touchscreen.tap(box['x'] + box['width']/2, box['y'] + box['height']/2)
            self.assertTrue(any(pixels(self.project())))
            p.tap('#mobileUndoBtn' if width <= 600 else '#undoBtn')
            self.assertFalse(any(pixels(self.project())))
            p.screenshot(path=OUT / f'touch-{width}.png')


if __name__ == '__main__':
    unittest.main(argv=['studio.py', *remaining], verbosity=2)
