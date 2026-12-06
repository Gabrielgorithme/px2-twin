# Spec for PERF-W2D: the 2D workstation redraw, the measured main cause of the twin's lag

Added 2026-12-06 by the coordinator, after measuring the live page. First task of the viewer line of the TWIN-GPU
plan (`run2/specs/TWIN-GPU.md`, read section 1 F1 and section 7). If PERF-0 has already merged when you start, use
its harness (`perf.js`) for the hook timing and the hook counter instead of your own wrapper, and add your check to
its `test_perf.py` style; everything else below is unchanged.

### Why (measured on the workstation page, PC's graphics card, 1024 x 768, 60 sample steps, medians)
One sample step costs 38 to 54 ms of script plus 10 to 12 ms of drawing: 15 to 20 frames per second. Of the script:

| Where | ms per step |
|---|---|
| 2D workstation hook (`cursorAll`, `ws/workstation.js:214`), **run twice per step** | 30 to 42 |
| ... of which `PinSection.draw` (`ws/mech.js:184`) | 24.7 |
| ... of which `Section2D.hatchPath` (`ws/sec2d.js:115`), 32 calls per step | 23.2 |
| ... `CarriageSection` 3.3, `CamSection` 3.1, `grid` 2.5, `TriggerSection` 1.6, plot cursors 1.3 | about 12 |
| animation 3.0, overlays 2.8, panels and read-outs about 4, effort colours 0.5, FE colours 0.4, materials 0.2 | about 11 |

(Method times include the methods they call.) So three quarters of the lag is the 2D sections, and half of all of
it is one function drawing hatch lines one by one: `hatchPath` strokes every 45-degree line of the whole view
separately, for each of about 16 hatched shapes, twice per step.

### Work
1. **Hatch in one stroke** (`ws/sec2d.js:115-125`). Tried on the live page: hook time 30.3 -> 17.8 ms per step, all
   25 2D canvases pixel-identical at the sample compared. Replace the loop by one path:
   ```js
   g.beginPath();
   for (let k = k0; k < k0 + span + stepMm * 2; k += stepMm) { g.moveTo(this.X(k + V.b0), this.Y(V.b0)); g.lineTo(this.X(k + V.b1), this.Y(V.b1)); }
   g.stroke();
   ```
   (everything around it unchanged: `save`, `clip`, colour, width, `restore`). Then, if it still shows in the
   numbers: draw only the lines that cross the shape's own bounding box (`poly` knows its points), which changes no
   pixel because the rest is clipped away.
2. **One hook run per step** (`viewer.js:1138-1141`, `:679-686`): `refreshEffort({ hooks = true } = {})`; `setU()`
   calls `refreshEffort({ hooks: false })` and keeps its own single `runHooks("frame", S)` after it. Other callers
   of `refreshEffort` keep the hooks. Order stays: colours first, then the hook.
3. **A section redraws only when what it shows changed.** In each section's `update(...)` (`ws/mech.js`:
   `CarriageSection`, `PinSection`, `CamSection`, `LinkageSection`, `TopSection`; `ws/section.js`:
   `TriggerSection`): build a short signature from the values that `draw()` reads for this sample (the sample's
   own numbers and the effort entries it colours with; the theme; the canvas size) and return without drawing when
   it equals the last one. `setGeometry`, `setPoint`, `setChecks`, a theme change and a resize always draw. Be
   strict: a value that `draw()` reads and the signature misses is a wrong picture. If a section's inputs are not
   easy to list, leave that section as it is and say so.
4. A check for this task: `ws_v/a/w2d_check.js`, started by `?w2dcheck=1` next to `?fecheck=1` in `ws_v/a/a.js`;
   `px2_twin/web/3d/test_ws2d.py` runs it once through `checks/headless_dump.py` (browser closed in a `finally`,
   launched from PowerShell).

### Do not
- Change any pixel of any 2D section or plot.
- Touch `fe_stress.js`, `ws_v/a/fe_check.js`, `test_fe_tex.py` (the FE line owns them; GPU-1 runs at the same time).
- Rework `workstation.js`'s legend or the panels: that is PERF-1.

### Checks (numbers only, in `w2d_check.js`)
- Pixels: at 12 samples spread over the timeline (each reached from a different previous sample), every 2D canvas
  equals the picture the old code draws: record the old pictures first by keeping the old `hatchPath` and the old
  always-draw `update` available under the check flag, and compare in the same page. Zero different pixels. Also
  after a theme switch and after a resize.
- Exactly one "frame" hook run per `setU` (count by wrapping `S.hooks.frame`).
- A sample change that alters a section's input redraws it; one that does not, does not (count `draw` calls on two
  chosen sample pairs per section).
- Hook time per step before and after, same run (wrap the hook as in the measurement above): at least 60 % lower.
  The ratio is asserted; the milliseconds are reported, not asserted.
- `ws_v/a/test_ws_v_a.py`, `test_twin_ui2.py`, `tests/test_twin_ui.py` pass unchanged.

### Output
`docs/handoffs/PERF-W2D.md`: before/after table in the same form as the one above; which sections got a signature
and which were left, with the reason; `## Decisions`.
