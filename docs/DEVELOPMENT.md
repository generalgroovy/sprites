# Develop Pixel Forge

[Overview](../README.md) · [Architecture and rebuild path](../LEARNING.md) · [Verification](TESTING.md)

## Execute

Open `index.html`. The app has no package installation or compilation step. For storage tests and browser debugging, serve the repository on a local origin.

```sh
python -m http.server 8000 --bind 127.0.0.1
```

Open [the local editor](http://127.0.0.1:8000/). A downloaded file and an HTTP origin use different recovery storage. Use a disposable browser profile for manual recovery experiments.

## Verify

Python is only needed for development. Create a virtual environment outside the tracked files, activate it, and run these commands from the repository root.

```sh
python -m pip install -r tests/requirements.txt
python -m playwright install chromium
python tests/regression.py
python tests/workbench.py
python tests/recovery.py
python tests/studio.py
python tests/library.py
python tests/linked.py
python tests/multiframe.py
python tests/benchmark.py
```

The scripts accept `--chromium PATH`. The first three prefer `/usr/bin/chromium` when available. The others use Playwright's browser unless a path is supplied. The first two suites also accept `--embedded` for restricted environments, which omits real-origin recovery coverage. Recovery and library tests start a loopback server. Studio, linked and multiframe default to the local file. These three and the library tests accept `--url URL` for deployed checks with disposable contexts. Native animation import checks require an engine with GIF and PNG ImageDecoder support.

Test artifacts stay in ignored `tests/artifacts/`. The GitHub workflow verifies the digest, installs development tools and runs the seven acceptance suites. Benchmark timings are observations and do not gate merges. For a side-by-side run, give the benchmark two paths to different versions of the standalone HTML.

## Rebuild the impact atlas

After the test setup, run the [export script](../scripts/export-impact.py) from the repository root.

```sh
python scripts/export-impact.py --out tests/artifacts --seed 42
python tests/studio.py -k impact
```

The script opens the local editor in a disposable Chromium profile. It uses the same generation, project validation, compositing and sheet export as the UI. The output folder receives `hex-impact.png`, `hex-impact.json` and an editable `hex-impact.spriteforge.json`. Repeating the command replaces those three files. Keep manual edits in a separate folder. Set `--scale 4` in a separate output directory to rebuild the [README preview](impact.png). Use `--chromium PATH` for a local browser executable.

The default 32 × 32 clips share a center at (16, 16). Rows are Fire, Water, Air, Earth, Light and Dark. Read inclusive ranges from `meta.frameTags` and individual holds from `frames[i].duration` in milliseconds. One animation takes 540 ms. Stop drawing when the last hold ends.

## Design rules

- Keep runtime CSS, SVG controls, JavaScript and encoders embedded. Use platform feature detection and retain fallbacks.
- Each frame references one typed array per layer ID. Only members of a same-layer link share a drawing. File version 1 accepts optional `links` and `clips`. The exposed editor interface is 1.4.0. Use `getState().selectedFrames` for sorted zero-based indices, `linkedFrames` for the current drawing's owners and `batchDraw` for explicit multi-paint mode.
- Snapshot the document for structural changes. Use `celSnapshot` for gestures with known targets. Write through existing buffers and process each unique drawing once. Preserve contiguous history when evicting entries. Invalidate the affected composite or clear the cache for broad changes.
- A clip addresses inclusive timeline positions. Do not copy pixels when selecting a range. Use `playbackOrder` and `exportPlan` for playback and export calculations.
- Guides belong in `renderMain`. Only visible layer composites enter exports. Always decode external files into temporary buffers before applying one undoable change.
- Keep command search, keyboard and buttons on the same guarded operations. Check focus, visible labels, reduced motion and discoverability at 320 × 640 and 640 × 360.
- Commit recovery only after a gesture ends. Compare and write the recovery token inside the same transaction. Use an explicit user choice on conflict.
- Keep library metadata and immutable version keys separate from recovery. Check revision and name collisions before writes in the same transaction. Resolve only on completion. Verify that aborting an update leaves both old metadata and document intact.

## Release

The editor and checksum use LF on every platform. Regenerate the digest after changing the runtime.

```sh
python -c "import hashlib,pathlib; p=pathlib.Path('index.html'); pathlib.Path('SHA256SUMS.txt').write_bytes((hashlib.sha256(p.read_bytes()).hexdigest()+'  index.html\\n').encode())"
git diff --check
```

The live editor uses a separately managed portfolio build. Its reviewed demo overlay pins the source revision and SHA-256. Retain the immutable snapshot. Update the overlay and manifest, build into a fresh staging directory, compare the full site to the current live release, and publish the intended hosting target only. Verify the served HTML digest, launch route and browser workflow after publication. A successful CI run alone does not publish the editor.

## Reference decisions

[Aseprite's tag model](https://aseprite.org/docs/tags/) informed named motions on one timeline. [Sprite sheet conventions](https://aseprite.org/docs/sprite-sheet/) informed the explicit grid, margins and export scope. [Piskel's live preview](https://www.piskelapp.com/) reinforced the value of previewing while editing. Pixel Forge retains a portable file, deterministically generated layers and browser-native processing. See MDN on [transaction lifetime](https://developer.mozilla.org/en-US/docs/Web/API/IDBTransaction), [storage eviction](https://developer.mozilla.org/en-US/docs/Web/API/Storage_API/Storage_quotas_and_eviction_criteria), [ImageDecoder](https://developer.mozilla.org/en-US/docs/Web/API/ImageDecoder) and [frame timing units](https://developer.mozilla.org/en-US/docs/Web/API/VideoFrame/duration).

[Aseprite's linked cels](https://aseprite.org/docs/linked-cels/) informed the shared-drawing model. Pixel Forge adds source selection and a replacement count when linking already-painted poses. The [WAI-ARIA listbox pattern](https://www.w3.org/WAI/ARIA/apg/patterns/listbox/) informed the separation of timeline focus and membership. Touch users get the same choices in the frame panel.

[Piskel’s storage design](https://github.com/piskelapp/piskel/blob/master/docs/specs/save-and-storage.md) informed the distinction between editable downloads, local copies and recovery. The implementation uses [IndexedDB transactions](https://developer.mozilla.org/en-US/docs/Web/API/IndexedDB_API/Using_IndexedDB) and [structured cloning](https://developer.mozilla.org/en-US/docs/Web/API/Web_Workers_API/Structured_clone_algorithm) to persist each independent project with its internal shared references.
