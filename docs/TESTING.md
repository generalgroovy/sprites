# Pixel Forge 1.2.0 verification

Tested 29 December 2026 on Windows with Python 3.14, Playwright 1.57.0, Pillow 12.3.0 and headless Chrome 159.0.8154.113. See [reproduction instructions](DEVELOPMENT.md#verify).

## Baseline and acceptance

The starting point was [af9629c](https://github.com/generalgroovy/sprites/commit/af9629cced75cff772f12465dd729f57d614c5cd), the same HTML as the portfolio editor before this release. Its two existing browser suites passed 62 + 32 checks on loopback HTTP. The first core run hit a navigation timeout. The repeat used a longer browser startup allowance with identical assertions.

Goals were to preserve that coverage, protect competing recovery writes, support round trips for named motions, reduce per-gesture work and keep essential controls reachable on narrow displays.

| Local acceptance suite | Passed | Coverage |
| --- | ---: | --- |
| [Regression](../tests/regression.py) | 62/62 | Drawing, layers, timing, generators, browser downloads, independent PNG/GIF/APNG/ZIP decoding, invalid input and actual IndexedDB reload |
| [Workbench](../tests/workbench.py) | 32/32 | Actions, keyboard controls, reduced motion, byte-identical guide toggles, nine viewport sizes and no external application requests |
| [Recovery](../tests/recovery.py) | 9/9 | Competing tabs, confirmation races, legacy records, pending stroke/opacity edits, retry, blocked and unavailable storage |
| [Studio](../tests/studio.py) | 13/13 | Clip edits, Undo, metadata, scoped exports, native animation import, failure rollback, API isolation, shape coverage, playback targeting and touch emulation |
| **Total** | **116/116** | No uncaught page errors reported by the suites |

The first three suites used HTTP. Studio used the actual file URL. The tests used disposable browser contexts. Storage and decoder error cases deliberately induced failures. The tests verify handling of those events, without simulating a power failure.

## Measured differences

[The benchmark](../tests/benchmark.py) uses a 128 × 128 project with 64 single-layer frames, a filled rectangle, round 16 px brush and Mirror X. It measures the synchronous pointer-move handler in the browser. The median excludes the first of seven samples. The two versions were run consecutively in the same Chrome process.

| Measurement | 1.1.0 | 1.2.0 |
| --- | ---: | ---: |
| Median handler time, six samples | 526.25 ms | 2.05 ms |
| Incremental raw history bytes | 4,194,304 | 65,536 |
| Fitted starter sprite at 640 × 360 | 4 × 4 CSS px | 96 × 96 CSS px |

The history reduction is exact for this fixture. Timing excludes raster presentation, browser transport and scheduling. It varies with machine load. The final time samples after warm-up were 2.6, 2.1, 2.0, 3.4, 1.5 and 1.7 ms. The compact fit is a layout measurement on the 32 × 32 starter. The touch suite also checks a minimum 3× zoom for a 32 × 32 document at 320 × 640, 390 × 844, 640 × 360 and 844 × 390.

During development a separate differential check compared the new shape coverage with the original implementation in 2,000 deterministic cases. Rectangle and ellipse RGBA buffers agreed in all cases. The committed studio suite independently computes the union of brush stamps for a mirrored, selected, partially transparent ellipse.

## Remaining limits

These runs do not establish Firefox or Safari compatibility, physical touch or pen quality, complete accessibility conformance, subjective usability, or recovery after a browser crash. Native GIF and APNG import were checked in Chrome. Animated WebP depends on browser decoding support and was not in the local acceptance fixtures. The [GitHub workflow](../.github/workflows/verify.yml) reports Linux Chromium results independently.

## Tested editor digest

```text
2084417eb848aadec5b192ab84f0369a6cff4fa33f3075e9cca5c0d084d12137  index.html
```
