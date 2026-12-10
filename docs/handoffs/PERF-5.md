# PERF-5: one counter gate, and real frame rates on the PC's graphics card (and the phone, one link one tap)

Branch `run2/PERF-5`, sessions of 12-07 (harness, Measure entry, `perf_real.py`) and 12-09 (merge of main, limits
re-recorded on the current build, break trials, the PC's real numbers, this file).

## What is in the gate (`px2_twin/web/3d/test_perf.py`)

One headless run (SwiftShader, `?perfcheck=1`, desktop 1600 x 1000 then phone 375 x 812 DPR 2). Every assertion is a
counter or a same-run ratio; **no time in ms is asserted** (times are written to the report only). Limits are read
from `docs/handoffs/perf_baseline.json` → `"limits"`, each with a one-line `reason`.

| Limit key | Gate | Recorded 12-09 (desktop, merged main) |
|---|---|---|
| `hook_frame_per_step` | exactly 1 per `setU` in playback, 0 while orbiting | 1 / 0 |
| `looks_apply_per_step` | 0 | 0 |
| `new_materials_selected_60_steps` | 0 | 0 |
| `fe_uploads_per_step_vs_off` | 0 GL uploads per step, FE on minus FE off (scenarios C and D vs B) | 0 (all 5 upload kinds) |
| `compile_shader_after_warmup` | 0 | 0 |
| `max_fe_shader_programs` | ≤ 4 | 4 |
| `hidden_panel_mutations_per_step` | 0 in `#tree`, `#effort-legend`, `#effort-panel` | 0 |
| `contour_legend_mutations_per_step` | ≤ 3 in `#ws-contour` | ≤ 3.0 (FE synthetic) |
| `orbit_shadow_renders` | 0 shadow-map renders (and 0 dirty flags) orbiting a still pose | 0 |
| `fe_scale_requests_on_setting_change` | 0 requests to `/api/fe_fields/scale` (FE-LIVE) | 0 |
| `scale15_steady_uploads` | 0 uploads and 0 compiles in 300 steady frames of scenario E (15 parts x 3 cases) | 0 |
| `overlay_allocations_per_step` | ceiling only: geometries ≤ 30.5, materials ≤ 24, labels ≤ 5.5 (recorded + 10 %) | 27.4 / 21.67 / 4.97 |
| `draw_calls_playback_max` | ≤ 517 (493 + 5 %) | 493 |
| `draw_calls_orbit_max` | ≤ 531 (506 + 5 %) | 506 (279 meshes + 227 outlines) |
| `draw_calls_orbit_shadows_on_max` | ≤ 532 (507 + 5 %) | 507 |
| `ratio_fe_on_vs_off_max` | ≤ 1.15, median of 30 interleaved steps | 1.129 |
| `ratio_scen_d_vs_c_max` | ≤ 1.30 | 0.894 |
| `paired_refresh_effort_reduction_pct_min` | ≥ 60 % (same-run pair) | passes (desktop run 3) |

The phone pass re-checks hooks, looks, hidden panels, contour, compiles, draw calls, FE uploads and orbit shadow
renders at 375 px (`lite` detail).

## Break trials (each counter broken on purpose; nothing on disk was changed)

`px2_twin/web/3d/checks/break_trials.py` serves a broken copy of one JS file to the browser through CDP
`Fetch` interception, so every source file stays untouched and there is nothing to revert (`git status` clean
after each trial). The one-trial-per-run mode took more than 15 min per trial on the loaded PC, so the eight breaks
ran together in one run (`... break_trials.py <url> combined`, 8.3 min, 4 files patched, browser closed, 0 processes
left). `checks/replay_gate.py` then fed that run to `test_perf._assert_report`. At each failure it recorded the
message, restored only that counter's fields from the clean merged run, and replayed until the gate passed. The two
counters whose fields were restored together with another (contour, orbit shadow) were also spliced alone into the
clean run.

| # | Break (file) | Gate message |
|---|---|---|
| 1 | `refreshEffort({ hooks: true })` from `setU` (viewer.js) | `effort: hook_frame_per_step=2 != 1` |
| 2 | position attribute `needsUpdate` in every FE paint (fe_stress.js) | `fe_stress: fe_uploads_per_step_vs_off[bufferSubData]=40 > 0` |
| 3 | 10 extra overlay meshes per group per update (overlays.js) | `colours_off: overlay_allocations_per_step[geometries]=67.067 > 30.5` |
| 4 | attribute write on hidden `#tree` each step (viewer.js) | `colours_off: hidden_panel_mutations_per_step[#tree]=1 > 0` |
| 5 | `fe.lastPaintMs` back in the contour signature (ws/workstation.js) | `fe_stress: contour_legend_mutations_per_step=4 > 3` |
| 6 | `shadowDirty()` in every `drawNow` (viewer.js) | `orbit_shadow_renders=30 > 0` |
| 7 | per-material FE program key `px2-fe-${mode}-${m.uuid}` (fe_stress.js) | `max_fe_shader_programs=122 > 4` |
| 8 | 30 extra unculled meshes in the scene (viewer.js) | `colours_off: draw_calls=523 > 517` |

The combined run also tripped `paired_refresh_effort_reduction_pct_min=42.1 < 60` (from break 1) and the harness's
own `pass=False`. No compile happened after warm-up even with break 7: the extra programs compile during warm-up, and
the program-count limit is what catches them.

## Phone contour legend: 3.6 → 2.7 records per step (fixed 12-09 evening)

Logged per write at 375 px (10 phone steps, now 41 samples apart on the 372-sample timeline): each step crosses a
phase, so the peak u, the load text and the status badge all really change, and the load case flips twice
(shot ↔ latched: one rebuild each, 4 records, which the TWIN-GPU design allows once per signature). GPU-MOVE had added
two writes per sample beyond the design's three text nodes: the exact `data-u` attribute and the badge class. Now the
peak (text + `data-u`) and the badge (class + text) each change as one detached-node swap (`ws/workstation.js`), so a
sample step costs at most 3 records. Measured with the same weighting as `perf.js`: per step 4, 3, 2, 3, 3, 0, 4, 3,
3, 2 = **2.7** (was 36 / 10 = 3.6). `data-u` stays exact (0.068 shown = live u 0.068); `fe_check.js` still reads it.

## Three runs in a row (3 of 3 after the contour fix: passed)

12-09, other load on the PC: 3 other run2 workers, CPU 99-100 % (my two trial browsers during runs 1-2).
- Runs 1 and 2: the first page boot exceeded the harness's 180 s wait (`vaReady`). This is harness time, not a gate:
  raised to 300 s, as in the other browser tests in this folder (Decision 3).
- Run 3: **the whole desktop gate passed** (draw calls 493, ratios FE on/off 1.13 and D/C 0.89 in the clean run). The
  phone pass failed: `phone_375 fe_stress: contour_legend_mutations_per_step=3.6 > 3`. This is the first phone pass
  on merged main (before the merge, 12-07, it passed). Fixed in the evening (section above).
- Evening run 1 after the contour fix (21:47 → ~22:05, other run2 workers' browsers on the PC, CPU 94-97 % sampled
  around it): **all 5 `test_perf.py` tests passed, desktop and phone.**
- Evening run 2 (22:23:25 → 22:36:27, 13.0 min): **5 passed**, exit 0. Busy at the same time: another worker's
  GPU-3 browser test (`test_zz_gpu3_only_tmp.py`, then `test_zz_gpu3_timing_tmp.py`), a merge-suite shard
  (`shot_dynamics`, `string_opt`, `test_twin_ring`) and two of its uvicorn servers; CPU 35 % sampled at the start,
  50 % at the end.
- Evening run 3 (22:36:32 → 22:46:54, 10.4 min, started right after run 2): **5 passed**, exit 0. Busy at the same
  time: GPU-3's timing browser test and another worktree's `test_va_look.py` + `test_fe_tex.py` + `test_perf.py`
  pytest.
- Three in a row after the last code change (runs 1-3 of the evening): passed.

## test_fe_tex.py on this branch (12-09 late evening): one failure, not from PERF-5
The previous session's "12 min stall" was load, not a hang: `test_export_all_idempotent_and_never_solves` takes
247 s and the browser self-test 591 s here (`--durations`, 23:08-23:24, other workers busy); a 20 min harness limit
cut the first try. Result: **18 passed, 1 failed**: `test_fe_tex_browser_selftest`, only `moving.hot_spot_ok` false
(every other `_ok` true, 0 console errors). Sample 92 → 107: pin travel -33.681 mm, hot vertex travel -34.747 mm,
diff **1.066 mm > 0.95 mm** (one station). Hot vertex offsets from the pin at samples 82/92/107: -0.64, +0.16, -0.91 mm.
Why it is not this branch: `hot_spot` is the argmax of `u` within ±5 mm of the pin on the MidPlateV2 full mesh
(`fe_check.js:510-532`); its inputs are the exported field, the display mesh and `_check/moving_5samples`. PERF-5
changes none of them (its JS changes: perf counters, the `?perf=1` Measure row, two DOM writes in the contour
legend). Those inputs were last re-exported in `ce36aada` (FE-EXPORT, 12-09 18:36: MidPlateV2 dmesh
`944c0ad69b2c` → `77e3592d0e12`, `moving_5samples` 795 → 893 kB), after FE-EXPORT's passing run 5. So main should
show the same failure; it is the FE-EXPORT / FE-MOVE owner's to settle (re-pick the station spacing tolerance or the
display mesh), not PERF-5's, and I changed no threshold.
Confirmed: a second run of the self-test alone (23:25-23:36) gives the **same numbers exactly** (diffs 0.798 and
1.066 mm, `hot_spot_ok` false, all else true): deterministic, not load. `git diff main HEAD -- data/ tools/fe px2_twin/api
px2_twin/web/3d/ws_v/a/fe_check.js px2_twin/web/3d/test_fe_tex.py` is empty, so main has the same inputs.

## Resume 12-10 after FIX-FETEX merged (main 676554cc merged into this branch, no conflict)
- FIX-FETEX's 2.5 mm `hot_spot` tolerance and FIX-PERF's hook fix are now on this branch. No PERF-5 code changed.
- Targeted set 11:12-11:46: **23 passed, 1 failed**: `test_fe_tex_browser_selftest` hit its 600 s wait for
  `#va-fe-check` (TimeoutError, no assertion reached). Rerun of the self-test alone 11:50-12:05: same timeout
  (14.5 min wall). CPU load read 100 % and 94 % during the runs (other workers' FE/browser jobs).
- A/B: the same self-test on a clean detached checkout of `main` (12:07-12:18, temporary worktree, removed after)
  did not even get past the server warm-up (`p2_pick did not warm`, 11.0 min). So the PC was too loaded for this
  test on either side; the timeout is load, not this branch. PERF-5's runtime JS changes are all behind `perf.on`
  except the two one-node contour swaps, which `fe_check.js` reads fresh (`querySelector(".fe-peak-u")`) and which
  passed the self-test on 12-09 (all `_ok` true except the then-open `hot_spot_ok`).
- The three gate runs of 12-09 stand (Gabriel 12-10). To confirm on a quieter PC: `python -m pytest -q -s
  px2_twin/web/3d/test_fe_tex.py -k browser_selftest` (about 250 s idle).

## Resume 12-10 afternoon: the fe_tex self-test timeout is load, shown side by side with main
- Targeted re-run of `test_fe_tex.py -k browser_selftest` (14:39-14:53, CPU 100 %, 42 python and 13 Edge processes of
  other workers): same `TimeoutError` at the 600 s wait (call 645 s, setup 131 s).
- A/B at the same time on the same PC (`scratch/fe_probe.py`: own server per checkout, the test's exact URL and
  pre-warm, a debugger sample of where `fe_check` is every 45 s): this branch vs a clean detached `main` at
  `bc6b2526` (temporary worktree with a copy of the twin cache, removed after).
  | | server warm | `runFeCheck` started | last stage (line 1573) | result written | not ok |
  |---|---|---|---|---|---|
  | main | 18 s | 111 s | 635 s | **834 s** | `fe_live_ok` |
  | PERF-5 | 20 s | 116 s | — | **827 s** | `fe_live_ok` |
  Both pass every other `_ok`, both leave 0 browser processes. Both exceed the test's 600 s by the same ~230 s and fail
  the same timing-based item (`fe_live_ok` includes `speedup_ok`, an old/new ms ratio ≥ 3, which is wall-clock), so
  the failure is the PC's load and identical on main. PERF-5 changes no file `fe_check.js` depends on except the
  contour legend's node swap, which it re-reads by selector. No threshold or wait changed.
- To confirm on a quieter PC: `python -m pytest -q -s px2_twin/web/3d/test_fe_tex.py -k browser_selftest`.

## The PC's real numbers (`checks/perf_real.py`, visible Edge, RTX 3060 Laptop, D3D11)

**Evening run (12-09 21:44, the one to use):** `docs/handoffs/perf_real/perf_real_pc_2026-12-09_evening.json`.
1896 x 988 buffer, DPR 1, MSAA on, shadows on, detail `full`, 0 console errors, 0 browser processes left. CPU was
20 % when I started it, but `perf_real` logged **97 % at its start and 68 % at its end** (other agents came back), so
this is *partial load*, not a quiet PC. Frame times measured, 10 s per scenario.

| Scenario | median ms | p95 ms | fps (median) | draw calls | `draw.render` ms | script ms (setU + labels) | target |
|---|---|---|---|---|---|---|---|
| A colours off | 30.4 | 121.3 | 32.9 | 505 | 37.6 | 15.7 | — (first scenario: warm-up spikes in p95) |
| B effort | 30.3 | 36.5 | 33.0 | 500 | 11.0 | 14.9 | — |
| C FE live | 36.3 | 42.5 | 27.5 | 500 | 12.6 | 16.9 | — |
| D FE synthetic 20 parts | 36.3 | 42.5 | 27.5 | 500 | 12.8 | 16.5 | p95 ≤ 16.7: **not met (42.5, x2.5)** |
| E 15 FE parts x 3 cases (bare scene) | 1.9 | 4.2 | 526 | 15 | — | — | p95 ≤ 16.7 and median ≤ 5: **met** |
| Setting seen before (6 tries) | 923 median to drawn (apply 905) | 1409 | | | | | "before" ≈ 800 ms (idle PC): not better here, under partial load; 0 scale requests |

Script split per frame (C): `setU.anim` 5.0, `setU.hooks` 4.2, `setU.overlays` 3.6, `setU.readout` 2.2,
`refreshEffort` 1.5 ms. Draw-call split: 266 meshes + 227 outlines + 1 ground = 494 (shadow pass 195 more when the
shadow map is dirty).

Reading: the graphics card is not the limit (E: 1.19 M triangles in 1.9 ms). A twin frame is about 30-36 ms =
script ~16 ms + `renderer.render` ~11-13 ms + browser overhead. Reaching 16.7 ms needs both halves cut roughly in half:
no single pending task does it. The earlier run under 100 % CPU (`perf_real_pc_2026-12-09_loaded.json`: 166-190 ms
median) is kept only as the loaded upper bound.

## The phone (one link, one tap)

1. On the PC: `python -m px2_twin.cli serve --host 0.0.0.0` (or the tunnel you already use for the phone).
2. On the phone: `http://<PC address>:8765/web/3d/ws_v/a/index.html?build=p2_pick&perf=1`, then **More → Measure
   (10 s × 4)**. It takes about 1-2 min. Then tap **Copy JSON**.
3. Paste it into `docs/handoffs/perf_real/perf_real_phone_<date>.json` (or send it to the coordinator).
Without `?perf=1` the Measure entry is absent (gated in `test_perf.py`: `hasMeasureNoFlag is False`).

## Still unknown
- The PC's frame times on a truly quiet PC: the evening run had other agents' load (CPU 97 % at start, 68 % at end).
  Expect somewhat lower script ms when idle; the conclusion (D misses 16.7 ms, PERF-4 and PERF-2 both worth doing) is
  unlikely to flip, since D's p95 is 2.5x the target.
- The phone (not measured: Gabriel's tap).
- The integrated Intel UHD chip (the PC has one; not measured. A run with Edge forced to the iGPU would give it).

## PERF-4 (merged outlines): worth queueing? **Yes**

The rule set in the first session was: queue PERF-4 if `draw.render` stays above ~8 ms on a quieter PC while E stays
near 2 ms. Measured: `draw.render` 11.0-12.8 ms (B, C, D), E 1.9 ms. Outlines are 227 of 494 calls (46 %). If
submission scales with calls, merging them saves up to ~5-6 ms of a 30-36 ms frame (~15 %). The ms are measured;
the saving is an estimate (assumed linear in calls). It does not reach the 16.7 ms target alone; the script half
(~16 ms, of which overlays 3.6 ms = PERF-2) has to shrink too.

PERF-2 (overlays, released 12-09 to run after PERF-5): 3.6 ms per frame (10-12 % of the frame, 22-24 % of the
script), 27 geometries, 22 materials and 5 labels allocated per step. Worth doing. Its gate ceiling is in place
(`overlay_allocations_per_step`), for PERF-2 to lower.

## Look lock (Gabriel 12-09, tag `twin-look-2026-12-09`)
Options added: only the Measure entry, shown with the `?perf=1` URL flag (off by default; `test_perf.py` checks it is
absent without the flag). The default view is unchanged: the contour fix writes the same HTML (same peak text,
`data-u`, badge class and text), only as one node swap instead of two writes.

## Decisions
1. **Merged main into `run2/PERF-5`** (256 commits behind, one CSS conflict: VIEW-BLACK block and the PERF-5
   Measure block, both kept). Alternative: leave it to the orchestrator. Rejected: the gate's draw-call limits were
   recorded on the 12-06 build and fail on main's 12-07 build (493 > 488). The gate has to be checked on the code it
   will guard.
2. **Draw-call limits re-recorded** on merged main: 493 / 506 / 507 + 5 % (was 465 / 478 / 479 + 5 %). The spec
   defines the limit as "the value recorded now plus 5 %", and the +28 calls are main's new parts (230 CAD parts),
   not a leak.
3. **Boot wait 180 → 300 s** in `test_perf.py` (harness time only, like the other browser tests here and FE-TEX's
   600 s). No counter changed.
4. **Overlay allocations get a ceiling** (recorded + 10 %: 30.5 / 24 / 5.5 per step), because the acceptance lists
   them among the gated counters. The spec reserves the real limit (0) for PERF-2, so this one only stops them
   growing. +10 % rather than +5 % because the count moved 3 % between the 12-06 and 12-09 runs.
5. **Break trials served through CDP Fetch** rather than edited on disk: nothing to revert, and no risk of leaving a
   break in the tree. Run as one combined run and replayed per counter, because separate runs took more than 15 min
   each on the loaded PC.
6. **`perf_real.py`'s leftover check now uses this run's own browser profile** (`profile_alive`). The PC is shared,
   so other agents' Edge processes started during the run were flagged as leftovers. Other new PIDs are still
   recorded (`new_other_browser_pids`). The Measure wait went from 200 s to 900 s (the 4 x 10 s plus FE preload,
   scenario E and 6 revisits under load took longer than 200 s).
7. **Phone contour: trimmed the writes, kept the spec's limit of 3.** The peak and the status badge each change as
   one node swap instead of two writes each. Alternatives: raise the limit to 4 (rejected: the limit is the spec's,
   and 3.6 was GPU-MOVE's two extra writes, not new information shown); drop `data-u` (rejected: `fe_check.js` reads
   the exact peak from it); count the phone over more steps (rejected: changes the check). Case-switch rebuilds stay
   (4 records each), as the design builds the HTML once per signature and the case is part of it.
8. **PERF-4 worth queueing: yes** (`draw.render` 11-13 ms > the 8 ms bar set before measuring, E 1.9 ms). Not
   queued by me: the queue is the coordinator's (run2/ is read-only).

## Next steps (for a later session, optional)
All acceptance lines are met (three gate runs in a row passed 12-09 evening). Left, optional:
1. Only if the PC is idle (CPU < 30 % at start *and* end in the JSON): re-run
   `python px2_twin/web/3d/checks/perf_real.py` and add the rows; the PERF-4 answer does not depend on it.
2. Break trials are reproducible: start a server, then `python px2_twin/web/3d/checks/break_trials.py <url> combined`,
   then `python px2_twin/web/3d/checks/replay_gate.py` (needs the clean desktop JSON in `scratch/desk_merged.json`,
   taken from a `-s` gate run).
3. The phone numbers: Gabriel's tap (section "The phone").
