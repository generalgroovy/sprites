# Pixel Forge

**A pixel-art and animation workbench in one HTML file.** Draw a sprite, animate a pose, or open a supported animation and edit its frames. Everything runs locally in the browser. No account, external library, API key or build step is required.

[Open the editor](https://generalgroovy.web.app/play/sprites/) · [User guide](docs/GUIDE.md) · [Learn and rebuild](LEARNING.md) · [Development](docs/DEVELOPMENT.md) · [Verification](docs/TESTING.md)

## Try a 30-second edit

1. Open the crystal example. Select frame 2, change **Hold** to 300 ms, and press **Space**.
2. Pause and choose **Clips** beside Loop. Name frames 2–5 **Float**. Press **Space** to preview just those poses.
3. Choose **Export → Animated PNG** and check **Frames**. Select Float or the whole timeline. The preview shows the size and duration.
4. Choose **Save** for a separate, editable project including layers, clips and timings.

**Ctrl/Cmd+K** searches tools, panels, timing and export commands. **?** opens help. On a narrow screen, tap the foreground color to open Paint or use **Panels**. Select a frame outside a clip to return to the full timeline.

## Workbench

| Area | What you can do |
| --- | --- |
| Canvas and tools | Draw mirrored strokes, sample, fill, select, move, use shapes, zoom and compare checker, dark or paper surfaces. Rulers and onion skin stay out of exports. |
| Motion | Duplicate and reorder frames, set individual holds, name overlapping clips and preview Loop, Ping-pong or Once. Amber marks the editing frame and blue marks playback. |
| Paint | Edit colors, palettes, layer order, visibility, opacity and blending. Layer settings apply across frames. |
| Generate | Start from six seeded, reproducible recipes. Each produces editable pixel layers. |
| Adjust | Transform pixels, change colors, resize or build a motion loop from one pose. |

## Keep the right file

| Output | Use |
| --- | --- |
| **Save** · `.spriteforge.json` | Resume editing with separate layers, frames, clips, palette and timing. |
| PNG | One visible frame, enlarged with nearest-neighbor sampling if requested. |
| APNG or GIF | One clip or the entire animation. APNG keeps partial transparency. GIF trades color fidelity for compatibility. |
| Sprite sheet + JSON | Game atlas with frame rectangles, holds, playback order and clip tags. |
| PNG frames + JSON | A sequence of individual images with timing and tags. |

**Open** reads projects, still images and sprite sheets. Browsers with a compatible native decoder can also import animated GIF, APNG or WebP as a single editable layer with frame holds. When decoding is unavailable the editor retains the still and sheet options.

Browser recovery is local to the current origin and may be cleared. If two tabs edit the same recovery slot, **Review recovery** lets you save your copy before resolving the conflict. Keep downloaded backups.

## Run or study

Open [index.html](index.html) directly or run `python -m http.server 8000 --bind 127.0.0.1` from this folder. Visit [localhost](http://127.0.0.1:8000/). The public copy is hosted on the portfolio's Firebase site. This repository's verification workflow runs tests only.

Canvases support 1–256 pixels per side, up to 128 frames, 16 layers and 64 clips. Frames and layers share 16 MiB of raw pixel storage. [Interchange limits and troubleshooting](docs/GUIDE.md#troubleshooting-and-limits)

For the architecture, start with [one stroke and one animation](LEARNING.md). For version **1.2.0**, see the [browser and performance report](docs/TESTING.md).
