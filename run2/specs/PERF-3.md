# Spec for PERF-3: renderer set-up (shadow pass only when something moved, buffer copy only when needed)

Added 2026-12-06 by the coordinator. Part of the TWIN-GPU plan (`run2/specs/TWIN-GPU.md`, read sections 1 (F5), 3
and 5). Needs PERF-1 merged (PERF-2 is parked since 12-06 evening; if it is released it runs after this task). Read `docs/handoffs/PERF-0.md` for the draw-call split.

### Why
- Every part casts a shadow (`viewer.js:305`) and the shadow map is redrawn on every frame: about a third of all
  draw calls. While the camera orbits a still pose nothing in the shadow changes: the light and the parts stand
  still.
- `preserveDrawingBuffer: true` (`viewer.js:102`) makes the browser copy the picture each frame instead of swapping
  it. It costs most on phones. It is there for a reason: the self-checks read pixels and the still and record tools
  capture the canvas. So it becomes conditional, it is not removed.

### Work
1. Shadow map on demand (`viewer.js`, `polish.js` `stageLights`): `renderer.shadowMap.autoUpdate = false`; one
   function `shadowDirty()` sets `renderer.shadowMap.needsUpdate = true`. Call it wherever what the light sees can
   change: a pose change in `setU` (the animation or the bolt moved), a part hidden or shown, a cut-away, a mesh
   set load, a look change, a resize of the light's frame (`stage.fit`), and a geometry swap (FE-DMESH; that code is
   in `fe_stress.js`, which you do not edit: watch for it in `drawNow` by comparing each FE part's geometry object
   with the one seen last frame). An orbit, a zoom or a pan does not call it.
2. Small parts do not cast: a part whose bounding sphere radius is under 4 mm gets `castShadow = false`. Report how
   many parts that is and the names of the largest five, so it can be judged.
3. Buffer copy: `preserveDrawingBuffer` true only when the URL carries one of the check, still or record flags.
   First list every place that reads the canvas (`readPixels`, `toDataURL`, `captureStream`, the scripts in
   `checks/`, `shot.js`, `ws/record.js`, the visuals generator `C:\PX2work\visuals`) and say for each how it still
   works: either it runs under one of those flags, or it renders and reads in the same task (then no copy is
   needed). The renderer option cannot be changed after creation, so the flag is read before the renderer is made.
4. Nothing else in the renderer set-up changes (anti-aliasing rule, pixel-ratio cap, tone mapping).

### Do not
- Touch `fe_stress.js`, `ws_v/a/fe_check.js`, `test_fe_tex.py`.
- Change how the picture looks: same shadow on the ground wherever a part of 4 mm or more is.

### Checks (PERF-0 harness, asserted in `test_perf.py`)
- Orbit of a still sample, 60 steps: draw calls per frame drop by the shadow pass (the exact number from PERF-0's
  split, reported); the shadow map's render count over those steps is zero.
- A sample change that moves a part redraws the shadow: a ground pixel under the bolt's path differs between two
  samples (pixel read in the same task as the render).
- Hiding a part and showing it again updates the shadow (same kind of pixel check).
- Without flags the canvas is created with `preserveDrawingBuffer` false; with the check flag, true (read from
  `gl.getContextAttributes()`).
- All self-checks and the still and record tools pass or run: `test_twin11.py`, `test_viewer3d.py`,
  `ws_v/a/test_va_edge.py`, `ws_v/a/test_ws_v_a.py`, `test_fe_tex.py`, plus one run of each capture script named in
  step 3, with its output size reported.
- Step time table before/after at the desktop size.

### Output
`docs/handoffs/PERF-3.md`: the list of canvas readers and how each works now; the shadow trigger list; the parts
that no longer cast; before/after numbers; `## Decisions`.
