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
python tests/benchmark.py
```

The scripts accept `--chromium PATH`. The first three prefer `/usr/bin/chromium` when available. The final two use Playwright's browser unless a path is supplied. The first two suites also accept `--embedded` for restricted environments, which omits real-origin recovery coverage. Recovery checks require HTTP. Studio tests default to the local file and can target a deployed editor via `--url URL` in isolated contexts. Native animation import checks require an engine with GIF and PNG ImageDecoder support.

Test artifacts stay in ignored `tests/artifacts/`. The GitHub workflow verifies the digest, installs development tools and runs the four acceptance suites. Benchmark timings are observations and do not gate merges. For a side-by-side run, give the benchmark two paths to different versions of the standalone HTML.

## Design rules

- Keep runtime CSS, SVG controls, JavaScript and encoders embedded. Use platform feature detection and retain fallbacks.
- A frame owns one independent typed array per layer ID. Layer settings belong to the full project. Version 1 accepts an optional `clips` array. The exposed editor interface is 1.2.0.
- Snapshot the document for structural changes. Use `celSnapshot` only when a gesture touches exactly one known buffer. Preserve contiguous history when evicting entries. Invalidate the affected composite or clear the cache for broad changes.
- A clip addresses inclusive timeline positions. Do not copy pixels when selecting a range. Use `playbackOrder` and `exportPlan` for playback and export calculations.
- Guides belong in `renderMain`. Only visible layer composites enter exports. Always decode external files into temporary buffers before applying one undoable change.
- Keep command search, keyboard and buttons on the same guarded operations. Check focus, visible labels, reduced motion and discoverability at 320 × 640 and 640 × 360.
- Commit recovery only after a gesture ends. Compare and write the recovery token inside the same transaction. Use an explicit user choice on conflict.

## Release

The editor and checksum use LF on every platform. Regenerate the digest after changing the runtime.

```sh
python -c "import hashlib,pathlib; p=pathlib.Path('index.html'); pathlib.Path('SHA256SUMS.txt').write_bytes((hashlib.sha256(p.read_bytes()).hexdigest()+'  index.html\\n').encode())"
git diff --check
```

The live editor uses a separately managed portfolio build. Its reviewed demo overlay pins the source revision and SHA-256. Retain the immutable snapshot. Update the overlay and manifest, build into a fresh staging directory, compare the full site to the current live release, and publish the intended hosting target only. Verify the served HTML digest, launch route and browser workflow after publication. A successful CI run alone does not publish the editor.

## Reference decisions

[Aseprite's tag model](https://aseprite.org/docs/tags/) informed named motions on one timeline. [Sprite sheet conventions](https://aseprite.org/docs/sprite-sheet/) informed the explicit grid, margins and export scope. [Piskel's live preview](https://www.piskelapp.com/) reinforced the value of previewing while editing. Pixel Forge retains a portable file, deterministically generated layers and browser-native processing. See MDN on [transaction lifetime](https://developer.mozilla.org/en-US/docs/Web/API/IDBTransaction), [storage eviction](https://developer.mozilla.org/en-US/docs/Web/API/Storage_API/Storage_quotas_and_eviction_criteria), [ImageDecoder](https://developer.mozilla.org/en-US/docs/Web/API/ImageDecoder) and [frame timing units](https://developer.mozilla.org/en-US/docs/Web/API/VideoFrame/duration).
