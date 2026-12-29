# Using Pixel Forge

[Back to the editor overview](../README.md)

## Create, draw, animate

Start with the example or **New**. Small canvases, such as 16 × 16 or 32 × 32, are useful for learning. **Open** accepts image files, sprite sheets and saved projects. Dropping a file onto the workspace also imports it.

Choose a tool on the left and a color in **Paint**. Right-click uses the secondary color. Hold **Alt** to sample. **Mirror X / Y** reflect strokes. Hold **Shift** to constrain shapes or lines. Shift-click with Pencil connects to the previous point.

**Duplicate frame** copies all layers into an independent frame. Change that pose and press **Space**. **Onion skin** shows the previous pose in red and the next in blue. These visual guides stay out of exported artwork.

**Hold** sets the duration in milliseconds for every selected frame. **Mix** means the holds differ. A hold of 100 ms is one tenth of a second. **Set FPS** assigns the same duration to every frame and replaces individual holds. Search for “Set animation FPS” to set a value when the compact timeline hides that field. Changes are undoable.

Drag frames to reorder them, or search for **Move frame earlier / later**. Select a frame and choose **Edit frame** to change its name, hold or position. Loop, Ping-pong and Once control playback. Animation exports use the selected mode. Sheets and frame ZIPs keep timeline order.

## Select and edit frames

Click one frame to work on it alone. **Shift-click** selects a continuous range. **Ctrl/Cmd-click** adds or removes individual frames. The light tile is the current pose. Amber outlines mark other members. With focus on a frame, Shift+Left/Right extends or shrinks the range, Ctrl/Cmd+A selects the timeline and Enter edits that pose.

Open **Frames…** beside Edit frame or press **Shift+F**. The button changes to show the selection, link count or active drawing mode. Tap thumbnails to toggle individual poses. Use **From**, **to** and **Select range** for longer animations. Closing the panel keeps the selection.

| Goal | Use |
| --- | --- |
| Change timing | Enter a Hold and choose **Apply hold**, or change Hold in the timeline. Linked cels retain their own frame timing. |
| Paint the same gesture onto different poses | **Draw on selected** applies pencil, eraser, shapes, flood fill, movement, nudging, paste and clear to the active layer. Each fill follows its own boundaries. Each gesture takes one Undo step. |
| Stop drawing together | Press **Escape** after the gesture. Clicking one frame, changing the frame set or switching layers also stops this mode. The amber **Draw ×N** label indicates when it is on. |
| Transform an area | Draw a pixel rectangle with **M** if needed, then use the panel's flips or rotation. **More edits…** opens Adjust with **Selected frames** as its scope. Check this field before applying an adjustment. |
| Change the sequence | **Duplicate** inserts independent copies after the last pick. **Reverse poses** reverses picked slots only. **Delete…** removes the chosen frames across all layers after confirmation and drops empty clips. At least one frame stays. |
| Preview a range | Choose consecutive frames and **Create clip…**. A selection alone leaves playback and export scope unchanged. Pausing with several frames selected preserves the editing position. |

The ordinary duplicate, delete and frame editor buttons beside the timeline act on the current pose. The timeline's reverse button reverses the whole sequence. Use the frame panel for selected operations.

## Link cels

A cel is one layer in one frame. **Link cels…** lets several frames use one drawing, useful for a background, a shadow or a held expression.

1. Choose a visible, unlocked layer and select two or more frames.
2. Open the frame panel, choose **Link cels…** and select the drawing to keep. Check the preview and replacement count before confirming. The other selected drawings on this layer will be replaced. Undo restores them.
3. The chain badge shows the first frame of the linked group. Editing any member also changes linked frames outside the selection. This includes clear, cut and transformations. A shared drawing is processed once even when several members are selected.
4. To change one pose alone, select that frame and choose **Linked ×N → Unlink**. The pixels stay the same until you edit them. Unlink on a selection releases each selected member. Other linked frames keep sharing.

**Example** — Link frames 1 and 3. Select 1–2 and flip horizontally. Frame 3 follows frame 1. Change Hold on 1–2 and frame 3 keeps its previous duration. Layers, frame names and timing remain independent of links. Duplicating a layer preserves links inside the copy and separates it from the original. Merge keeps only links shared by both layers.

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

Frames start with independent drawings on each layer. Layer names, order, visibility, opacity and blend mode belong to the entire animation. Show and unlock a layer before painting. Double-click its name to rename it.

**Select (M)** draws a rectangle. Copy and cut read the current drawing on the active layer into the editor clipboard. Paste follows the drawing mode. **Move (V)** moves that selection, or the whole active cel when there is no selection. With focus on the canvas, arrow keys nudge one pixel. Shift+arrows nudge ten. Escape first cancels an active gesture. Subsequent presses stop drawing together, clear the rectangle, then collapse the frame set.

**Crop selection** crops every frame and layer. **Resize canvas** can pad/crop or scale with nearest-neighbor sampling. Rotation stays within the selected bounds. Non-square areas may clip.

## Generate a starting point

**Generate** includes Crystal, Slime, Flame, Robot, Orbit, Sapling and Elemental impact. Choose colors, a seed, frame count and motion amount. The same parameters reproduce the same pixels. Set one frame for a still sprite.

Generation confirms before replacing the timeline with three editable layers. Undo restores the previous work. Save a project first to keep it permanently.

For **Elemental impact**, start with a 32 × 32 canvas. Pick Fire, Water, Air, Earth, Light or Dark to edit colors. **Motion** sets the spread. Choose **All six · atlas** for one clip per row with a separate palette for each element. The frame count applies to each clip. The project limit allows up to 21 frames per clip in this mode. Larger canvases can hit the memory limit sooner.

At eight frames, each clip builds to contact on frame three and trails off over 540 ms in total. The preview repeats and generated clips play once. With reduced motion the preview holds the contact pose. Adjust **Wave** for the ripple, **Impact** for the main shape or **Sparks** for the flying fragments. Save a project to keep the separate layers.

For the [example sheet](impact.png) use seed 42, Motion 65 and eight frames per clip. Export **Sprite sheet + JSON** with the whole timeline, eight columns, scale 1, transparent background and no padding. The PNG is 256 × 192. The example is shown at four times that scale.

Under **Adjust → Make a motion loop**, float, bounce, shake, spin or pulse the current pose. Only the active layer moves. Other layers stay still. This replaces the timeline and ignores a selection. It is also undoable.

## See the artwork clearly

Canvas **Checker / Dark / Paper** surfaces help inspect transparent or dark pixels. Rulers stay aligned with project coordinates while zooming and panning. Grid, rulers, onion skins, selection outlines and canvas surfaces never enter exports.

**Focus workspace** hides the inspector to enlarge the canvas. Tools and timeline remain available. Selecting a panel through **Find an action** restores it. On narrow screens, **Panels** opens properties, and the drawer has its own close button.

The live preview has independent scale, background and tiled-preview controls. Reduced-motion settings freeze automatic recipe previews. An animation you explicitly play still runs.

## Keep projects in the browser

**Library** (Ctrl/Cmd+Shift+S) lists projects on this site in the current browser profile. Use **Save as new** to create a named entry. A library name can differ from the current canvas name. Search filters names, and the most recently updated projects appear first.

- **Open** replaces your working canvas and browser recovery. Choose **Download current** in the library to keep an editable backup before switching. Undo can bring it back while that history remains available.
- **Update…** saves the open canvas to the chosen entry after confirmation. The newest five versions are retained. The next update removes the oldest. Autosave never updates library versions.
- **Details** renames the entry, opens an older version or moves the project to Trash. Opening an old version leaves the stored versions unchanged. Use **Save as new** to branch from it.
- **Trash** lets you restore or permanently delete a project and all its versions. Trashed items still consume storage. Restoring adds a number if the name is taken.
- A competing update refreshes the list. Review the newer version before trying again. If storage is unavailable or full, save a file and keep the tab open until you have a backup.

## Save and export

**Save** downloads a `.spriteforge.json` project with layers, frames, linked cels, clips, palette, timings and playback mode. Reopen it with **Open** to continue editing. The amber dot beside Save marks changes since the latest project download in this session. A library save leaves this indicator unchanged. Older editors can display the individual frames but may lose links when they save again.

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
| Project library / Edit frames | Ctrl+Shift+S / Shift+F |
| Pencil / eraser / fill / sample | B / E / G / I |
| Line / rectangle / ellipse | L / U / O |
| Select / move / pan | M / V / H |
| Play / pause | Space |
| Previous / next frame | , / . |
| Duplicate / blank frame | Alt+D / Alt+N |
| Undo / redo | Ctrl+Z / Ctrl+Shift+Z |
| Save / open / export | Ctrl+S / Ctrl+O / Ctrl+E |
| Select all pixels, or all frames when the timeline has focus / cancel | Ctrl+A / Escape |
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

**Recovery is unavailable.** Save still downloads a project. Browser privacy settings, storage eviction, private browsing and site changes can affect recovery and library storage. The hosted page, a localhost address and a downloaded file each have their own storage context. Direct file storage depends on the browser.

**A limit is reached.** Canvases are 1–256 pixels per side. Up to 128 frames and 16 layers share a 16 MiB raw-pixel budget. Linked cels count separately toward this limit so the full project stays portable. Each project can have 64 clips with unique names up to 48 characters. Undo and Redo share up to 80 steps within a 48 MiB pixel budget. Large exports are capped at 32 megapixels. Reduce dimensions, frames, layers or export scale.

Native Aseprite/PSD files, skeletal rigging, audio and video export are not supported.
