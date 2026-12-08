# PERF-0: Frame-Time Measuring Harness & Baseline

Measured on `main` at commit `bff3381f` with `PERF-0` instrumentation only (no behaviour, call-order, or output change), running under headless Edge + SwiftShader (`?build=p2_pick&nodense=1&shadows=0&aa=0&perfcheck=1`, `372` timeline samples, `5` warm-up + `60` measured steps per scenario, `2026-12-06T23:21:20Z`, `4` active background jobs on the PC, CPU load `97–100 %`).

## What changed
- `px2_twin/web/3d/perf.js`: exported `perf` (`perf.on`, `time`, `count`, `reset`, `report`, `spyGl`, `unspyGl`, `watchDom`, `domCounts`). When `perf.on` is `false` (default when neither `perfcheck=1` nor `perf=1` is in the URL), every method returns immediately on a single boolean check (`if (!perf.on)`), making zero `performance.now()` calls through `perf` during `setU()` and `drawNow()` (verified in `perf.js` and asserted in `test_perf.py`).
- `px2_twin/web/3d/viewer.js`: wrapped `setU()` stages (`setU.anim`, `setU.boltCam`, `setU.overlays`, `setU.readout`, `setU.refreshEffort`, `setU.renderLegend`, `setU.hooks`), `applyAppearance()`/`refreshEffort()` sub-stages (`appearance.*`), `drawNow()` stages (`draw.syncOutlines`, `draw.render`, `draw.positionLabels`), per-index `runHooks` (`hook:<kind>:<index>` + `perf.count("hook:" + kind)`), and `perf.count("looks.apply")` at its sole caller (`applyAppearance`).
- `px2_twin/web/3d/ws_v/a/perf_check.js` + `ws_v/a/a.js`: `?perfcheck=1` runs scenarios A (`colours_off`), B (`effort`), C (`fe_stress` on the real demo field), plus `orbit` (60 camera steps on a still sample) and the draw-call split probe.
- `px2_twin/web/3d/test_perf.py`: LF/external-URL hygiene, `perf.on === false` zero-timer check, and desktop (`1600x1000` -> `1576x908`) + phone (`375x812` DPR 2) report-shape & finite-number assertions (`Headless` closed in `finally`, `alive == []`, no time limit asserted).
- `docs/handoffs/perf_baseline.json`: full baseline JSON from the run below.

## Stage timings (`desktop`, `1576 x 908`, median / p95 ms per step)

Top-level step partition: `whole_step = script_part + render_finish` (`script_part = setU + draw.syncOutlines + draw.positionLabels`; `render_finish = draw.render + gl.readPixels`). Sub-stages (`hook:frame:0` inside `setU.hooks`, `appearance.*` inside `setU.refreshEffort`) are indented.

| Stage | A: `colours_off` | B: `effort` | C: `fe_stress` | `orbit` (still) |
|---|---:|---:|---:|---:|
| **`whole_step`** | **422.2 / 581.0** | **446.4 / 587.0** | **775.0 / 942.3** | **377.0 / 500.6** |
| **`script_part`** | **18.3 / 29.6** | **24.9 / 38.0** | **33.0 / 70.2** | **0.6 / 1.1** |
| `render_finish` | 404.3 / 563.2 | 419.1 / 552.0 | 737.6 / 875.3 | 376.5 / 500.0 |
| `setU.hooks` | 6.2 / 13.1 | 6.2 / 13.0 | 6.8 / 14.4 | — |
| ↳ `hook:frame:0` (`cursorAll`) | 6.2 / 13.0 | 6.2 / 13.0 | 6.8 / 14.4 | — |
| `setU.refreshEffort` | — | 5.4 / 9.8 | 7.1 / 12.9 | — |
| ↳ `appearance.markEffortTree` | — | 3.9 / 7.2 | 3.9 / 9.0 | — |
| ↳ `appearance.effort` | — | 0.8 / 1.7 | 0.7 / 2.3 | — |
| ↳ `appearance.legend` | — | 0.5 / 1.1 | 0.8 / 1.9 | — |
| ↳ `appearance.feStress` | — | — | 0.6 / 4.2 | — |
| ↳ `appearance.looks` | — | 0.2 / 0.5 | 0.2 / 0.4 | — |
| `setU.anim` | 4.2 / 6.9 | 4.1 / 5.7 | 5.0 / 11.3 | — |
| `setU.overlays` | 4.1 / 8.0 | 3.8 / 8.5 | 4.1 / 11.5 | — |
| `setU.readout` | 2.3 / 3.2 | 2.3 / 3.6 | 2.2 / 4.3 | — |
| `setU.renderLegend` | 0.1 / 0.2 | 0.1 / 0.1 | 0.1 / 0.1 | — |
| `setU.boltCam` | 0.0 / 0.1 | 0.0 / 0.1 | 0.0 / 0.1 | — |
| `draw.render` | 9.6 / 15.4 | 10.6 / 23.7 | 12.5 / 67.4 | 6.2 / 8.3 |
| `draw.positionLabels` | 1.1 / 1.8 | 1.7 / 5.3 | 4.0 / 34.1 | 0.4 / 0.5 |
| `draw.syncOutlines` | 0.1 / 0.3 | 0.1 / 0.2 | 0.2 / 0.3 | 0.1 / 0.2 |

Phone emulation (`375 x 812`, `pixel_ratio = 2`, drawing buffer `750 x 584`) showed the same script breakdown (`script_part` median / p95: `19.7 / 28.2 ms` in A, `36.1 / 99.5 ms` in B, `39.2 / 74.2 ms` in C, `0.6 / 0.9 ms` in `orbit`).

## Counter baseline (per step, identical at desktop and `375 px`)

| Counter | A: `colours_off` | B: `effort` | C: `fe_stress` | `orbit` |
|---|---:|---:|---:|---:|
| `"frame"` hook runs (`hook:frame`) | 1 | 1 | 1 | 0 |
| `looks.apply` calls | 0 | 1 | 1 | 0 |
| DOM mutations: `#tree` | 0 | 860.383 | 860.383 | 0 |
| DOM mutations: `#effort-legend` | 0 | 1 | 1 | 0 |
| DOM mutations: `#effort-panel` | 0 | 0 | 0 | 0 |
| DOM mutations: `#ws-contour` | 1 | 1 | 1 | 0 |
| DOM mutations: `#labels` | 14.85 | 14.85 | 14.85 | 5 |
| GL `bufferData` | 98.267 | 98.267 | 98.267 | 0 |
| GL `bufferSubData` | 15.733 | 15.733 | 17.733 | 0 |
| GL `texImage2D` / `texSubImage2D` / `texStorage2D` / `compileShader` | 0 | 0 | 0 | 0 |
| `renderer.info`: calls (main pass) | 465 | 465 | 465 | 478 |
| `renderer.info`: triangles | 246,889 | 246,889 | 246,889 | 248,501 |
| `renderer.info`: programs | 17 | 17 | 18 | 18 |
| `renderer.info`: geometries / textures | 475 / 3 | 475 / 3 | 475 / 3 | 488 / 3 |

## Draw-call split (still `orbit` pose, sample `186`)

In Three.js r170, `WebGLRenderer.render` invokes `shadowMap.render(...)` before calling `this.info.reset()`, so `renderer.info.render.calls` normally hides the shadow pass. Disabling `info.autoReset` for the probe yields the full breakdown:

| Pass / Group | Draw calls | Notes |
|---|---:|---|
| Meshes (`outlines` off, `shadows` off) | 265 | 213 visible CAD parts + 4 string tubes + 1 bolt + 47 overlay items (`248,501` triangles) |
| Outlines (`LookManager.edgeGroup`) | 213 | 1 `LineSegments` per visible part (`64,597` line segments) |
| Ground shadow plane (`ground-shadow`, if shadows on) | 1 | `ShadowMaterial` plane in main pass |
| Shadow pass (when shadows enabled; `0` active on SwiftShader) | 213 | Every CAD part has `castShadow = true` (`30.8 %` of the `692` total GPU calls) |
| **Total (SwiftShader, shadows off)** | **478** | Main pass only |
| **Total (shadows enabled on GPU)** | **692** | `265 + 213 + 1 + 213` |

## Stages > 3 ms/step not covered by queued tasks
- `setU.anim` (`4.1–5.0 ms` median): `animate.js` limb bending, tube rebuilds, and `renderAnimStatus` (not in PERF-1/PERF-3).
- `setU.overlays` (`3.8–4.1 ms` median) and `draw.positionLabels` (`4.0 ms` median in `fe_stress`, `1.1–1.7 ms` in A/B): overlay rebuilds and `#labels` DOM churn (covered only by parked `PERF-2`).
- `hook:frame:0` (`6.2–6.8 ms` median): `#ws-contour` rebuild is covered by `PERF-1`; the remaining `cursorAll` 2D canvas/readout work has no further queued task after `PERF-W2D`.

## Decisions
1. **Use `Headless` (`checks/browser_life.py`) with `&aa=0` in `test_perf.py` instead of `dump_dom` `--virtual-time-budget`:**
   - *Alternatives:* `checks/headless_dump.py` (`--dump-dom --virtual-time-budget=...`), or SwiftShader with MSAA on.
   - *Why:* `--virtual-time-budget` freezes `performance.now()` (recording `0 ms`), and SwiftShader with 4x MSAA takes `~4.1 s` per `readPixels` step (`> 1000 s` per viewport). `Headless` runs real wall-clock timers, closes the browser tree cleanly in `finally`, and `&aa=0` finishes both desktop (`~298 s`) and `375 px` (`~268 s`) reliably within test timeouts.
2. **Compute `script_part = whole_ms - render_ms - readPixels_ms` and report `render_finish = render_ms + readPixels_ms`:**
   - *Alternatives:* `whole_ms - render_ms` (leaving `gl.readPixels` inside `script_part`).
   - *Why:* Under SwiftShader, `gl.readPixels` takes `~400–740 ms` completing CPU rasterization; folding it into `script_part` would hide JS script improvements (`PERF-1`'s `>= 30 %` script-time floor). Separating `render_finish` (`draw.render + readPixels`, matching `TWIN-GPU.md`) keeps `script_part` strictly equal to JS CPU work (`setU + syncOutlines + positionLabels`).
3. **Probe shadow-pass draw calls with `renderer.info.autoReset = false`:**
   - *Alternatives:* report `renderer.info.render.calls` directly or count `castShadow` flags statically.
   - *Why:* Three.js r170 resets `renderer.info` immediately after `shadowMap.render`, so `info.render.calls` omits shadow-pass calls; disabling `autoReset` for one probe render measures the exact `213` shadow-pass calls directly from the renderer.
