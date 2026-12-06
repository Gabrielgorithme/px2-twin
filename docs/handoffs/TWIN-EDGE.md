# TWIN-EDGE: part outlines in the 3D view, and a dark theme on every sub-window (Gabriel 12-05)

Display only. No number, sim, API or server changed. Page: `/web/3d/ws_v/a/index.html` (the workstation); the plain
viewer `index.html` gets the outlines too.

## What changed
- **Outlines, on by default** in the effort colours, Materials, realistic and engineering looks, light and dark.
  - Each part draws its own feature edges (faces meeting at 28 deg or more, plus open mesh edges): 64,606 segments over
    191 parts (264,437 triangles). `looks.js` `featureEdgeIndex`, `LookManager.buildEdges / syncOutlines / setOutlines`.
  - The line geometry **indexes the mesh's own position buffer**: no copy, and a bent limb's outline follows it with
    nothing rebuilt (the old per-frame `EdgesGeometry` rebuild, `Animator.refreshEdges`, is gone).
  - Line colour follows the part's colour now (linear luminance below 0.12: light grey line, else near-black), so it
    shows on black limbs and 0.0 purple as well as on aluminium and yellow. Opacity 0.55-0.6, 1 device px, drawn 0.1 %
    of the view distance toward the camera (no z-fight).
  - Toggle: More -> Outlines On / Off (remembered, `px2.va.outlines`), or `?outlines=0` on either page.
- **Dark theme on every sub-window.** One paint theme, `ws/theme.js`: every colour the 2D figures hand to a canvas goes
  through `paint()`. Light returns the colour unchanged. `Section2D` and `Plot` (shared by the 5 sections, the 7 chart
  panels, the strip lanes, the pins view and the pop-outs) patch their context once and redraw on the theme switch;
  `va_look.js` `setTheme` is the only caller of the setting. HTML left over (pins swap button, panel paper, verdict
  colours, energy swatches, "no value" read-outs) is in `a.css`.
- Not touched: `effort.js` (TWIN-HATCH), the string drawing (STR-SEAT), `ws.html` (no theme switch there).

## Numbers (measured on the MSI, RTX 3060 GPU, headless Edge, p2_pick sample 100)
**Outlines** (`ws_v/a/edge_check.js`: an id render finds every pixel where two different parts of one colour meet; the
view is read with outlines off and on; "told apart" = a pixel within 2 px changes by at least 5 L*):
- Hero view, desktop, 4 modes (light/dark x effort/materials): 94.5-96.9 % of same-colour joints told apart; of the
  joints that were plain without outlines (sides within 5 L*): 97.0-98.1 %. Phone (375 px, 3x): 94.5-96.1 %.
- Trigger close-up: 89.3-89.6 %. Side view: 76-81 % (the misses are the left and right limbs, which coincide exactly in
  a side view: an id-render artefact, 411 of 1,887 joint pixels, not a real joint).
- Quiet: pixels changed away from every joint (3 px) 4.1-4.6 % in the hero view, 1.6-1.7 % in the side view. Median
  line step 18-28 L* (desktop), 27-39 L* (phone).
- Face angles of this export: tessellation up to ~20 deg, CAD edges from 35 deg (1,029 of 262k edges between 28 and
  35). 28 deg sits in the gap. 15 deg would add 11k tessellation segments (75.9k), 45 deg would lose chamfers (58.2k).

**Frame time** (`PX2V.frameTime`, 120 frames, outlines off/on interleaved 5x in one page, median of the 5 medians, GPU
render + finish, the PC shared with other agents so each run moves by several ms):
| | still, off | still, on | moving*, off | moving*, on | draw calls |
|---|---|---|---|---|---|
| desktop 1600x1000, dpr 1, MSAA | 6.6 / 6.8 ms | 8.1 / 6.1 ms | 82.9 / 93.2 | 87.1 / 100.6 | 257 -> 470 |
| phone 375 px, dpr 3, no MSAA (750x584 buffer) | 6.9 / 5.2 ms | 10.1 / 6.7 ms | 120.8 / 78.5 | 118.6 / 88.1 | 257 -> 470 |
(two runs per cell; "moving" = the cursor steps one sample per frame, every part re-placed: it is dominated by the
existing CPU sample update, 80-120 ms, and the outlines are inside its noise.) Still-frame cost: 0 to +3 ms on this
GPU, +213 draw calls. A real phone GPU is weaker and its draw-call cost higher: not measured on a phone (only emulated
here). If a phone is slow, switch Outlines off (More).

**Dark theme** (`ws_v/a/theme_check.js`, dark, effort colours, 11 states: base, More, both drawers with a part selected,
energy split, validation, shot tray, raw sample, pop-outs of Trigger section and Draw force, pins view, cut-away chip):
- 1,960 text items read from the page: lowest contrast 5.71 : 1 (limit 4.5); no visible light surface left.
- Canvases: paper #1f2329 (relative luminance 0.0165) in every window, no window with light paper.
- Figure colours against the paper: ink 12.7, muted ink 6.9, label grey 5.3, signal colours 5.7-9.2 (text 4.5), series
  6.0-8.3 (needs 3), plate hatch on plate 2.35 : 1 (light theme: 1.8), axes box 5.3.
- Effort scale: all 17 colours (10 bands, 11 stops, over-limit red, no-model purple) pass through unchanged, none is a
  key of the theme map, and an effort fill is drawn opaque in dark so a part is the legend's colour.
- Colours no map entry covers: none other than effort colours.
- **Light theme unchanged:** computed styles of all 2,293 elements identical (hash) old vs new at 1600 and 375 px; 9 of
  13 figure canvases byte-identical; the other 4 (carriage, cam, linkage, trigger section: time-dependent) also differ
  between two runs of the OLD code.

## Decisions
- **Outline method: per-part feature edges by angle, not a screen-space pass.** Alternatives: depth/normal edge
  detection, or an id-buffer pass. Why: two flush plates of one colour have the same depth and normal at their joint,
  so a depth/normal pass cannot see it; an id pass draws all 264k triangles a second time (a phone). Edges also cost no
  extra vertex memory (they index the mesh) and follow a bent limb. Weakness: a cylinder's silhouette in front of a
  same-colour part has no feature edge (measured above: 89-97 % of joints covered).
- **28 deg threshold** (the value engineering already used): the gap in this export's angles.
- **Line colour by part colour, two shared materials,** not one dark line: a dark line vanishes on the 0.0 purple
  (most of the assembly) and on black limbs. Opacity 0.55-0.6 keeps them quiet.
- **Engineering look takes the same adaptive lines** (it had opaque dark ones) so the toggle means one thing.
- **Dark theme by a colour map at the canvas context, not per-panel colours:** one table (`ws/theme.js`) read by every
  figure, so a new panel is dark without code. Alternative (rejected): edit ~60 colour literals in four files.
  The effort scale and no-model purple are data and are not in the map.
- **"Nothing outside the outline code changed"** read as: nothing unrelated; the dark-theme work in `ws/` and `a.css`
  is the second half of this task, and `animate.js` lost only the edge rebuild the new outlines make unnecessary.
- **Cold-cache JSON types in `px2_twin/twin/build.py` (`_run_uncached`):** `model_dump(mode="json")` instead of
  `model_dump()`. Alternative: leave `model_dump()` (preserves Python tuples on uncached runs while cached runs and JSON
  API responses decode them as lists, failing `test_twin_ui.py::test_latch_geometry_is_run_builds_latch_output` on cold
  cache). Using `mode="json"` makes uncached and cached `TwinResult` payloads identical without editing the test.
- **Synchronous `layout()` on pop-out / view swap and `.wsplot` compositing in `theme_check.js`:** `a.js` (`focusPanel` ->
  `layoutFigures`) and `ws/mech.js` (`PlanAndPins.show`) now call `layout()` directly instead of waiting on async
  `ResizeObserver` ticks, and `theme_check.js` composites stacked `.wsplot` `base` + `top` canvases while adding a
  `lum > 0.85` white-leak check on `top`. Alternative: scan `top` standalone, which skips transparent pixels and treats a
  1 px `#e3e7ec` cursor line on a transparent layer as >25 % light pixels under `--virtual-time-budget`. Keeping all
  contrast/darkness limits strict (`paper_lum <= 0.05`, `light_px_pct <= 25`, `top_white_px_pct == 0`).
- Left for the audit: the line colours, opacity and the 5 L* "visible" step are display choices (`assumed`).

## Files
`looks.js`, `viewer.js`, `animate.js` (edge rebuild removed), `px2_twin/twin/build.py` (`model_dump(mode="json")`),
`ws/theme.js` (new), `ws/sec2d.js`, `ws/plot.js`, `ws/mech.js` (synchronous layout on swap), `ws_v/a/va_look.js`
(Outlines row, theme setting), `ws_v/a/a.js` (check hooks, synchronous layout on pop-out), `ws_v/a/a.css`,
`ws_v/a/edge_check.js`, `ws_v/a/theme_check.js`, tests `ws_v/a/test_va_edge.py`, `ws_v/a/test_va_theme.py`.
No screenshots were taken. Browsers were closed by `browser_life.Headless` / `dump_dom`.
