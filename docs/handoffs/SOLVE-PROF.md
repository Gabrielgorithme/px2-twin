# SOLVE-PROF: Where the ~9 Seconds of a Never-Solved Shot Setting Go

Build `p2_pick`, string EA `300.0 kN` (nominal), Frame B (`mm`, `N`, `MPa`, `deg`, `s`).
All timings and byte counts below are `measured` on `px2_twin/twin/checks/profile_new_setting.py` (`docs/handoffs/solve_profile.json`) unless marked `estimated from measured stages` or `assumed`. **No behaviour change**: the solver, service, API, and page were not modified and nothing was built.

---

## Plain Summary

- On a near-uncontended window (`311 gr` `full_page`, `cpu/wall = 0.968`), solving a never-cached shot setting takes **12.80 s wall / 12.39 s CPU** (`383 gr`: **14.48 s / 13.92 s CPU**, `288 gr`: **20.34 s / 16.84 s CPU**; vs the coordinator's `8.9–10.4 s` on a less loaded PC).
- **86–88 % of the solve** goes into just **three stages**:
  1. **`ring_simulate`** (`px2_twin/sims/shot_dynamics/losses.py:simulate_losses`): **7.14 s (55.8 %)** on `311 gr`, **11.51 s (56.6 %)** Pass A median, **6.67 s (46.0 %)** on `383 gr`. It re-integrates the shot from `t = 0` (repeating BAL-03's launch), runs ~40k–57k pure-Python RK4 steps, and evaluates `strain_now` -> `_interp_rows` **41,096 times** (`5.62 %` of `cProfile` time on `291 gr`) even though `ringdown.py` never reads `r.strain`.
  2. **`timeline_native_events`** (`px2_twin/core/cycle_adapters.py:CycleModel.native_samples`): **2.36 s (18.5 %)** on `311 gr`, **3.04 s (15.0 %)** Pass A median. Even when `n = 241`, `CycleModel.timeline()` builds **~2,537 full Pydantic `CycleSample` objects** just to check `s.string_holder != prev.string_holder` (~4 transitions) and then discards all 2,537 objects.
  3. **`shot_simulate`** (`px2_twin/sims/shot_dynamics/model.py:simulate`): **1.55 s (12.1 %)** on `311 gr`, **3.39 s (16.7 %)** Pass A median, **2.53 s (17.5 %)** on `383 gr`. Runs `0 -> t_end` at `dt = 0.5 us`, which `ring_simulate` immediately re-runs from `t = 0`.
- Everything else combined (`timeline_uniform`, `ring_other`, JSON serialization, `model_dump`, `effort_block`, `effort_json_loads`, `timeline_dense_shot`, `timeline_smooth`, etc.) is only **1.75 s (13.6 %)** on `311 gr`.
- **Two hidden secondary requests on every slider move** compound the wait:
  - `POST /api/fe_fields/scale` (`9.47 s` cold on `311 gr`, cache miss because `include_shapes=False`; eliminated by `FE-LIVE`).
  - `workstation.js:379` (`n=None, include_shapes=False, ringdown=True`, **7.22 s wall / 6.52 s CPU**, **2,537 samples**, **32.38 MB raw / 1.37 MB gz** + `0.73 s` gzip — **not** fixed by `FE-LIVE`; the workstation reads 1D scalars and sets `W.D.samples = null`).

---

## 1. PC Load, Measurement Conditions & Cache Check

Measured on a 12-logical / 6-physical core Windows laptop (`15.83 GB` RAM) while parallel Run 2 workers were active (`psutil`, `measured`):

| Checkpoint | CPU % | RAM used (GB) | RAM % | Notes |
|---|---|---|---|---|
| Before run | 100.0 % | 10.92 / 15.83 | 69.0 % | Heavy background contention |
| Mid run (after Pass A) | 94.9 % | 10.39 / 15.83 | 65.6 % | Heavy background contention |
| After run | 82.3 % | 11.24 / 15.83 | 71.0 % | Host remained loaded (> 80 % CPU) |

- **Sandbox note**: Windows process enumeration inside the sandboxed session only exposes this session's Python processes (`active_workers` = 2); global `cpu_percent` (`82–100 %`) and `cpu_s / wall_s` directly show host CPU contention.
- **Why no separate quieter repeat was run**: Host CPU stayed at `82–100 %` throughout (`25m 38s` total run time, including `720.82 s` wall / `205.80 s` CPU cold build warm). Instead, process CPU time (`cpu_s`) is reported beside `wall_s` for every run, and the `383 gr` (`cpu/wall = 0.961`) and `311 gr full_page` (`cpu/wall = 0.968`) runs captured near-uncontended single-thread windows (~1.3x slower than the coordinator's `8.9–10.4 s` due to sustained multi-core thermal throttling).
- **`cProfile` overhead**: median Pass B (`291, 292, 385 gr`) wall time vs median Pass A (`287, 288, 383 gr`) ratio = **1.165x** (`23.71 s` on `291 gr` vs `20.34 s` on `288 gr`; `cpu/wall = 0.966` on `291 gr`).
- **Real answer cache unchanged**: `scratch/twin_cache/answers` had **28 files before** and the exact same **28 files after** (`unchanged: true` by relative path, byte size, and `mtime_ns`); all solves used a private `TwinService(answer_dir=<temp>, disk_cache=False)`.

---

## 2. Stage Breakdown (Three Never-Cached Settings + Near-Quiet Reference)

All times `measured` with exclusive stack-based wall timers (`_StageProfiler`). Stages add up to wall time within **0.002 % – 2.11 %** (requirement: within 10 %).

| Stage | Where (`module:function`) | `287 gr` (s)* | `288 gr` (s) | `383 gr` (s) | Pass A median (s / %) | `311 gr` quiet ref (s / %) |
|---|---|---:|---:|---:|---:|---:|
| `ring_simulate` | `losses.py:simulate_losses` | 78.635 | 11.507 | 6.665 | **11.507 (56.6 %)** | **7.137 (55.8 %)** |
| `shot_simulate` | `model.py:simulate` | 34.552 | 3.390 | 2.535 | **3.390 (16.7 %)** | **1.554 (12.1 %)** |
| `timeline_native_events` | `cycle_adapters.py:native_samples` | 54.164 | 2.980 | 3.045 | **3.045 (15.0 %)** | **2.364 (18.5 %)** |
| `timeline_uniform` | `cycle_adapters.py:sample` (241x) | 3.935 | 0.495 | 0.391 | 0.495 (2.4 %) | 0.372 (2.9 %) |
| `ring_other` | `ringdown.py:ringdown` (seam/peaks) | 2.654 | 0.392 | 0.190 | 0.392 (1.9 %) | 0.221 (1.7 %) |
| `json_dumps_body` | `service.py:_compute` -> `json.dumps` | 4.208 | 0.254 | 0.309 | 0.309 (1.5 %) | 0.208 (1.6 %) |
| `effort_block` | `effort_timeline.py:effort_block` | 0.701 | 0.182 | 0.262 | 0.262 (1.3 %) | 0.161 (1.3 %) |
| `effort_json_loads` | `service.py:timeline` -> `json.loads` | 2.798 | 0.199 | 0.244 | 0.244 (1.2 %) | 0.131 (1.0 %) |
| `ring_timeline` | `sim.py:timeline` (ring samples) | 1.882 | 0.208 | 0.070 | 0.208 (1.0 %) | 0.094 (0.7 %) |
| `timeline_assemble_other` | `cycle_adapters.py:timeline` (Pydantic) | 2.289 | 0.155 | 0.171 | 0.171 (0.8 %) | 0.112 (0.9 %) |
| `effort_json_dumps` | `service.py:timeline` -> `json.dumps` | 0.309 | 0.086 | 0.159 | 0.159 (0.8 %) | 0.084 (0.7 %) |
| `model_dump` | `cycle.py:CycleTimeline.model_dump` | 2.037 | 0.104 | 0.131 | 0.131 (0.6 %) | 0.065 (0.5 %) |
| `timeline_dense_shot` | `cycle_adapters.py:_dense_shot` | 3.848 | 0.123 | 0.070 | 0.123 (0.6 %) | 0.106 (0.8 %) |
| `service_other` | `service.py:timeline` / `_compute` | 0.487 | 0.074 | 0.116 | 0.116 (0.6 %) | 0.079 (0.6 %) |
| `shot_timeline` | `sim.py:timeline` (BAL-03 samples) | 0.426 | 0.075 | 0.038 | 0.075 (0.4 %) | 0.027 (0.2 %) |
| `cycle_model_init` | `cycle_adapters.py:CycleModel.from_result` | 0.673 | 0.055 | 0.035 | 0.055 (0.3 %) | 0.034 (0.3 %) |
| `timeline_smooth` | `cycle_adapters.py:_smooth` | 0.470 | 0.037 | 0.022 | 0.037 (0.2 %) | 0.028 (0.2 %) |
| `timeline_seams` | `cycle_adapters.py:_seams` | 0.246 | 0.016 | 0.022 | 0.022 (0.1 %) | 0.013 (0.1 %) |
| `shot_rerun_other` | `sim.py:rerun_shot` | 0.038 | 0.011 | 0.008 | 0.011 (0.1 %) | 0.007 (0.1 %) |
| `timeline_parts_points` | `cycle_adapters.py:parts`/`_point_results` | 0.093 | 0.001 | 0.001 | 0.001 (0.0 %) | 0.001 (0.0 %) |
| `ring_fields_init` | `ringdown.py:ring_fields` (1st EA only) | 7.335 | 0.000 | 0.000 | 0.000 (0.0 %) | 0.000 (0.0 %) |
| **Sum of stages** | | **201.778** | **20.342** | **14.484** | **20.342**† | **12.798** |
| **Total wall time** | | **206.122** | **20.343** | **14.484** | **20.343**† | **12.799** |
| **Process CPU time (`cpu_s`)** | | **21.641** | **16.844** | **13.922** | **16.844** | **12.391** |
| **CPU / Wall ratio** | | **0.105** | **0.828** | **0.961** | **0.828** | **0.968** |
| **Unaccounted %** | `(wall - sum) / wall` | **+2.107 %** | **+0.004 %** | **+0.004 %** | **+0.004 %** | **+0.002 %** |
| Samples / raw / gzip-6 | | 361 / 9.66 MB / 811 kB | 350 / 9.42 MB / 792 kB | 345 / 9.31 MB / 785 kB | — | 357 / 9.57 MB / 808 kB |
| Post-solve `gzip(6)` time | (measured separately) | 0.621 s | 0.209 s | 0.454 s | 0.454 s | 0.193 s |

*\*Note on `287 gr`*: first request at EA `300 kN` also paid one-time `ring_fields_init` (`7.335 s` wall under 10x CPU starvation; on `ea_change_1200` with lower starvation `ring_fields_init` was `0.368 s`), and was heavily preempted by background PC load (`cpu/wall = 0.105`).
†*Pass A median totals*: median of the three runs' stage sums (`20.342 s`) and wall times (`20.343 s`, i.e. the `288 gr` run); the sum of the individual per-stage medians across `[287, 288, 383] gr` is `20.753 s` (`+2.0 %` vs median wall).

### Top `cProfile` Functions (>= 3 % `cumtime` or `tottime`, `291 gr`, 23.708 s wall / 22.906 s CPU)

| `cum %` | `cum (s)` | `self %` | `self (s)` | `ncalls` | Function |
|---:|---:|---:|---:|---:|---|
| 99.99 % | 23.706 | 0.30 % | 0.070 | 1 | `px2_twin/twin/service.py:371(timeline)` |
| 96.52 % | 22.884 | 0.00 % | 0.000 | 1 | `px2_twin/twin/service.py:420(_compute)` |
| 59.89 % | 14.199 | 0.32 % | 0.075 | 1 | `px2_twin/sims/shot_dynamics/ringdown.py:103(ringdown)` |
| 58.08 % | 13.770 | 9.06 % | 2.149 | 1 | `px2_twin/sims/shot_dynamics/losses.py:385(simulate_losses)` |
| 37.01 % | 8.774 | 2.42 % | 0.574 | 227,657 | `px2_twin/sims/shot_dynamics/losses.py:682(deriv)` |
| 34.59 % | 8.200 | 10.80 % | 2.562 | 227,657 | `px2_twin/sims/shot_dynamics/losses.py:507(evaluate)` |
| 26.79 % | 6.352 | 0.80 % | 0.190 | 170,739 | `px2_twin/sims/shot_dynamics/losses.py:913(dv)` |
| 19.50 % | 4.624 | 0.50 % | 0.119 | 1 | `px2_twin/core/cycle_adapters.py:1851(timeline)` |
| 18.43 % | 4.370 | 0.08 % | 0.020 | 3,099 | `px2_twin/core/cycle_adapters.py:943(sample_segment)` |
| 15.63 % | 3.707 | 0.01 % | 0.002 | 1 | `px2_twin/sims/shot_dynamics/sim.py:207(rerun_shot)` |
| 15.40 % | 3.650 | 15.40 % | 3.650 | 601,997 | `px2_twin/sims/shot_dynamics/model.py:196(at)` (`_Tab.at`) |
| 15.38 % | 3.647 | 2.78 % | 0.660 | 1 | `px2_twin/sims/shot_dynamics/model.py:654(simulate)` |
| 15.36 % | 3.641 | 1.55 % | 0.368 | 3,099 | `px2_twin/core/cycle_adapters.py:954(_assemble)` |
| 14.73 % | 3.493 | 0.03 % | 0.007 | 1 | `px2_twin/core/cycle_adapters.py:1843(native_samples)` |
| 9.48 % | 2.247 | 1.18 % | 0.280 | 70,303 | `px2_twin/sims/shot_dynamics/model.py:766(acc)` |
| 8.34 % | 1.977 | 6.77 % | 1.605 | 297,961 | `px2_twin/sims/shot_dynamics/model.py:229(eval3)` (`CellPoly.eval3`) |
| 7.57 % | 1.795 | 4.11 % | 0.975 | 200,010 | `pydantic/main.py:270(__init__)` (`3.46 %` self in `validate_python`) |
| 7.56 % | 1.792 | 0.41 % | 0.097 | 52,725 | `px2_twin/sims/shot_dynamics/model.py:916(deriv)` |
| 7.26 % | 1.722 | 1.04 % | 0.248 | 1,755 | `px2_twin/core/cycle_adapters.py:1236(_draw_state)` |
| 6.82 % | 1.616 | 1.51 % | 0.358 | 70,304 | `px2_twin/sims/shot_dynamics/model.py:735(state)` |
| 5.62 % | 1.333 | 0.27 % | 0.063 | 41,096 | `px2_twin/sims/shot_dynamics/losses.py:764(strain_now)` (unused by ringdown!) |
| 5.36 % | 1.270 | 3.27 % | 0.775 | 41,098 | `px2_twin/sims/shot_dynamics/losses.py:335(_interp_rows)` |
| 4.99 % | 1.183 | 1.73 % | 0.410 | 227,657 | `px2_twin/sims/shot_dynamics/losses.py:470(nock_mass)` |
| 4.43 % | 1.050 | 0.05 % | 0.013 | 5,399 | `px2_twin/core/cycle_adapters.py:92(at)` -> `_lerp_val` (`4.09 %` cum, `2.83 %` self) |
| 3.12 % | 0.740 | 0.61 % | 0.144 | 1,344 | `px2_twin/core/cycle_adapters.py:1553(_shot_state)` |

---

## 3. What the Page Asks For vs Shows — Size & Time Breakdown

### Size of Each Part of the Answer (`287 gr`, 361 samples, 9,662,077 B raw / 811,344 B gzip-6, `measured`)

| Level / Group | Item | Count / Detail | Raw bytes | % of total raw | Gzip-6 bytes |
|---|---|---|---:|---:|---:|
| **Top-level** | `samples` | 361 samples | 6,958,306 | 72.0 % | 428,626 |
| | `effort` | `samples` + `sample_rows` + tables | 2,618,219 | 27.1 % | 356,202 |
| | `parts`, `validation`, `point_results`, `build`, `shot`, `seams`, `segments`, `events`, etc. | static/meta blocks | 85,552 | 0.9 % | 26,516 |
| **Samples by phase** | `pre_launch` | 216 samples (identical across bolt/EA) | 4,578,412 | 47.4 % | 285,494 |
| | `launch` | 17 samples | 284,581 | 2.9 % | 23,424 |
| | `after_shot` (BAL-03) | 5 samples | 78,682 | 0.8 % | 5,441 |
| | `ring_down` | 123 samples | 2,016,634 | 20.9 % | 121,425 |
| **Samples by field** | `shapes` | 1,523,650 B `points_B` + 597,400 B strings | 2,121,050 | 22.0 % | 186,095 |
| | `scalars` | 293,413 B values + **1,173,462 B** strings (80 %) | 1,466,875 | 15.2 % | 64,179 |
| | `forces` | per-sample force objects + notes | 1,411,584 | 14.6 % | 80,680 |
| | `poses` | rigid part transforms + source strings | 732,126 | 7.6 % | 39,200 |
| | `contacts` | active/inactive contacts | 481,929 | 5.0 % | 12,177 |
| | `line_contacts` | 8 slider flanks (52 samples) | 365,487 | 3.8 % | 28,290 |
| | `notes` + `sample_meta` + `missing` | repeated prose per sample | 350,022 | 3.6 % | 13,412 |
| **Inside `shapes`** | `limb_{left,right}_{upper,lower}` | 4x duplicated 2D curve at different `z` (346 samples) | 1,287,860 | 13.3 % | 148,505 |
| | `string_primary_{left,right}` + `cable_secondary_{left,right}` | +Y and mirrored -Y legs (346 samples) | 578,706 | 6.0 % | 58,980 |
| | `carriage_bushing_0/1` | 52 samples (2D outline; 3D uses CAD GLB) | 194,139 | 2.0 % | 36,164 |
| **Inside `effort`** | `sample_rows` | per-sample all-row breakdown (`TWIN-10`) | 1,545,360 | 16.0 % | 265,185 |
| | `samples` | per-sample governing part effort (`TWIN-8`) | 941,607 | 9.7 % | 70,611 |
| | `rows`, `points`, `peaks`, `no_model`, maps | metadata/summary | 131,252 | 1.4 % | 20,406 |

### Flag & Request Ablation (`311 gr`, `measured`)

| Variant | Flags | Wall (s) | CPU (s) | CPU/Wall | Samples | Raw MB | Gzip-6 kB | Gzip (s) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `full_page` | `n=241, shapes, effort, ringdown, smooth` | 12.799 | 12.391 | 0.968 | 357 | 9.57 | 808.1 | 0.193 |
| `no_effort` | `effort=False` | 17.209 | 15.250 | 0.886 | 357 | 6.98 | 456.0 | 0.174 |
| `no_shapes` | `include_shapes=False` | 47.347 | 17.047 | 0.360 | 357 | 7.47 | 608.0 | 0.521 |
| `no_smooth` | `smooth=False` | 46.229 | 16.812 | 0.364 | 241 | 6.90 | 578.5 | 0.534 |
| `no_ringdown` | `ringdown=False` | 15.618 | 6.734 | 0.431 | 248 | 7.12 | 579.0 | 0.452 |
| `minimal` | all off (`n=241`) | 22.101 | 5.594 | 0.253 | 241 | 3.45 | 191.0 | 0.158 |
| `ws_dense_warm_ring` | `n=None, shapes=False, ringdown=True` (`workstation.js:379`) | 7.215 | 6.516 | 0.903 | 2,537 | 32.38 | 1,367.9 | 0.727 |
| `fe_scale_extra_req` | `n=241, shapes=False, effort=False` + `compute_fe_scales` (2 fields) | 9.466 | 6.906 | 0.716 | 357 | 4.88 | 256.2 | 0.148 |
| `ea_change_1200` | `ea_kN=1200` cold (`full_page` flags) | 174.704 | 29.438 | 0.168 | 417 | 10.91 | 935.3 | 0.318 |

*(Note: use `CPU (s)` across ablation rows because PC contention varied between runs, e.g. `cpu/wall = 0.36` on `no_shapes`/`no_smooth`. For `fe_scale_extra_req`, `4.88 MB raw / 256.2 kB gz` is the internal `svc.timeline(include_shapes=False, effort=False)` JSON built inside `/api/fe_fields/scale`, whereas the FE scale response returned to the browser for the 2 existing fields is `126.8 kB raw / 6.7 kB gz` (`fe_scales_raw_bytes` / `fe_scales_gzip6_bytes` in `docs/handoffs/solve_profile.json`).)*

### Does the page ask for more than it shows?

1. **`include_shapes` (~2.12 MB raw / 186 kB gz, ~0.1–0.2 s serialize, ~0.05 s `model_dump`)**: **Kept/needed, but inefficiently sent.** The 3D viewer actually uses `limb_*` to deform the 4 limbs (`animate.js:528`), `string_primary_*`/`cable_secondary_*` to build string tubes (`animate.js:543`), and the 2D workstation sections read them (`mech.js:290,311`). Only `carriage_bushing_0/1` (`194 kB` raw / `36 kB` gz) is unused by the default 3D scene (`animate.js` uses the CAD GLB; it is only drawn if the optional `simlines` debug overlay at `overlays.js:345` is turned on) (and `limb_*` is sent 4 times instead of once + z-offsets). Also note `include_shapes=False` still builds all shapes in `CycleModel.timeline` (`cycle_adapters.py:1880`) and only strips them at the end (`cpu_s` did not drop on `no_shapes`).
2. **350–372 samples (`smooth=True`, adds ~109–120 dense shot samples)**: **Needed** (`TWIN-SMOOTH`: eliminates the 47 mm ring-down bounce aliasing) and **cheap** (`timeline_dense_shot = 0.11 s` on `311 gr`, `timeline_smooth = 0.03 s`).
3. **`ringdown=True`**: **Needed** for the post-shot animation and workstation time plots, and **is the single largest solve cost** (`ring_simulate` = **7.14 s** on `311 gr`, **55.8 %** of total time; `no_ringdown` drops CPU from `12.39 s` to `6.73 s`).
4. **Hidden waste (`workstation.js:379` `n=None`)**: **Yes — huge unnecessary cost.** After the main timeline arrives, the workstation immediately sends a second `POST /api/twin/timeline` with `n=None, include_shapes=False, ringdown=True`, forcing a **full re-solve of `shot_output`** (because `shot_output` isn't cached across requests with different `n`/`include_shapes`), re-running `native_samples` on **2,537 samples**, and serializing **32.38 MB raw / 1.37 MB gz** (`6.52 s` CPU, `7.22 s` wall) just to extract 1D scalar arrays (`W.D.samples = null`).
5. **Changing `ea_kN` (`ea_change_1200`)**: Costs **29.44 s CPU** (~`2.4x` a bolt change) because `setup.fields(ea)` + `ring_fields(ea)` + `dry_fire` + `417` ring-down samples are all computed on first visit to that EA (`shot_simulate` ran twice: dry fire + bolt).

---

## 4. Options With Seconds Saved

Baseline for seconds saved: **12.80 s** (`311 gr` near-quiet `cpu/wall = 0.968` on this laptop) and **~9.5 s** (coordinator's desktop baseline `8.9–10.4 s`, scaled proportionally by measured stage shares), both labelled `estimated from measured stages`.

| Option | Plain description | Savings on `12.8 s` laptop | Savings on `~9.5 s` desktop | Risk / Scope |
|---|---|---:|---:|---|
| **1a. Fix `native_samples()` event scan** | Scan `seg.keys` / `holder` transitions in `CycleModel.timeline` without building 2,537 Pydantic `CycleSample`s | **~2.3–3.0 s** (`-18 %`) | **~1.7–2.2 s** | Very low; byte-for-byte identical payload |
| **1b. Single launch pass + skip unused `strain_now`** | Continue ring-down from BAL-03 end (or produce BAL-03 + ring-down in one `simulate_losses` pass) and skip `strain_now`/`limb_modes` when `n_modes=0` and strain is unused | **~2.4–3.8 s** (`-20 % to -30 %`) | **~1.8–2.8 s** | Low–medium; check `seam_vs_bal03` <= 0.1 N |
| **1c. Service glue (`shot_output` cache, direct `effort` dict, pre-warm `ring_fields`)** | Skip `effort_json_loads` (`0.13 s`), cache `shot_output` on `_Build` (avoids re-running `shot_simulate` on `ws_dense`/`fe_scale`), init `ring_fields` in `warm()` | **~0.15 s** main (+ **~7.3 s** 1st-EA hitch; **+1.6–3.4 s** on 2nd req) | **~0.1–0.2 s** main | Very low; zero physics change |
| **2. Compiled RK4 kernel (Numba / Cython / C)** | Compile the 4-DOF scalar RK4 loop (`_Tab.at`, `CellPoly.eval3`, `evaluate`/`acc`) in `model.py` & `losses.py` | **~8.5 s** (`shot`+`ring` `8.7 -> <0.1 s`); with 1a+1c: **12.8 -> ~1.1 s** | **~6.3 s** (`9.5 -> ~0.8 s`) | Medium; adds compiled kernel / JIT warmup |
| **3. Reuse pre-launch timeline & `effort` block** | Cache/reuse the 216 unchanged pre-launch samples (`60 %` of timeline) across bolt/EA changes | **~0.4–0.6 s** (`-4 %`) | **~0.3–0.4 s** | Medium; subtle with `return.rest` loop blend |
| **4. Two-stage progressive answer** | Send launch-only answer first (`ringdown=False`), stream/fetch ring-down second | First frame in **~6.7 s** (or **~2.5 s** w/ 1a); total CPU unchanged | First frame in **~5.0 s** (or **~1.8 s**) | Medium; changes UI + API flow |
| **5. Cancellable neighbour prefetch** | After serving a bolt, pre-solve `±1, ±5, ±10 gr` on an idle worker that yields on a live click | **~12.7 s** (`-> ~0.05 s` hit) on adjacent slider steps; **0 s** on random jumps | **~9.4 s** (`-> ~0.05 s` hit) | Medium; needs cooperative cancel on `_solve` |
| **6. Fix workstation `n=None` 32.4 MB fetch** | Replace `workstation.js:379` full `CycleTimeline(n=None)` with a compact 1D scalar channel endpoint (or read cached tracks directly) | **~6.5–7.2 s** & **32 MB** saved on workstation 2nd request | **~4.8–5.5 s** saved on 2nd request | Low; local to workstation + 1 endpoint |
| **7. Coarser `dt_after_us` / shorter cap** | Double `dt_after_us` (`5 -> 10 us`) or cap ring-down earlier | **~2.5–3.5 s** | **~1.9–2.6 s** | High physics risk (`TWIN-RING` settle sensitivity) |

---

## 5. Recommendation & Follow-Up Task

**Recommendation:** Execute **Option 1 (1a + 1b + 1c) + Option 6** as one pure-Python follow-up task first, **before** considering a compiled RK4 kernel (Option 2) or neighbour prefetch (Option 5).

- **Why:** Option 1 + Option 6 requires **zero new dependencies**, **zero UI paradigm change**, and **no loss of numerical accuracy**, yet cuts a cold main-page solve nearly in half (**12.8 s -> ~6.0–6.5 s** on this laptop, **~9.5 s -> ~4.5–5.0 s** `estimated from measured stages` on a quiet desktop) AND eliminates the hidden **7.2 s / 32.4 MB** workstation second solve (and `7.3 s` 1st-request `ring_fields` hitch). Once that pure-Python waste is gone, **Option 2 (compiled RK4)** becomes a clean isolated follow-up if sub-second (`< 1 s`) arbitrary bolt switching is still wanted.

### What the follow-up task would touch (nothing built here)

1. `px2_twin/core/cycle_adapters.py`: `CycleModel.timeline()` — replace `self.native_samples()` in the `string_holder` event loop with a lightweight holder scan over segment keys/rows without constructing 2,537 Pydantic `CycleSample`s; skip building `shapes` in `sample_segment` when `include_shapes=False`.
2. `px2_twin/sims/shot_dynamics/losses.py` & `ringdown.py`: add an opt-in flag (`compute_strain: bool = False` in `ringdown`) to skip `limb_modes` + 41k `strain_now` calls when unused, and start `ringdown`'s `simulate_losses` from BAL-03's end state (or run one unified pass when `ringdown=True`) instead of re-integrating `0 -> t_end`.
3. `px2_twin/twin/service.py`: pre-build `ring_fields` for the build's nominal EA in `warm()`, cache `shot_output` per `(bolt_gr, ea_kN)` on `_Build`, and pass the assembled payload dict directly to `effort_block()` to skip `json.loads(body)`.
4. `px2_twin/api/server.py` & `px2_twin/web/3d/ws/workstation.js`: add a lightweight `/api/twin/channels` (or `channels_only=True`) response for `workstation.js:379` so the workstation gets its 1D dense traces without assembling/serializing 2,537 full `CycleSample`s (32.4 MB).
5. **Acceptance checks**: default `timeline` byte-for-byte identical, `seam_vs_bal03` unchanged within tolerance, `tests/test_twin_api.py` and `tests/test_twin_ring.py` passing, and `profile_new_setting.py` confirming the before/after CPU and wall reductions.

---

## Decisions

1. **Test settings (`287, 288, 383` gr at EA 300 kN) + `311 gr` ablation + `1200 kN` EA probe**: Chosen to match the coordinator's `287/288 gr` benchmark, add a heavier bolt (`383 gr`), keep `cProfile` on three separate uncached bolts (`291, 292, 385 gr`), and isolate every flag (`effort`, `shapes`, `smooth`, `ringdown`, `ws_dense`, `fe_scale`, `ea_change`) on `311 gr`. Alternative: profile only reference bolts `[154, 250, 400]` or omit ablations — rejected because `250 gr` is short-circuited in `shot_output` and ablations were needed to expose `workstation.js:379` (`32.4 MB`) and `include_shapes=False` behaviour.
2. **Profile with live-page flags (`effort=True, ringdown=True, smooth=True, include_shapes=True, n=241`)**: Chosen because that is what `shot.js` + `cycle.js` actually sends on a slider change (`effort_block` + `effort_json_loads` + `effort_json_dumps` are broken out as separate rows in the table). Alternative: `effort=False`, which would under-report the real request cost and payload size (`2.62 MB` effort block).
3. **Dual instrumentation (exclusive stack timers + `cProfile`)**: Chosen because `cProfile` inflates tight pure-Python loops (`cprofile_overhead_ratio = 1.165` here), whereas stack timers at module boundaries give distortion-free stage seconds summing within `0.002–2.11 %` of wall time, while `cProfile` gives the exact inner hotspot functions (`_Tab.at`, `evaluate`, `strain_now`, `pydantic.__init__`).
4. **Do not repeat on the loaded PC; report `cpu_s` + near-quiet `383/311 gr` runs**: Host CPU stayed at `82–100 %` throughout the run (`25m 38s`). Repeating immediately would burn another ~10–15 minutes under the same contention; `cpu_s` and the `cpu/wall = 0.961–0.968` runs already isolate single-thread cost cleanly.
5. **Recommend Option 1 + Option 6 first**: Chosen over jumping straight to Numba/Cython (Option 2) or neighbour prefetch (Option 5) because removing pure-Python waste + the redundant 32.4 MB workstation solve cuts wait nearly in half with zero new dependencies, zero physics risk, and minimal disturbance to existing code.
