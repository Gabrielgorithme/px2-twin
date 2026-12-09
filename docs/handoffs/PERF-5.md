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

## Three runs in a row (not yet achieved)

12-09, other load on the PC: 3 other run2 workers, CPU 99-100 % (my two trial browsers during runs 1-2).
- Runs 1 and 2: the first page boot exceeded the harness's 180 s wait (`vaReady`). This is harness time, not a gate:
  raised to 300 s, as in the other browser tests in this folder (Decision 3).
- Run 3: **the whole desktop gate passed** (draw calls 493, ratios FE on/off 1.13 and D/C 0.89 in the clean run). The
  phone pass failed: `phone_375 fe_stress: contour_legend_mutations_per_step=3.6 > 3`. This is the first phone pass
  on merged main (before the merge, 12-07, it passed). See Next steps 1.

## The PC's real numbers (`checks/perf_real.py`, visible Edge, RTX 3060 Laptop, D3D11) — measured under load

`docs/handoffs/perf_real/perf_real_pc_2026-12-09_loaded.json`. 1896 x 940 buffer, DPR 1, MSAA on, shadows on,
detail `full`. **CPU load 99.8 % at start (other agents' runs), 39.5 % at the end**: these frame times are not
against the targets, only an upper bound.

| Scenario | median ms | p95 ms | fps | draw calls | `draw.render` ms | script ms (setU + labels) | target |
|---|---|---|---|---|---|---|---|
| A colours off | 190.1 | 317.3 | 5.3 | 500 | 132.2 | 49.9 | — |
| B effort | 166.1 | 625.7 | 6.0 | 500 | 127.1 | 48.6 | — |
| C FE live | 190.7 | 1036.9 | 5.2 | 500 | 144.2 | 63.5 | — |
| D FE synthetic 20 parts | 185.7 | 870.4 | 5.4 | 500 | 157.3 | 66.6 | p95 ≤ 16.7: **not met under load; re-measure quiet** |
| E 15 FE parts x 3 cases (bare scene) | 2.0 | 10.8 | 500 | 15 | — | — | p95 ≤ 16.7: **met** (plan's ≤ 5 ms median: met) |
| Setting seen before (6 tries) | 960 median to drawn (apply 895) | | | | | | "before" ≈ 800 ms; 0 scale requests |

Reading: the graphics card itself is fast (E: 1.19 M triangles in 2 ms). In the full twin, `renderer.render` takes
130-160 ms per frame with 500 calls plus a shadow pass (`setU` marks the shadow dirty on every step). That is CPU-side
submission time, and at 100 % CPU from other agents it can't be separated from contention. The overlays stage is
10-15 ms per frame (5-8 % of the frame, ~22 % of the script part), which bears on releasing PERF-2 (see below). The
revisit times (16.2 s, 2.8 s, 0.70, 0.96, 0.52, 0.58 s) include a cold first try. The coordinator's ≈ 800 ms "before"
was idle-PC time.

## The phone (one link, one tap)

1. On the PC: `python -m px2_twin.cli serve --host 0.0.0.0` (or the tunnel you already use for the phone).
2. On the phone: `http://<PC address>:8765/web/3d/ws_v/a/index.html?build=p2_pick&perf=1`, then **More → Measure
   (10 s × 4)**. It takes about 1-2 min. Then tap **Copy JSON**.
3. Paste it into `docs/handoffs/perf_real/perf_real_phone_<date>.json` (or send it to the coordinator).
Without `?perf=1` the Measure entry is absent (gated in `test_perf.py`: `hasMeasureNoFlag is False`).

## Still unknown
- The PC's real frame times on a quiet PC (this run was at 100 % CPU).
- The phone (not measured: Gabriel's tap).
- The integrated Intel UHD chip (the PC has one; not measured. A run with Edge forced to the iGPU would give it).

## PERF-4 (merged outlines): worth queueing? Not yet decided

Draw calls are 279 meshes + 227 outlines = 506 orbiting. PERF-4 would remove most of the 227 outline calls (-45 %).
`draw.render` is the largest stage measured (~75 % of the frame), which points toward draw-call-bound submission.
But it was measured at 100 % CPU, so it doesn't yet meet the plan's "only on evidence" bar. Decide after the quiet
re-measure: queue PERF-4 if `draw.render` stays above ~8 ms on a quiet PC while E stays near 2 ms.

PERF-2 (overlays, released 12-09 to run after PERF-5): overlays take 10-15 ms per frame under load (5-8 % of the
frame), with 27 geometries, 22 materials and 5 labels allocated per step. Worth doing. Its gate ceiling is in place
(`overlay_allocations_per_step`), for PERF-2 to lower.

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

## Next steps (for the next session)
1. **Phone contour 3.6 > 3** (`#ws-contour`, `fe_stress`, 10 phone steps). Main's GPU-MOVE made the FE contour box
   carry up to five live writes per sample (`.fe-peak-u` text and `data-u`, the load text node, status class and
   text, `ws/workstation.js` ~240-262), and a load-case switch rebuilds it (`innerHTML`, weighted by added nodes in
   `perf.js recWeight`). Desktop is at exactly 3.0 over 30 steps. First log the per-record mutations for one phone
   run (`perf.domMutations`). If it's the moving-load fields, trim writes (for example, skip the `data-u` attribute
   when only the text is read) rather than raise the limit. The limit is the spec's.
2. Then `python -m pytest px2_twin/web/3d/test_perf.py` three times in a row with one other worker busy (each run
   ~7-13 min). Name the worker in this file.
3. Re-run `python px2_twin/web/3d/checks/perf_real.py` on a quiet PC (CPU < 30 % before) and replace the table
   above. Then settle PERF-4.
4. Trials are reproducible: start a server, then `python px2_twin/web/3d/checks/break_trials.py <url> combined`,
   then `python px2_twin/web/3d/checks/replay_gate.py` (needs the clean desktop JSON in `scratch/desk_merged.json`,
   taken from a `-s` gate run).
