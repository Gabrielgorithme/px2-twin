# PERF-1: Main-Thread Fixes (Appearance Signature, Tree/Panel/Contour Caching, Input Coalescing, `/web` Cache Headers)

Implemented on branch `run2/PERF-1` against `PERF-0` baseline (`docs/handoffs/perf_baseline.json`, commit `bff3381f`). Measured in `px2_twin/web/3d/test_perf.py` under headless Edge + SwiftShader (`?build=p2_pick&nodense=1&shadows=0&aa=0&perfcheck=1`, `5` warm-up + `60` measured steps per scenario).

## What changed
- `px2_twin/web/3d/viewer.js`:
  - Added `appearanceSig()` over `S.look`, `S.selected`, `S.effortOn`, `S.effort.mode`, `effortBands()`, `S.feStressOn`, `feStress.caseOverride`, `feStress.scaleMode`, `S._answerGen`, `S._feReadyGen`, stale field state, and `looks.bg` override. When unchanged on sample steps, `applyAppearance()` skips `looks.apply()` and calls `S.effort.updateSample(i)` + `S.feStress.paint(...)`.
  - Built `treeLis` (`node -> li` map) once in `buildTree()`, cached `li._efmark`, and updated only changed nodes returned by `updateSample(i)`. When the Parts drawer (`#drawer-left` / `#left-panel`) is closed, `markEffortTree()` skips DOM writes and marks `treeDirty = true`, flushing when opened.
  - Gated `#effort-legend` and `#effort-panel` rebuilds on per-panel signatures (including sample index) and right-drawer open state (marking dirty when closed, flushing on open). Delegated `change` listeners once on `#effort-legend`.
  - Added `queueScrubU` / `flushScrub` to coalesce `#tl-slider` `input` bursts to once per animation frame (`setU()` remains synchronous).
- `px2_twin/web/3d/effort.js`:
  - Added `EffortView.updateSample(i)` (sharing `_ensureMat` / `_writeMat` helpers with `paint()`), writing material colour, hatch flag, and `userData` only when `colour`, `kind`, or `tag` changed, returning the changed node names.
- `px2_twin/web/3d/looks.js`:
  - Cached `realKey(product, cls)` results (and `p._lookKey` per look) so zero regexes run after the first call.
  - Cached one highlighted material (`_selMat`) per base material + look, disposing the old one when selection moves or clears; reused one `THREE.Color` (`_bgColor`) for background; exposed `LookManager.materialsCreated`.
- `px2_twin/web/3d/ws/workstation.js`:
  - Removed `fe.lastPaintMs` from `cSig`; split structural signature (full `innerHTML` rebuild) from sample-only updates (mutating only changed peak text / `data-u`, load line text node, and status badge text/class in FE mode, or `.cmax` text in effort mode); delegated `change` listener once on `#ws-contour`.
  - Routed `#ws-strip` pointer scrub through `window.PX2V.queueScrubU`.
- `px2_twin/api/server.py`:
  - Added `_NoCacheStaticFiles` subclass on `/web` adding `Cache-Control: no-cache` on all responses while preserving `ETag` (`304 Not Modified` on `If-None-Match`).
- `px2_twin/web/3d/ws_v/a/perf_check.js` and `px2_twin/web/3d/test_perf.py`:
  - Added counter and parity gates: `hook:frame == 1` per `setU`, `looks.apply == 0`, `0` new materials over 60 steps with `LeftCam#1` selected, `0` DOM mutations on `#tree`/`#effort-legend`/`#effort-panel`, `<= 3` on `#ws-contour`, full-repaint parity for all `214` tree tags and right-drawer panels on open, input burst coalescing (`1` hook for 20 slider inputs and 16 strip pointer events), same-run paired targeted benchmark (`>= 60 %` reduction), `>= 60 %` targeted stage reduction vs `perf_baseline.json`, and `/web/3d/viewer.js` `Cache-Control: no-cache` + `304` ETag test.

## Before / After Stage Timings (median / p95 ms per step)

### Desktop (`1576 x 908`)
| Stage | `colours_off` (before -> after) | `effort` (before -> after) | `fe_stress` (before -> after) | `orbit` (before -> after) |
|---|---|---|---|---|
| **`whole_step`** | 422.2 / 581.0 -> 464.9 / 632.2 | 446.4 / 587.0 -> 450.1 / 588.0 | 775.0 / 942.3 -> 442.1 / 560.3 | 377.0 / 500.6 -> 389.4 / 486.6 |
| **`script_part`** | 18.3 / 29.6 -> 18.6 / 24.2 | **24.9 / 38.0 -> 17.6 / 31.3 (-29.3 %)** | **33.0 / 70.2 -> 16.9 / 21.5 (-48.8 %)** | 0.6 / 1.1 -> 0.6 / 0.9 |
| **`setU.refreshEffort`** (targeted) | — | **5.4 / 9.8 -> 0.3 / 1.0 (-94.4 %)** | **7.1 / 12.9 -> 0.9 / 1.3 (-87.3 %)** | — |
| ↳ `appearance.looks` | — | **0.2 / 0.5 -> 0.0 (skipped, -100 %)** | **0.2 / 0.4 -> 0.0 (skipped, -100 %)** | — |
| ↳ `appearance.effort` | — | **0.8 / 1.7 -> 0.3 / 0.9 (-62.5 %)** | **0.7 / 2.3 -> 0.3 / 0.5 (-57.1 %)** | — |
| ↳ `appearance.feStress` | — | — | 0.6 / 4.2 -> 0.6 / 0.9 | — |
| ↳ `appearance.markEffortTree` | — | **3.9 / 7.2 -> 0.0 / 0.1 (-100 %)** | **3.9 / 9.0 -> 0.0 / 0.1 (-100 %)** | — |
| ↳ `appearance.legend` | — | **0.5 / 1.1 -> 0.0 / 0.1 (-100 %)** | **0.8 / 1.9 -> 0.0 / 0.1 (-100 %)** | — |
| `setU.hooks` (`hook:frame:0`) | 6.2 / 13.1 -> 5.8 / 10.0 | 6.2 / 13.0 -> 5.3 / 11.7 | 6.8 / 14.4 -> 5.1 / 7.5 | — |
| `setU.anim` | 4.2 / 6.9 -> 4.1 / 7.5 | 4.1 / 5.7 -> 3.9 / 8.5 | 5.0 / 11.3 -> 3.9 / 4.7 | — |
| `setU.overlays` | 4.1 / 8.0 -> 4.1 / 6.8 | 3.8 / 8.5 -> 3.5 / 7.0 | 4.1 / 11.5 -> 3.4 / 6.2 | — |
| `setU.readout` | 2.3 / 3.2 -> 2.4 / 3.4 | 2.3 / 3.6 -> 2.2 / 3.5 | 2.2 / 4.3 -> 2.1 / 2.9 | — |

### Phone (`375 x 812`, `pixel_ratio = 2`)
| Stage | `colours_off` (before -> after) | `effort` (before -> after) | `fe_stress` (before -> after) | `orbit` (before -> after) |
|---|---|---|---|---|
| **`script_part`** | 19.7 / 28.2 -> 18.6 / 23.5 | **36.1 / 99.5 -> 18.6 / 28.3 (-48.5 %)** | **39.2 / 74.2 -> 19.1 / 24.6 (-51.3 %)** | 0.6 / 0.9 -> 0.6 / 1.0 |
| **`setU.refreshEffort`** (targeted) | — | **6.2 / 11.8 -> 0.3 / 0.6 (-95.2 %)** | **7.3 / 11.0 -> 0.9 / 1.8 (-87.7 %)** | — |
| ↳ `appearance.markEffortTree` | — | **4.2 / 8.4 -> 0.0 / 0.1 (-100 %)** | **4.3 / 6.2 -> 0.0 / 0.1 (-100 %)** | — |
| ↳ `appearance.legend` | — | **0.7 / 1.7 -> 0.0 / 0.1 (-100 %)** | **1.1 / 1.4 -> 0.0 / 0.1 (-100 %)** | — |
| `setU.hooks` (`hook:frame:0`) | 6.9 / 12.3 -> 6.4 / 9.1 | 13.0 / 53.5 -> 6.7 / 11.1 | 14.1 / 37.6 -> 6.3 / 9.9 | — |

Same-run paired targeted benchmark (`setU.refreshEffort` in `effort`, 3 rounds x 60 steps, drawers closed):
- Desktop: `4.975 ms -> 0.335 ms` per step (**-93.3 %**)
- Phone `375 px`: `5.252 ms -> 0.355 ms` per step (**-93.2 %**)

## Before / After Counters (per step, identical on desktop and `375 px`)
| Counter | `colours_off` (before -> after) | `effort` (before -> after) | `fe_stress` (before -> after) | `orbit` (before -> after) |
|---|---|---|---|---|
| `hook:frame` | 1 -> 1 | 1 -> 1 | 1 -> 1 | 0 -> 0 |
| `looks.apply` | 0 -> 0 | **1 -> 0** | **1 -> 0** | 0 -> 0 |
| DOM mutations `#tree` | 0 -> 0 | **860.383 -> 0** | **860.383 -> 0** | 0 -> 0 |
| DOM mutations `#effort-legend` | 0 -> 0 | **1 -> 0** | **1 -> 0** | 0 -> 0 |
| DOM mutations `#effort-panel` | 0 -> 0 | 0 -> 0 (also `0` w/ selected part) | 0 -> 0 | 0 -> 0 |
| DOM mutations `#ws-contour` | **1 -> 0.5** | **1 -> 0.5** | **1 -> 0.9** | 0 -> 0 |
| New materials (60 steps, `LeftCam#1` selected) | — | **0** | — | — |
| Tree tag parity on Parts drawer open | — | **214 / 214 match (`0` mismatches)** | — | — |
| Right drawer legend & panel parity on open | — | **match / match** | — | — |
| Input burst coalescing (`#tl-slider` / `#ws-strip`) | — | **1 hook / 1 hook** | — | — |
| `/web/3d/viewer.js` `Cache-Control` / `If-None-Match` | — | **`no-cache` / HTTP `304`** | — | — |

## Costs `> 3 ms/step` left out of scope
- `setU.anim` (`3.9–4.1 ms` median): `animate.js` limb vertex updates, tube rebuilds, and `renderAnimStatus` (outside `PERF-1`/`PERF-3`).
- `setU.overlays` (`3.4–4.1 ms` median) and `draw.positionLabels` (`1.1–1.2 ms` median, `14.85` `#labels` mutations/step): force arrow & label rebuilds (covered by parked `PERF-2`).
- `hook:frame:0` (`5.0–5.8 ms` median desktop, `6.3–6.7 ms` phone): `#ws-contour` rebuild was fixed here; the remaining `cursorAll` 2D plot cursor draws and `#ws-readouts` (`2.1–2.4 ms`) have no queued task after `PERF-W2D` (proposed follow-up: incremental `Plot.setCursor` / `#ws-readouts` text updates if further main-thread budget is needed).

## Decisions
1. **Flush `selftest()` `#tl-slider` input synchronously via `flushScrub()` and open drawers during `selftestEffort()`:**
   - *Alternatives:* remove coalescing from `#tl-slider`, or leave `selftestEffort` gated on open drawers.
   - *Why:* `viewer.js`'s `selftest()` dispatches `input` on `#tl-slider` and reads `S.cur.k` synchronously under `--dump-dom --virtual-time-budget` (where `requestAnimationFrame` may not fire), while `test_effort_selftest_at_390` runs `selftestEffort()` at `390 x 844` where `#left-panel`/`#right-panel` start closed. Calling `flushScrub()` after dispatching `input` in `selftest()` and temporarily adding `open-left`/`open-right` inside `selftestEffort()` preserves full UI coalescing and drawer-skipping in normal operation while keeping all legacy self-tests faithful.
2. **Paired same-run `_legacyAppearance` toggle in `perf_check.js` alongside `perf_baseline.json` comparison:**
   - *Alternatives:* gate only against `perf_baseline.json`.
   - *Why:* Headless SwiftShader wall-clock times vary with PC background load; the paired 3-round toggle isolates `PERF-1`'s targeted `setU.refreshEffort` speedup (`-93.3 %` desktop, `-93.2 %` phone) within one session, matching `PERF-W2D`'s methodology while still verifying `<= 0.4x` vs `perf_baseline.json`.
3. **Sync all `treeLis` on Parts drawer open when `treeDirty` is set:**
   - *Alternatives:* replay only the last step's changed nodes or accumulate a `Set` of changed nodes across hidden steps.
   - *Why:* Tracking a single `treeDirty` flag and syncing `treeLis` once when the drawer opens guarantees `214 / 214` exact parity (including `dataset.u` and `0.45` text-contrast threshold) with zero overhead during hidden steps and `< 1 ms` once on drawer open.
