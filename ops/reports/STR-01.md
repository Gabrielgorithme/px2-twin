# STR-01 Baseline and metrics
Branch `task/STR-01`, 1 commit (recreated under the px2-winder identity after the SUP send-back), 2026-11-30, WINDER.

## Result
`docs/strings/baseline.md` defines the draw-curve metrics and gives the target build's baseline across E 30–40 GPa. It also covers convergence and cross-checks. The metrics code is `px2_twin/sims/string_opt/metrics.py` (`run_metrics`, `curve_metrics`). The runner is `px2_twin/sims/string_opt/baseline.py`, which writes `docs/strings/baseline_metrics.json` and `baseline_curve_E35.csv`. There are 7 new tests.

| E 35 (assumed), all `simulated` | Value |
|---|---|
| Peak hook (at the nut, full draw; monotonic, no let-off) | 517.0 N (443.2 / 590.9 at E 30 / 40) |
| Stored energy ΔU | 19.76 J (16.94 / 22.59) |
| Fill factor ΔU/(F_peak·stroke) | **0.2625** (E-free) |
| Peak strain | 1.0004 % (E-free) |
| Stroke / brace x | 145.60 mm / −38.05 |
| Cam rotation | 85.5° (34.5° margin to the ~120° assumed limit) |
| Brace Tp / Ts | 18.7 / 25.0 N |
| Full-draw Tp / Ts | 264.2 / 360.1 N (302 / 412 at E 40) |
| Axle load at full draw | 618 N at −158.9° in B: 569 N axial (compression), 243 N transverse, 23.1° off the limb chord |

Found and acted on:
1. Brace slack was checked on the primary only. I added the `draw_brace_cable_tension` check (Ts > 0). It passes on both presets. This tightens a check and does not relax one. Logged as a decision.
2. Ripping a 25 mm stadium strip to 20 mm does not give the `scaled_25mm` section. One edge ripped adds 3.4 % force and a rectangular strip adds 9.0 %. At E 40 the nut sees 611 or 644 N, which is over the 600 N overload. Request CORE-1796070253 filed for a schema section mode.
3. Fix #34's ×0.49 scaling under-sizes the cable by 5 % (343 against 360 N). The lever ratio is 1.363 here and 1.328 in the 1054 N case.
4. At E 40 the frozen build is at 591 N, 9 N under the 600 N overload.

## Acceptance
| Line | Status | Number | Command |
|---|---|---|---|
| Reproduces 517 N, 19.8 J, 1.00 %, 145.6 mm from the twin | PASS | 517.01 N, 19.762 J, 1.0004 %, 145.596 mm | `python -m pytest -q px2_twin/sims/string_opt -k reproduces` |
| Metrics defined: fill factor, stored energy, peak strain, axle load and direction, cam rotation, brace tension, string and cable tension | PASS | baseline.md §2 table, code `metrics.py` docstring; fill factor 0.5 / 1.0 on linear / constant synthetic curves | `python -m pytest -q px2_twin/sims/string_opt -k "fill_factor or axle or tensions"` |
| Work on the hook = limb energy gain within a stated tolerance | PASS | W − ΔU = −0.45 mJ (−0.002 %) against a 0.01 J tolerance; pointwise dU/dx − F_hook ≤ 0.020 N | `python -m pytest -q px2_twin/sims/string_opt -k work` |

Full suite: 36 passed (`python -m pytest -q`, 338 s). Step halving twice on the draw step, the RK4 steps and the cam polyline: every metric holds to 5 significant figures (baseline.md §4).

## Assumptions
- E = 35 GPa, range 30–40: `assumed` (handoff 3.1, fix #33 open). Every force is shown across the range.
- Section `scaled_25mm`, I = 191.2 mm⁴ per limb: `assumed`. See Result item 2.
- Cam rotation limit about 120°: `assumed` (lane brief).
- Geometry (clamp, free length, axle offset, cam pitch curves, Load string lengths, post B(−188.187, ±27.677)): CAD, from the frozen snapshot `2026-11-29_baseline`.
- Euler ratio 0.57: an indicator only, not a check.

## Alternatives considered
None. This task is a baseline.

## What I did not do or check
- No new geometry from the CAD. The snapshot is the 2026-11-29 one; CAD-02 has not delivered the anchor envelope.
- The 4 mJ brace-U difference against the handoff solver: brace x and Tp agree to 10⁻⁴, and the cause was not traced.
- The sweep never solves the first 2.1 mm of stroke. Its effect, at most 0.7 mJ, is bounded but not removed.
- Hand force at the lever is not part of these metrics. It belongs to the carriage chain.
- No 3D effects: the limb z stack, twist, or the cable leaving the plane.
- The handoff curve comparison checks the port of the code, not the physics, because the two codes share the model.

## For the next lane
- STR-02: `run_metrics(with_overrides(load_preset("frozen_2026_11_29"), delta_Lp_mm=, delta_Ls_mm=, secondary_post_B=, limb_width_mm=, limb_thickness_mm=, E_GPa=), load_snapshot())` takes 2–4 s per case. Discard `slack=True`. Run at E 35 and scale forces by E/35 (exact to 10⁻⁶).
- 41 J stored at 517 N over a 145.6 mm stroke needs a fill factor of 0.545. Today's is 0.2625, and a linear spring gives 0.5.
- At full draw 92 % of the axle load is axial: the limb is loaded as a column. Fix #36 is the lever for this.
- CORE: request CORE-1796070253 (section mode for a ripped strip).
- Trigger and carriage: with E unmeasured, the nut can see 591 N at E 40 with the current section, or 644 N with a rectangular rip.
