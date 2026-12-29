# Rebuild Pixel Forge

Pixel Forge edits small RGBA images over time. One HTML file contains the interface, a document model, drawing algorithms, storage and binary encoders. It works offline. A browser supplies the DOM, Canvas 2D, typed arrays, animation clock, local database and download APIs. Python, Playwright and Pillow are development tools.

[Editor](index.html) · [User guide](docs/GUIDE.md) · [Run and test](docs/DEVELOPMENT.md) · [Evidence and limits](docs/TESTING.md)

## Read it in this order

Search for the function names inside [index.html](index.html). The implementation is enclosed in one function to keep mutable state private. Only the diagnostic interface is public.

| Start with | Follow it to | What to inspect |
| --- | --- | --- |
| The final 60 lines | `generateProject`, `syncUI`, `fitCanvas`, `tick`, `initStorage` | Startup, asynchronous recovery, preview and redraw |
| `blankProject`, `blankFrame` | `layer`, `cel`, `budget` | What owns each pixel and when memory is allocated |
| `pointerDown` | `pointerMove`, `finishPointer`, `record`, `travel` | One gesture, one Undo entry |
| `composite` | `renderMain`, `renderPreview`, `drawThumb` | Which drawing operations affect the artwork |
| `clipDialog`, `playbackOrder` | `startPlayback`, `tick`, `exportPlan` | How preview and export agree on timing |
| `serializeProject`, `validateProject` | `recoveryTransaction`, `handleFile`, `decodeTimeline` | Trust boundaries, file interchange and local recovery |
| `buildExport` | `encodePNG`, `encodeAPNG`, `encodeGIF`, `zipStore` | Encoding, metadata and byte order |
| `keydown`, `commandDialog` | Event handlers, markup and the embedded stylesheet | Shortcuts, discoverability, focus and small screens |

The starter appears immediately. A valid saved document can replace it once IndexedDB opens. If edits, a gesture or another incompatible interaction already began, the editor offers recovery review. An open dialog owns keyboard input. Outside the dialog, focused fields accept text and numbers. The render loop uses dirty flags to skip unnecessary draws.

## Model and ownership

```text
project     width, height, palette, loop, fps, layers[], frames[], clips[]
layer       id, name, visible, locked, opacity, blend
frame       id, name, duration (ms), cels[layerId] → Uint8ClampedArray
clip        name, from, to  (inclusive, zero-based frame positions)
view        activeFrame, activeLayer, currentClip, selection, pan, zoom
playback    playOrder[], playStep, playIndex, playTime
```

A cel contains one layer of one frame. Shared layer properties affect every frame. Layer IDs survive changes in stacking order. The red channel at `(x,y)` is byte `4 * (y * width + x)`, followed by green, blue and alpha. At 32 × 32, eight frames and three layers use 98,304 bytes of raw pixels. The document limit is 16 MiB. Canvas backing stores, JavaScript objects, history and exports consume additional memory.

## Trace one stroke

1. `canvasPoint` subtracts the canvas origin, pan and centering, then divides by zoom and floors the result. Device pixel ratio affects rendering separately.
2. `celSnapshot` copies the affected buffer and records its target, focus, selection and active clip. Pointer capture keeps a stroke connected when the cursor leaves the canvas.
3. `linePoints` interpolates pencil samples using integer Bresenham steps. `stamp` expands the brush and mirrors it. A seen set limits partial opacity to one application per pixel per gesture.
4. Rectangles and ellipses use a different path. Each brush row expands a horizontal run. A difference array records +1 at its start and −1 just past its end. Row prefix sums recover coverage. Mirrored coverage is combined before writing the selected pixels once. For example, intervals [1,3] and [3,4] give counts [0,1,1,2,1]. Pixel 3 still receives a single coat.
5. `invalidate(activeFrame)` drops only that cached composite. `requestRender` schedules canvas and preview work. Each composite blends visible cels bottom up. Rulers, onion skin, grid and cursors are added only in the editor view.
6. On release, unchanged pixels consume no history. A changed cel produces one record. Escape, capture loss or interruption restores the prior state. A committed edit schedules recovery.

Structural edits use a full snapshot through `edit`. Undo and Redo capture the inverse before restoring the saved target, even if the user moved to a different layer. Eviction removes distant entries while keeping the immediate return path. Raw pixel history shares 48 MiB across both stacks. A new edit discards Redo. For very large documents, tile deltas would save memory at the cost of more complex inverse operations.

## Trace one animation

Name frames **2–4** Jump and give them holds **110, 120, 130 ms**. The file stores `{ "name": "Jump", "from": 1, "to": 3 }`. Ping-pong plays indices `[1,2,3,2]`, lasting **480 ms**. Endpoints play once per cycle. `tick` subtracts elapsed holds and carries the remainder into the next frame. It caps long pauses to avoid skipping an entire sequence after a stall.

Clips share frame positions and may overlap. Selecting one changes the view. Creating one edits the project. Reordering swaps the poses occupying slots. Insertion and deletion shift or resize ranges. Reversing the timeline mirrors their endpoints. Replacing the whole timeline resets clips.

`exportPlan` validates dimensions and builds a scoped view over the source. The dialog estimates from the live project. Encoding uses a frozen copy. An exported Jump sheet contains three distinct cells, tag 0–2 and playback order [0,1,2,1]. Its APNG contains four timed images. PNG uses the single active frame. GIF quantizes colors, thresholds alpha and uses LZW. APNG preserves the rendered RGBA pixels and timing. ZIP stores UTF-8 metadata alongside image bytes.

## File and recovery boundaries

The version 1 file stores cels as Base64 strings. Older projects can omit `clips`. Validation checks sizes, IDs, timings, layer properties, byte counts and ranges before committing a replacement. A browser with a compatible `ImageDecoder` can turn an animated file into one flattened layer. Each decoded frame is drawn, read, and closed. Import commits once after complete success. Only an editable project preserves original layers and clip definitions.

Recovery stores typed arrays directly. A write reads the current token and conditionally replaces the record in the same IndexedDB transaction. If a different tab already wrote, the user can download this tab, open the browser copy or confirm replacement. Confirmation checks the token again. Closing a tab may interrupt pending writes. Keep downloaded backups.

## Run, inspect and modify

Open `index.html` or run `python -m http.server 8000 --bind 127.0.0.1` from the repository. Use a disposable browser profile for experiments. In DevTools, set breakpoints in `finishPointer`, `pushHistory` and `exportPlan`. Inspect the current state without editing it.

```js
PixelForge.getState()
PixelForge.diagnostics()
PixelForge.getProject().clips
PixelForge.runSelfTests().filter(test => !test.pass)
```

[Development instructions](docs/DEVELOPMENT.md) cover the Python environment, CI and checksum. [Core tests](tests/regression.py) independently decode exports, [workbench tests](tests/workbench.py) exercise the UI, [recovery tests](tests/recovery.py) coordinate competing pages and [studio tests](tests/studio.py) cross subsystem boundaries. [The benchmark](tests/benchmark.py) reports handler time and retained history bytes. Generated evidence stays in ignored `tests/artifacts/`.

| Change | Edit together | Verify |
| --- | --- | --- |
| Add a brush | Tool button, guide, shortcut and pointer dispatch | A stroke creates one Undo step, Escape restores pixels |
| Add a recipe | Recipe registry and `recipeFrame` | Same seed gives identical pixels and layers can be edited independently |
| Add a playback mode | Validation, control, `playbackOrder`, stopping logic and tag metadata | Compare preview indices with independently decoded export |
| Add a view guide | View state and `renderMain` | PNG bytes, serialized project and Undo depth stay unchanged |

## Rebuild in six small programs

1. Draw one pixel into a 4 × 4 array. At (2,1), bytes 24–27 must be the only bytes changed.
2. Add zoom, pointer capture and a line brush. Drag across nine pixels at 50% opacity. Each alpha must equal 128.
3. Add two layers, independent frame duplication and history. Change the copy, switch layers, Undo and Redo. Only the target cel may differ.
4. Add duration-based playback and clips. Reproduce the 480 ms example. Edit the frame visible at pause.
5. Serialize and validate, then add recovery. Reject a truncated cel without mutation. In two tabs, verify a stale edit cannot silently replace the other tab.
6. Implement PNG and an atlas first. Export three 4 × 4 frames with two columns and 1 px padding per side. The sheet must be 12 × 12 and cell 3 must start at (1,7). Add animated encoders last and compare decoded pixels using Pillow.
