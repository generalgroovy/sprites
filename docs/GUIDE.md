# Using Pixel Forge

[Back to the editor overview](../README.md)

## Create, draw, animate

Start with the example or **New**. Small canvases, such as 16 × 16 or 32 × 32, are useful for learning. **Open** accepts image files, sprite sheets and saved projects. Dropping a file onto the workspace also imports it.

Choose a tool on the left and a color in **Paint**. Right-click uses the secondary color. Hold **Alt** to sample. **Mirror X / Y** reflect strokes. Hold **Shift** to constrain shapes or lines. Shift-click with Pencil connects to the previous point.

**Duplicate frame** copies all layers into an independent frame. Change that pose and press **Space**. **Onion skin** shows the previous pose in red and the next in blue. These visual guides stay out of exported artwork.

**Hold** is the selected frame's duration in milliseconds. A hold of 100 ms is one tenth of a second. **Set FPS** assigns the same duration to every frame and replaces individual holds. Search for “Set animation FPS” to set a value when the compact timeline hides that field. Changes are undoable.

Drag frames to reorder them, or search for **Move frame earlier / later**. Select a frame and choose **Edit frame** to change its name, hold or position. Loop, Ping-pong and Once control playback. Animation exports use the selected mode. Sheets and frame ZIPs keep timeline order.

## Name a motion with Clips

1. Select the first pose. Choose **Clips** beside Loop. If clips already exist, choose **New clip**.
2. Enter a unique name and first and last frame numbers. Both endpoints are included. Check the preview strip and duration, then choose **Create clip**.
3. Press **Space** to play. The previous and next buttons or comma and period step within the clip. Choose **Clips → All frames** or select an outside frame to leave it.
4. Choose **Export**, pick a multi-frame format, then choose a clip or **All frames**. Check the size estimate before exporting. A single PNG always uses the current pose.

Clips share artwork, holds and playback mode. They can overlap. **Clips → Edit** lets you rename, resize or remove a clip. Removing a clip preserves every frame. Saving a project keeps clip definitions. Selecting a clip is temporary.

Reordering changes which poses occupy the range. Insertion inside a clip grows it. Adding just after the selected clip’s last pose extends it. Deleting a frame shortens affected clips and removes any single-frame clip that loses its only pose. Reversing the timeline mirrors the ranges. Generating a replacement timeline clears them. Undo restores these changes.

**Set FPS** and adjustments marked **All frames** still apply to the entire project. Clips limit playback and export. A frame's **Hold** affects all clips that include it.

## Import files

Open a saved project for the complete editable document. A still can become a new layer on the current frame or a new single-frame project. Sprite sheets are sliced left to right, then top to bottom. Enter cell size, outer margin, gap and optional starting cell and count. Starting cells use zero-based numbering.

If the browser detects multiple frames, **Import animation** opens a new project with one editable layer. The browser decodes GIF, APNG or WebP when supported. Each frame can be scaled or palette-mapped. Timings use decoded milliseconds, rounded and clamped to 10–10,000 ms. Finite repeats other than Once become Loop. Pixel Forge retains your previous project until decoding finishes. A failed import keeps it unchanged.

## Work with layers and selections

Each frame contains independent pixels for each layer. Layer names, order, visibility, opacity and blend mode belong to the entire animation. Show and unlock a layer before painting. Double-click its name to rename it.

**Select (M)** draws a rectangle. Copy/cut/paste affect the active layer, using the editor's own pixel clipboard. **Move (V)** moves that selection, or the whole active cel when there is no selection. Arrow keys nudge one pixel. Shift+arrows nudge ten. Escape cancels a stroke or deselects.

**Crop selection** crops every frame and layer. **Resize canvas** can pad/crop or scale with nearest-neighbor sampling. Rotation stays within the selected bounds. Non-square areas may clip.

## Generate a starting point

**Generate** includes Crystal, Slime, Flame, Robot, Orbit and Sapling. Choose colors, a seed, frame count and motion amount. The same parameters reproduce the same pixels. Set one frame for a still sprite.

Generation replaces the timeline with editable sprite, detail and shadow layers. It asks for confirmation. Undo restores the previous work. Save a project first to keep it permanently. There are no AI prompts or network generation services.

Under **Adjust → Make a motion loop**, float, bounce, shake, spin or pulse the current pose. Only the active layer moves. Other layers stay still. This replaces the timeline and ignores a selection. It is also undoable.

## See the artwork clearly

Canvas **Checker / Dark / Paper** surfaces help inspect transparent or dark pixels. Rulers stay aligned with project coordinates while zooming and panning. Grid, rulers, onion skins, selection outlines and canvas surfaces never enter exports.

**Focus workspace** hides the inspector to enlarge the canvas. Tools and timeline remain available. Selecting a panel through **Find an action** restores it. On narrow screens, **Panels** opens properties, and the drawer has its own close button.

The live preview has independent scale, background and tiled-preview controls. Reduced-motion settings freeze automatic recipe previews. An animation you explicitly play still runs.

## Save and export

**Save** downloads a `.spriteforge.json` project with layers, frames, palette, timings and playback mode. Reopen it with **Open** to continue editing. The amber dot beside Save marks changes since the latest project download in this session. It is not proof that an earlier backup still exists.

**Recovery saved** means a copy is in this browser on this site. Closing a tab too quickly can interrupt a pending save. Download backups regularly.

If another tab saves first, **Review recovery** appears in the status bar. Use **Save this tab to file** before choosing between copies. **Open recovery** opens the other version and can be undone. **Replace recovery** asks for confirmation and rechecks the other version. Cancel keeps your current edits with recovery paused. **Retry recovery** appears after a failed write. Keep one active editor when possible, especially if an older version remains open.

| Export | Best use | Important detail |
| --- | --- | --- |
| PNG | A single sprite | Current frame's visible composite. |
| Sprite sheet + atlas | Import into a game | ZIP includes PNG and JSON coordinates, names, clip tags, timing and playback order. |
| GIF | Sharing an animation | Up to 255 opaque colors plus transparency. Partial alpha is thresholded, timing rounds to 10 ms. |
| APNG | Full-color animation | Preserves RGBA, including partial transparency. |
| PNG frames | Another editing pipeline | ZIP includes individual frames and timing JSON with clip tags. |

The sheet preview displays the chosen grid. Other multi-frame previews show the first exported pose. GIF and APNG timing follows the playback mode. Sheet tags use zero-based positions relative to the exported frames. Pixel scale uses nearest-neighbor enlargement. Transparent exports remain transparent regardless of the canvas surface. Choose a solid export matte explicitly when needed. Hidden layers are omitted. Layer opacity and blending are included. Save the editable project separately because image exports flatten the layers.

## Everyday shortcuts

Use Cmd instead of Ctrl on macOS. Shortcuts do not activate while typing in fields.

| Action | Key |
| --- | --- |
| Find an action | Ctrl+K |
| Pencil / eraser / fill / sample | B / E / G / I |
| Line / rectangle / ellipse | L / U / O |
| Select / move / pan | M / V / H |
| Play / pause | Space |
| Previous / next frame | , / . |
| Duplicate / blank frame | Alt+D / Alt+N |
| Undo / redo | Ctrl+Z / Ctrl+Shift+Z |
| Save / open / export | Ctrl+S / Ctrl+O / Ctrl+E |
| Select all / deselect | Ctrl+A / Escape |
| Copy / cut / paste | Ctrl+C / Ctrl+X / Ctrl+V |
| Fit / actual pixels | F / 1 |
| Zoom / brush size | + and − / [ and ] |
| Swap colors / onion skin / grid | X / Q / Ctrl+G |
| Help | ? or F1 |

Scroll zooms at the pointer. Middle-drag pans. On touchscreens, use Pan and the zoom buttons. Multi-touch pinch is not implemented.

## Troubleshooting and limits

**Nothing draws.** Check that the selected layer is visible and unlocked, check brush opacity, and clear any unintended selection. The status hint explains locked or hidden layers.

**Only still import is offered.** This browser may lack a compatible native decoder. Full animation import is limited to 128 frames and 32 megapixels summed across the source frames. Use a sprite sheet or saved project if needed.

**The animation looks different after export.** GIF reduces colors and alpha. Use APNG for full RGBA. PNG exports only the current frame. Layer visibility and opacity affect exports. Editor guides do not.

**Recovery is unavailable.** Save still downloads a project. Browser privacy settings, storage eviction, private browsing and site changes can affect recovery. Local files and the hosted page do not share recovery storage.

**A limit is reached.** Canvases are 1–256 pixels per side. Up to 128 frames and 16 layers share a 16 MiB raw-pixel budget. Each project can have 64 clips with unique names up to 48 characters. Undo and Redo share up to 80 steps within a 48 MiB pixel budget. Large exports are capped at 32 megapixels. Reduce dimensions, frames, layers or export scale.

Native Aseprite/PSD files, skeletal rigging, audio and video export are not supported.
