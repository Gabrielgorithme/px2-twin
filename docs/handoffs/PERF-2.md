# PERF-2: force arrows, labels and static overlays reused instead of rebuilt on every step

Branch `run2/PERF-2`. Spec `run2/specs/PERF-2.md`. Code: `px2_twin/web/3d/overlays.js`; checks:
`px2_twin/web/3d/ws_v/a/perf2_check.js` (run inside `?perfcheck=1`, alone with `?perfcheck=perf2`), asserted in
`px2_twin/web/3d/test_perf.py::_assert_perf2`; reference values of the old code: `px2_twin/web/3d/ws_v/a/perf2_reference.json`.
Not touched: `fe_stress.js`, `ws_v/a/fe_check.js`, `test_fe_tex.py`, the renderer set-up.

## What changed
- `OverlayRegistry.update()` honours two optional members of an overlay definition:
  - `sync(ctx, api)`: the overlay updates pooled objects in place. `api.arrow(i, pool)` returns the i-th pooled arrow
    (made on first use), `api.keep(name, make)` a pooled sub-group, `api.place(parent, list)` sets a parent's children
    to exactly `list` in that order (pooled objects left out are detached and kept, never disposed).
  - `signature(ctx)`: `update` runs again only when the string changes; otherwise the group and its labels stay.
  - A definition with neither is rebuilt at every update exactly as before. `reg.legacy = true` forces the old
    rebuild for every overlay (used only by the same-run parity and timing check).
- Arrows: two shared unit geometries (`CylinderGeometry(1, 1, 1, 20)`, `ConeGeometry(1, 1, 28)`, the old segment
  counts), scaled per arrow to shaft radius 0.7 / head radius 1.8 and the old head-length rule
  (`head = min(len, min(8, max(1.5, 0.25 len)))`); no shaft mesh when the shaft is 0, as before. Materials cached by
  colour and opacity, same parameters as before (`MeshStandardMaterial`, emissive = colour, 0.35, roughness 0.5,
  metalness 0, depthTest off, transparent when opacity < 1). `arrowLength()` now includes the mesh scale (old arrows
  have scale 1: same value).
- Labels pooled per overlay: an element is created only when an overlay needs more labels than ever before;
  `innerHTML` and `className` are written only when they differ from the stored string; unused ones get class
  `ov-pool` and `display: none` (out of every `.ov-label` query, not removed from `#labels`).
- `g.updateMatrixWorld(true)` still runs after every overlay that changed (picking and hover between frames).
- Overlay counters (`overlay:geometries`, `overlay:materials`) count what a pooled overlay *creates* in the step;
  rebuilt overlays count as before.

## Overlays
| Overlay | Draws | PERF-2 | Why |
|---|---|---|---|
| `forces` | frame force arrows (`force:<key>`), `force-extra` sub-group (latch normals, hand / finger arrows placed by the viewer), `force-legend` arrow, pinned-force label, legend `N` label | **pooled (`sync`)** | changes at every step; the old `update` is kept verbatim for the legacy path |
| `frame` | axes (`ArrowHelper` x3), axis labels, 10 mm grid, 50 mm scale bar + end ticks (`lineFrom`), `50 mm` label | **`signature`** = ground z + look | static: rebuilt only when the ground height or the look (scale-bar colour) changes |
| `contacts` | contact dots (`dot`) + labels | unchanged (rebuild), labels pooled by the registry | off by default; not a force arrow overlay (spec: `sync` for force overlays) |
| `simlines` | sim polylines (`lineFrom`, dashed = assumed), points (`dot`) + labels | unchanged (rebuild), labels pooled by the registry | off by default; polylines change length per sample |
| `checks`, `provenance`, `stress`, `fe_stress` | DOM panels / body class / part colours via `onToggle` | unchanged | nothing in a 3D group |

Nothing drawn before disappears: every object listed above is still drawn with the same position, length, colour and label.

## Results
RESULTS_PLACEHOLDER

## Decisions
1. **Unused pooled arrows are detached from their group, not only hidden.** Alternatives: `visible = false` (the spec's
   word). Why: `viewer.js` (`pickForceAt`, the force readouts, the self-tests) and `render_checks.py` count and raycast
   `groups.forces.children` with `userData.forceKey`; `Raycaster` tests invisible meshes too, so a hidden stale arrow
   would be counted and picked. Detaching costs nothing (no GPU allocation, no dispose); the pool keeps the object.
2. **Unused pooled labels get class `ov-pool` + `display: none` instead of being removed.** Alternatives: remove and
   re-append (a `childList` mutation each time), or keep class `ov-label` hidden. Why: no element made or removed per
   step, and queries such as `.ov-label.force` / `.ov-label.scale` in `viewer.js` self-tests see only labels on screen.
3. **The old `update` of the force overlay is kept next to `sync`, behind `reg.legacy`.** Alternative: delete it. Why:
   it gives a same-run "old code" for the 1e-6 parity check and the paired timing, which stay valid when the timeline
   data changes (the recorded reference only gates while its timeline still matches). Same pattern as PERF-1's
   `S._legacyAppearance`.
4. **`contacts` and `simlines` keep their rebuild (labels pooled only).** Alternative: pool dots and lines too. Why: the
   spec scopes `sync` to the force overlays, both are off by default, and the 200-step check runs with every force
   overlay on and them off. Listed as an idea.
5. **The per-step overlay ceiling in `perf_baseline.json` (PERF-5: "PERF-2 lowers this when it lands")** CEILING_PLACEHOLDER
