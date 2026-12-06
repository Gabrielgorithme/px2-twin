# Spec for PERF-0: measure where the twin's frame time goes (harness + baseline)

Added 2026-12-06 by the coordinator. Part of the TWIN-GPU plan (`run2/specs/TWIN-GPU.md`, read sections 0, 1, 3, 5
and 7 first). Gabriel's goal: the twin plays, scrubs and orbits smoothly, also with FE stress colours on.

### Why
The plan's list of slow spots came from reading code. A first measurement by hand (coordinator, 12-06, table in
`run2/specs/PERF-W2D.md`) found the main cause somewhere else, in the 2D workstation; PERF-W2D fixes that, before
this task if the queue allowed it. This task builds the permanent measuring tool the later tasks use for their
before/after numbers, and ranks what is left. It changes no behaviour. Compare your numbers with that first table
(and with `docs/handoffs/PERF-W2D.md` if it exists), and say which state of the code you measured.

### Work
1. New `px2_twin/web/3d/perf.js`: one exported object `perf`.
   - `perf.on`: false by default, true when the URL has `perfcheck=1` or `perf=1`. When off, every call returns at
     once (one boolean test), so the normal page pays nothing.
   - `perf.time(stage, fn)` runs `fn` and adds its duration to that stage; `perf.count(name, n = 1)`;
     `perf.reset()`; `perf.report()` returns `{ stages: { name: { total_ms, calls } }, counts: {...} }`.
   - `perf.spyGl(gl)` / `perf.unspyGl()`: wraps `bufferData`, `bufferSubData`, `texImage2D`, `texSubImage2D`,
     `texStorage2D`, `compileShader` with counters (the pattern is at the end of
     `docs/fe/twin_gpu/fe_gpu_reference.js`). Only ever called by the check.
   - `perf.watchDom(ids)` / `perf.domCounts()`: one `MutationObserver` per element id (`childList`, `subtree`,
     `characterData`, `attributes`), counting mutation records per id.
2. `viewer.js`, timer marks only: wrap the stages of `setU()` (animation update, bolt and camera, overlays, read-out
   block, `refreshEffort`, `renderLegend`, the "frame" hooks) and of `drawNow()` (`syncOutlines`, `renderer.render`,
   `positionLabels`) in `perf.time(...)`. In `runHooks`, `perf.count("hook:" + name)` and time each hook by index so
   the workstation's `cursorAll` shows as its own line. In `looks.apply`'s caller count `"looks.apply"`. Nothing
   else changes: same order, same calls.
3. New `ws_v/a/perf_check.js`, started by `?perfcheck=1` next to the existing `?fecheck=1` entry in `ws_v/a/a.js`
   (same way: result written into the page for `dump_dom`). For each scenario, 5 warm-up steps then 60 sample steps
   spread over the whole timeline; a step is `setSample(k)`, a synchronous draw and a one-pixel `readPixels` (the
   pattern of `measureSyncFrameTime` in `fe_check.js`):
   - A: colours off (realistic look). B: effort colours. C: FE stress on, the real demo field.
   - Also once: 60 orbit steps on a still sample (camera moved, no `setU`).
   Per scenario report: median and p95 of the whole step, of the script part (everything but `renderer.render`), and
   of each stage; "frame" hook runs per `setU`; DOM mutation records per step for `#tree`, `#effort-legend`,
   `#effort-panel`, `#ws-contour`, `#labels`; GL upload counts per step; `renderer.info` (calls, triangles,
   programs, geometries, textures). Run at the desktop size and at 375 px wide.
4. New `px2_twin/web/3d/test_perf.py`: file hygiene (LF, no external URL, as `test_fe_tex.py` does) and one browser
   run through `checks/headless_dump.py`. It asserts that the report has every scenario, every stage and every
   counter, and that the numbers are finite. No time limit is asserted. Browser closed in a `finally`.
5. `docs/handoffs/perf_baseline.json`: the report of one run, with the date, the commit and how many other workers
   were running (times depend on the PC's load; counters do not).

### Do not
- Change any behaviour, order of calls or output of the page.
- Touch `fe_stress.js`, `ws_v/a/fe_check.js` or `test_fe_tex.py`: GPU-1 runs at the same time and owns them.

### Checks
- `test_perf.py` passes; `test_fe_tex.py` and `test_twin11.py` still pass unchanged.
- With `perf.on` false, `setU` makes no `performance.now()` call through `perf` (read the code path, say so).

### Output
`docs/handoffs/PERF-0.md`: for each scenario a table of stages ranked by time; the counter baseline; the draw-call
count split into meshes, outlines and shadow pass; then a short section "What this changes in the plan": which of
the plan's section 3 items are confirmed large, which are small, and anything large that the plan does not list
(the workstation redraw and `animate.js` are the suspects). `## Decisions`.
