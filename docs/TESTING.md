# Pixel Forge verification

## 1.4.0 elemental impact

On Windows with Playwright Chromium 143.0.7499.4, the [regression](../tests/regression.py), [workbench](../tests/workbench.py) and [studio](../tests/studio.py) checks passed 63/63, 32/32 and 16/16 respectively. The new recipe adds one internal determinism check and three cross-feature tests. Run `python tests/studio.py -k impact` for the focused browser checks.

- Use the Generate panel, reject an oversized clip set before replacement, confirm the valid one and restore the previous project with Undo.
- Decode a real sheet ZIP. Verify six clip ranges, eight distinct poses per clip, six distinct silhouettes at contact, nonempty contact layers, transparent cell edges and the eight individual holds.
- Compare still, two-frame, three-frame and eight-frame contact poses. Vary the seed, palette and motion. Reject malformed or oversized sets without mutating the document.

Two [command-line builds](DEVELOPMENT.md#rebuild-the-impact-atlas) of the 32 × 32 seed 42 asset matched byte for byte across the PNG, metadata and source project on this browser. The PNG SHA-256 was `7d213e4ea700d880439088677a96ebe9c78a8dc32a5c9e9380c6997dfe077e5f`. Compare decoded pixels when changing encoders. Distinct masks at full resolution do not establish that players can identify each effect during combat.

## 1.3.0 baseline

Tested 29 December 2026 on Windows. The development environment used Python 3.14, Playwright 1.57.0 and Pillow 12.3.0. See [reproduction instructions](DEVELOPMENT.md#verify) and [Linux CI](https://github.com/generalgroovy/sprites/actions/workflows/verify.yml).

## Baseline and acceptance

The starting point was [4f06584](https://github.com/generalgroovy/sprites/commit/4f06584b97dfacdb0bbf88d0373f56ec6ed47f83), identical to the HTML served by the portfolio editor before this release. The four original suites passed all 116 checks on a clean copy. This iteration adds 25 browser tests. Passing requires the existing workflows to remain usable, stored versions to survive conflicts, links to survive reload and shared gestures to be undoable as one edit.

| Local acceptance suite | Passed | Coverage |
| --- | ---: | --- |
| [Regression](../tests/regression.py) | 62/62 | Drawing, layers, timing, generators, browser downloads, independent PNG/GIF/APNG/ZIP decoding, invalid input and actual IndexedDB reload |
| [Workbench](../tests/workbench.py) | 32/32 | Actions, keyboard controls, reduced motion, byte-identical guide toggles, nine viewport sizes and no external application requests |
| [Recovery](../tests/recovery.py) | 9/9 | Competing tabs, confirmation races, legacy records, pending stroke/opacity edits, retry, blocked and unavailable storage |
| [Studio](../tests/studio.py) | 13/13 | Clip edits, Undo, metadata, scoped exports, native animation import, failure rollback, API isolation, shape coverage, playback targeting and touch emulation |
| [Library](../tests/library.py) | 9/9 | Search, escaped titles, backup downloads, version history, Trash, stale writes, aborted updates, corrupt records, denied storage and narrow layouts |
| [Linked cels](../tests/linked.py) | 6/6 | Visible peer updates, history across layers, cancelled previews, unlink, duplication, transforms, resize, crop, file and browser reload, malformed groups |
| [Multi-frame editing](../tests/multiframe.py) | 10/10 | Ranges, modifiers, keyboard focus, touch, hold, clip boundaries, atomic strokes, fill boundaries, transforms, layers and pixel allocation |
| **Total** | **141/141** | Counts named checks, including the original coverage. |

The browser runs used disposable profiles. Local checks included Chrome 159.0.8154.113 and Playwright's Chromium 143.0.7499.4 headless shell. Regression, workbench, library and recovery use loopback HTTP. Studio, linked and multi-frame tests default to the file URL. The linked suite was also run on HTTP. Storage and decoder error cases deliberately induced failures. Two tests in the first Chromium library pass timed out during navigation or a pending database write. The full retry passed with 60 seconds allowed for navigation and 30 seconds for asynchronous assertions. All content checks stayed in place. The tests do not simulate a power failure.

## Measured differences

| Fixture | 1.2.0 | 1.3.0 |
| --- | ---: | ---: |
| Named library entries retained separately from working recovery | 0 | Multiple, subject to browser storage |
| Versions retained per named entry after six saves | 0 | 5, versions 2–6 |
| Drawing buffers for 64 equal 128 × 128 poses on one layer | 4,194,304 bytes | 65,536 bytes once explicitly linked |
| Gestures to add a common mark on three independent poses | 3 | 1 with Draw on selected |
| Automated acceptance checks | 116 | 141 |

| Single-frame shape benchmark | 1.2.0 | 1.3.0 |
| --- | ---: | ---: |
| Median of five run medians | 2.10 ms | 2.25 ms |
| Incremental history per stroke | 65,536 bytes | 65,536 bytes |

The allocation test starts with 64 independent arrays, links them, and checks that Undo restores the original allocation. It counts bytes for distinct RGBA buffers in the current document. The 64× reduction excludes Undo history, composites, thumbnails, JS objects and downloaded files. Every frame still has complete pixel data in version 1 JSON. The 16 MiB logical budget is unchanged.

A second fixture paints three selected 4 × 4 cels, two sharing one drawing. One 50% stroke adds **128 bytes** of raw history, two 64-byte copies. Alpha is 128 in every targeted transparent pixel. Applying the same stroke twice to a shared pixel would yield 192. Another test uses a wall of pixels present in just one frame to check that each flood fill stops at its own boundary.

[The benchmark](../tests/benchmark.py) measures the synchronous pointer-move path. It excludes raster presentation, browser transport and scheduling. Use the same browser and run both HTML files together. Timing varies with machine load. The fixture uses 64 independent 128 × 128 poses and a filled rectangle with a 16 px round brush and horizontal mirroring. Each run takes the median of six samples after one warm-up. In one Chromium 143 process, the five run medians were 2.15, 2.10, 2.00, 2.90 and 1.80 ms on 1.2.0 and 3.15, 2.15, 2.25, 2.65 and 1.45 ms on 1.3.0. The distributions overlap. This small sample does not establish a speedup.

Opaque painting now writes RGBA directly. A separate development comparison with the previous blend loop covered 256 starting alpha values, 256 color variations, four brush opacities and both paint and erase. All 524,288 cases matched on bytes and the changed flag.

The [1.2.0 measurements](https://github.com/generalgroovy/sprites/blob/4f06584b97dfacdb0bbf88d0373f56ec6ed47f83/docs/TESTING.md#measured-differences) remain available for the earlier shape algorithm.

## Remaining limits

These runs do not establish Firefox or Safari compatibility, physical touch or pen quality, complete accessibility conformance, subjective usability, or recovery after a browser crash. Native GIF and APNG import were checked in Chrome. Animated WebP depends on browser decoding support and was not in the local acceptance fixtures. The [GitHub workflow](../.github/workflows/verify.yml) reports Linux Chromium results independently.

## Tested editor digest

```text
edcff949da6d62e106293f7ed614b370a848c830717f760cdcb3075e507c4c09  index.html
```
