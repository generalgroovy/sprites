# Pixel Forge

**A pixel-art and animation workbench in one HTML file.** Draw a sprite, animate a pose, or open a supported animation and edit its frames. Everything runs locally in the browser. No account, external library, API key or build step is required.

[Open the editor](https://generalgroovy.web.app/play/sprites/) · [User guide](docs/GUIDE.md) · [Learn and rebuild](LEARNING.md) · [Development](docs/DEVELOPMENT.md) · [Verification](docs/TESTING.md)

## Try a shared background

1. On the crystal example, choose **Shadow** in Layers. Select frame 1, then Shift-click frame 4. On touchscreens choose **Frames…** and select a range.
2. Open **4 selected → Link cels…**. Choose frame 1 as the source, review the replacement count and confirm. Draw a dot on the shadow layer. It appears on all four frames. Undo removes it everywhere in one step.
3. Choose the **Crystal** layer and open **4 selected → Draw on selected**. Paint a highlight once across four different poses. Press **Escape** to stop drawing together.
4. Save a named copy in **Library**. Use **Save** for an editable backup file. Export artwork or animation when ready.

**Ctrl/Cmd+K** searches tools, panels, timing and export commands. **?** opens help. On a narrow screen, tap the foreground color to open Paint or use **Panels**. Select a frame outside a clip to return to the full timeline.

## Workbench

| Area | What you can do |
| --- | --- |
| Canvas and tools | Draw mirrored strokes, sample, fill, select, move, use shapes, zoom and compare checker, dark or paper surfaces. Rulers and onion skin stay out of exports. |
| Motion | Select ranges or individual frames, adjust holds, reverse poses, duplicate and delete. Name overlapping clips for playback and export. |
| Paint | Edit colors, palettes, layer order, visibility, opacity and blending. Link a drawing across frames or paint on independent poses together. |
| Generate | Start from seven seeded recipes, including a set of six elemental impacts. Each produces editable pixel layers. |
| Adjust | Transform pixels, change colors, resize or build a motion loop from one pose. |

## Make a spell impact

Open [index.html](index.html) and choose **Generate → Elemental impact**. Select one element to customize its colors, or **All six · atlas** for a set of matching effects. At 32 × 32 with eight frames each, the result is 48 editable poses. Choose **Clips** to play one effect, or export the whole sheet in eight columns.

![Six rows of eight pixel poses showing rising flame, splashing water, curling wind, stone spires, a flash and an implosion](docs/impact.png)

[Edit and export a clip](docs/GUIDE.md#generate-a-starting-point) · [Rebuild the game atlas](docs/DEVELOPMENT.md#rebuild-the-impact-atlas)

## Keep the right file

| Output | Use |
| --- | --- |
| **Library** · Ctrl/Cmd+Shift+S | Keep named projects and the latest five versions of each in this browser. Search, rename or recover items from Trash. |
| **Save** · `.spriteforge.json` | Resume editing with separate layers, frames, links, clips, palette and timing. |
| PNG | One visible frame, enlarged with nearest-neighbor sampling if requested. |
| APNG or GIF | One clip or the entire animation. APNG keeps partial transparency. GIF trades color fidelity for compatibility. |
| Sprite sheet + JSON | Game atlas with frame rectangles, holds, playback order and clip tags. |
| PNG frames + JSON | A sequence of individual images with timing and tags. |

**Open** reads projects, still images and sprite sheets. Browsers with a compatible native decoder can also import animated GIF, APNG or WebP as a single editable layer with frame holds. When decoding is unavailable the editor retains the still and sheet options.

Opening a library entry is undoable and replaces the working recovery slot. Save your current work first. Both library and recovery are local to the current origin and may be cleared. If two tabs edit the same recovery slot, **Review recovery** lets you save your copy before resolving the conflict. Keep downloaded backups.

## Run or study

Open [index.html](index.html) directly or run `python -m http.server 8000 --bind 127.0.0.1` from this folder. Visit [localhost](http://127.0.0.1:8000/). The public copy is hosted on the portfolio's Firebase site. This repository's verification workflow runs tests only.

Canvases support 1–256 pixels per side, up to 128 frames, 16 layers and 64 clips. The 16 MiB limit counts each frame and layer even for linked drawings. [Interchange limits and troubleshooting](docs/GUIDE.md#troubleshooting-and-limits)

For the architecture, start with [one stroke and one animation](LEARNING.md). See the [verification notes](docs/TESTING.md) for the **1.4.0** impact recipe and previous browser and performance results.
