# Spec for PERF-2: force arrows and labels reused instead of rebuilt on every step

Added 2026-12-06 by the coordinator. Part of the TWIN-GPU plan (`run2/specs/TWIN-GPU.md`, read sections 0 (row 5),
3 and 5). Needs PERF-1 merged. Read `docs/handoffs/PERF-0.md` for the overlay stage's share of the time.

### Why
`OverlayRegistry.update()` (`px2_twin/web/3d/overlays.js:54-83`) runs at every `setU()`. It removes every label
from the page, empties and disposes every overlay group, then rebuilds: each force arrow is a new cylinder, a new
cone and a new material (`forceArrow`, `:169-183`); the grid and the axes are rebuilt too although they never
change.

### Work
1. Two shared unit geometries, made once: a cylinder of radius 1 and height 1, a cone of radius 1 and height 1,
   with the segment counts used today. An arrow is two meshes scaled and placed to the same final shape as today
   (shaft radius 0.7, head radius 1.8, same head length rule).
2. Materials cached by colour and opacity (same parameters as today's). Never created per step.
3. A pool per overlay: `api.arrow(i)` returns the i-th arrow of that overlay, making it only if it does not exist;
   after the overlay's update, arrows beyond the count used are hidden, not removed.
4. Labels pooled the same way: `api.label(i)` returns an element; `innerHTML` and the class are written only when
   the string differs from the stored one; unused ones hidden.
5. Overlay definitions get two optional members, and `update()` honours them:
   - `sync(ctx, api)`: the overlay updates its pooled objects in place (use it for all force overlays);
   - `signature(ctx)`: the overlay is rebuilt by its existing `update` only when the returned string changes
     (grid, axes, anything static).
   A definition with neither keeps today's rebuild, so nothing breaks half-way.
6. Keep `g.updateMatrixWorld(true)` after an overlay changed (picking and hover between two frames rely on it).
7. Before removing or changing any overlay object, say what it is for (`lineFrom`, `dot`, the arrow helpers): each
   one shows something Gabriel reads. Nothing shown today may disappear.

### Do not
- Change what is drawn: positions, lengths, colours, label texts, the scale legend.
- Touch `fe_stress.js`, `ws_v/a/fe_check.js`, `test_fe_tex.py`, or the renderer set-up (PERF-3).

### Checks (PERF-0 harness, asserted in `test_perf.py`)
- 200 `setU` steps with every force overlay on, after 5 warm-up steps: `renderer.info.memory.geometries` constant,
  a material counter constant, zero label elements created (mutation records of type `childList` in `#labels`).
- At five samples spread over the timeline: every arrow's origin, direction and length, and every label's text,
  equal the values the old code gives (record them from the old code first, in the test data; tolerance 1e-6).
- Toggling an overlay off and on shows the same arrows again; a part pick on an arrow-covered area still works.
- Overlay stage time at least 70 % below the PERF-0 baseline (reported with both numbers).
- `test_twin11.py`, `test_viewer3d.py`, `ws_v/a/test_ws_v_a.py` pass.

### Output
`docs/handoffs/PERF-2.md`: the list of overlays and which became pooled, which got a signature, which are unchanged
and why; before/after numbers; `## Decisions`.
