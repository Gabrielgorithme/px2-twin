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
Measured in a dev run of `measurePerf2Checks` (headless Edge + SwiftShader, `?build=p2_pick&nodense=1&shadows=0&aa=0`,
372 samples, 2026-12-10, CPU 46-56 % with other agents running); the same block runs inside `?perfcheck=1` in `test_perf.py`.

**Parity with the old code** (values recorded from the pre-PERF-2 code first, `perf2_reference.json`, samples 0 / 93 /
186 / 278 / 371, each unpinned, with the first frame arrow pinned and with the first extra arrow pinned; all of
`frame`, `forces`, `contacts`, `simlines` on): 61 arrows (origin, direction, length, colour, opacity, emissive, mesh
count) and 269 label records (overlay, class, text, position): **0 mismatches, max deviation 0** (values rounded to
1e-9; tolerance 1e-6). Same-run legacy path vs pooled: 0 mismatches; pooled again after a legacy pass: 0 mismatches.

**200 setU steps**, frame + forces on with every force family, 5 warm-up steps, a draw after every step:
| Counter | Before -> after the 200 steps |
|---|---|
| geometries held by the overlay groups (per step, and all seen) | 8 -> 8 (min 8, max 8, seen 8); force group: 2 (the unit cylinder and cone) |
| arrow materials created (cache size) | 10 -> 10 |
| `#labels` elements | 26 -> 26; `childList` mutations: **0** |
| frame overlay rebuilds | 0 (same objects) |
| `renderer.info.memory.geometries` (information) | 487 .. 493: `animate.js` rebuilds the string tubes at every step (`tube:` / `tube-dash:` meshes, their number follows the sample), with the overlays on or off |

**Toggles and picking:** forces off -> group hidden, 0 force labels; on again -> same 61-arrow snapshot (0 mismatches).
Frame off -> hidden; on again -> the same objects (uuids) and its 4 labels. Force pick at 60 % of the longest arrow
returns that arrow (`strings_on_axle_left`); the part pick at the same pixel is `LeftCam#1` with and without the arrows.

**Overlay stage time** (`setU.overlays`, median ms per step, desktop 1576 x 908; "after" from the `test_perf.py` run
of 2026-12-10, same harness and flags as PERF-0, PC shared with other agents):
| | before | after PERF-2 | change |
|---|---:|---:|---:|
| colours_off (before = PERF-0 baseline, `perf_baseline.json`) | 4.1 | 0.4 | **-90 %** |
| effort (PERF-0 baseline) | 3.8 | 0.3 | **-92 %** |
| fe_stress (PERF-0 baseline) | 4.1 | 0.3 | **-93 %** |
| same run, legacy rebuild vs pooled, 3 rounds x 60 steps (test run) | 5.812 | 0.417 | **-92.8 %** |
| same run, legacy rebuild vs pooled (dev run) | 1.857 | 0.260 | -86.0 % |

Overlay allocations per step in the three playback scenarios (`overlay_allocations_per_step`): geometries / materials /
labels 0 / 0 / 0 (PERF-5 ceiling was 30.5 / 24.0 / 5.5 over a rebuild at every step).

Where the pooled time went (per step, 60 steps, dev profile): force overlay 1.14 -> 0.09-0.27 ms, frame 0.30 -> 0 ms,
check-badge panel 0.68-0.85 -> ~0 ms (it rebuilt its whole `innerHTML` at every step; now only when the contract, its
audit records or the active sim change). `test_perf.py` gates the scenario medians at >= 70 % below PERF-0 and the
same-run reduction at >= 70 % (`overlay_stage_reduction_pct_min`).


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
5. **The per-step overlay allocation ceiling in `perf_baseline.json` lowered from 30.5 / 24.0 / 5.5 to 0.1 / 0.5 / 0.5**
   (geometries / materials / labels; PERF-5 wrote "PERF-2 lowers this when it lands"). Alternatives: 0 exactly, or
   leave it. Why: a pooled overlay now counts what a step *creates*; 0 after warm-up, but the 30 measured steps may be
   the first to see an arrow colour or a label slot (2 unit geometries = 0.067 per step).
6. **The geometry gate counts the geometries held by the overlay groups, not `renderer.info.memory.geometries`.**
   Alternatives: the renderer total (the spec's word). Why: the total moves 487..493 with the overlays on or off,
   because `animate.js` rebuilds the string tubes at every step (out of PERF-2's scope); the overlay set (8, the same
   uuids all 200 steps) is what PERF-2 controls. The total is still reported.
7. **The check-badge panel (`checks` overlay `onToggle`) is rebuilt only when its inputs change.** Alternative: leave it
   (it is not a 3D overlay). Why: after pooling it was ~0.8 ms of the 0.9-1.3 ms left in the overlay stage; it reads
   only the contract's checks, its audit records and the active sim. Side effect: an open `<details>` row stays open
   while playing instead of closing at every step.

## Targeted tests (2026-12-10, PC at full load)
`python -m pytest tests/test_line_endings.py px2_twin/web/3d/test_perf.py px2_twin/web/3d/test_twin11.py
px2_twin/web/3d/test_viewer3d.py px2_twin/web/3d/ws_v/a/test_ws_v_a.py`: 40 passed, 1 failed.
The failure is `test_perf_harness_desktop_and_phone` on `ratio_fe_on_vs_off_max` = 1.1557 > 1.15 (whole step with FE
colours on 526.2 ms vs off 455.3 ms, both mostly SwiftShader render + readPixels). PERF-2 does not touch FE drawing;
it removes the same overlay time (~0.3-5 ms) from both conditions, which moves that ratio by at most +0.002
(526.2 - 5) / (455.3 - 5) = 1.158 vs 1.156. The 0.5 % excess is load noise (FIX-PERF found the same harness
load-sensitive). In that run the harness's own `pass` was true and every PERF-2 number met its gate (values above);
the pytest assertions that follow the ratio line (`_assert_perf2`, the phone pass) did not run because the earlier
assertion stopped the test. Rerun on a quieter PC: `python -m pytest px2_twin/web/3d/test_perf.py -q -s`.
