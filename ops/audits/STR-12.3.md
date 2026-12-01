# Audit STR-12 #3 — PASS

Branch `task/STR-12`, commit 69fa532 (base 2247836, which is `origin/main` as merged in ed1eebf), 2026-12-01, auditor AUD-W2 on WINDER. Re-audit after STR-12.1 (AUD-W2, rework) and STR-12.2 (AUD-M, rework, one finding).

`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. `S` = `C:\PX2work\run\AUD-W2.scratch\r3`. `S\base` and `S\branch` are `git archive` copies of 2247836 and 69fa532. My scripts are in `S\tools`. Every number is `simulated` unless labelled otherwise; E and μ are `assumed`.

## What it has to do (A.1, my words; written before reading the report, `S\A_notes.md`)

The crank (pivot B(−229.89, 6)) pulls the carriage rearward. Its rear pin is at z 6 and its front pin at z 17, both in sliders in the slots. The string sits on the hook plates (|y| 8.1–10.0) at the seat C(−2.8, 19.5). carriage_statics has to carry the rigid-carriage, Coulomb-slot and slider-crank statics from the brace through full draw (rear pin −180.843) to the rear stop (−183.520). It must use the hook-held string force, with the outer face 10.0 as the worse case.

It has to give:
- the hand force at the grip (as-built ArmSpacer 216.77, frozen 228.96) against 100 / 120 / 150 N, and the position of the peak over the whole travel on the hooks;
- C, N1, N2, flank and pin at the rear stop at E 30/35/40, μ 0.1/0.2/0.3, on both levers;
- every check that passes at full draw and does not pass at the rear stop. After STR-12.2 this includes the twin's Winkler pin/flank model, `slider_beam`;
- no pin conclusion while the x-bending of the rear pin is unmodelled (STR-12.2 O1);
- the plate side load and its bending, the strain row, and the lever row showing 112;
- the old range bit-identical, convergence, the requests, and a green suite.

## Assumptions: mine vs the builder's

Unchanged from STR-12.1 and STR-12.2; both tables were derived from primary sources, and rework 2 changes no input, geometry or model. The one new modelling step is feeding `slider_beam` a replaced `points` list. I checked that this is a valid way to evaluate it: `slider_beam/sim.py:192-193` reads nothing from carriage_statics except `cs.points`, and takes the point with the largest |N1|, |N2|. So swapping `points` by `model_copy` evaluates the unedited model on the given list, with no mixing of other fields.

## Earlier findings

| # | Status | Evidence |
|---|---|---|
| STR-12.1 #1: whole-travel hand peak across two holders | Fixed in rework 1; still fixed. Engine `carriage_hand_force_hooks`: as-built 127.1 N, frozen 112.4 N, unchanged against STR-12.2. | `S\eng_branch.json` |
| STR-12.2 #1: status list and pin/slider conclusion drawn from concept rows only; `slider_beam` flank PASS → WARN at the rear stop | **Fixed.** Report item 5, baseline.md 10.4 and 10.9 now list `beam_flank_peak` PASS → WARN in six cases, including both presets at the nominal case. 12 of 18 cases WARN. "Within limits" and "do not need it" are withdrawn; no pin conclusion is drawn. Requests TRIG-1796142341, TRIG-1796143254 and SUP-1796142351 exist in main `ops/requests`. New test pins the frozen WARN 31.36. | below |
| STR-12.2 O1 (pin x-bending) | To SUP-1796142351; stated in 10.4, 10.7, report item 4 | request file |
| STR-12.2 O2 (CAD-11 spans) | baseline.md 10.6 note: 0.081 mm instead of 0.083 mm | diff |
| STR-12.2 O4 (plate +50 % / −0.1 mm) | In Alternatives: 386 / 287 MPa | report |
| STR-12.2 O5 (suite count) | Corrected: 502 items at 30a366d | my suite run below |

## Findings

None.

## Checked and fine

- **Slider_beam table, reproduced independently (C).** I wrote my own loop, `S\tools\sb.py`, which uses none of the builder's helpers. It covers 2 presets × E 30/35/40 × μ 0.1/0.2/0.3 and evaluates slider_beam on four inputs: on `points`, on `overtravel_points`, on `hook_points` + `overtravel_points`, and point by point. All 18 rows of baseline.md 10.9 match to the printed digit, including the point-by-point maxima and their rear-pin positions. Examples:
  - as-built E 35 μ 0.2: 28.91 P → 33.11 W, dowel 187.5 → 200.4 MPa; point by point 31.28 @ −173.05 on `points` and 34.94 @ −173.05 on the hooks;
  - frozen E 35 μ 0.2: 27.44 P → 31.36 W;
  - worst case, as-built E 40 μ 0.3: 40.59 / 254.1 MPa, and 44.32 point by point.

  The six PASS → WARN cases are exactly the six listed. The whole hook path equals the rear-stop value in all 18 cases. No case reaches the 60 MPa FAIL; the maximum dowel bending is 269.2 MPa against 500. The ratio to the concept row is 1.39 to 1.99, which matches "1.4 to 2.0 ×". Command: `cd S\branch && set PYTHONPATH=S\branch && PY S\tools\sb.py S\sb.json` (output `S\sb.json`).
- **Bit identity against current main (C), whole engine.** `S\tools\dump_engine.py` runs `TwinEngine` on all 7 presets in base 2247836 and in the branch. `S\tools\rekey.py` keys the checks by id, and `S\tools\cmp_engine.py` compares the two: 130 081 to 138 620 leaves per preset. The only differences are:
  - `lever_full_draw_angle` limit, margin and note. This is the requested display change; the status is unchanged on every preset;
  - the summary pass/warn/fail counts, which move because six rows were added;
  - timings.

  Everything else is added only: 25 carriage_statics fields, 3 draw_force fields and 6 rows. Every slider_beam, latch_contact, stow_kinematics and shot_energy output is identical. Log: `S\cmp_engine2.txt`.
- **Regenerated from the generator (C).** `PY -m px2_twin.sims.carriage_statics.rear_stop_study` in `S\branch`, exit 0. `carriage_rear_stop_metrics.json` (now with `slider_beam_presets` and the per-case `slider_beam` entries) and `carriage_rear_stop_hand_E35.csv` are byte-identical to the committed files (`cmp`). The run overlapped with the full suite on WINDER: one pytest process plus one study process, inside the load rule.
- **No test, threshold or check edited (F).** `git diff 2247836 HEAD --stat -- tests px2_twin/core px2_twin/api data px2_twin/sims/slider_beam px2_twin/sims/carriage_statics/test_sim.py px2_twin/sims/draw_force/test_sim.py px2_twin/sims/draw_force/test_sections_ripped.py` is empty. Rework 2 changes code only in `rear_stop_study.py`, which adds evaluation, and `test_rear_stop.py`, which adds one test. The merge ed1eebf brings in nothing outside the 15 STR-12 files (`git diff --stat 2247836 HEAD`).
- **Stale conclusions.** `grep -n -i "within limits\|do not need\|only status change"` over baseline.md and the report finds them only where the finding is quoted.
- **Other downstream consumers.** Only slider_beam `requires` carriage_statics. latch_contact, stow_kinematics and shot_energy read draw_force for the latched and shot state, whose outputs are bit-identical. So no other check can flip at the rear stop through the carriage path.
- **Commit identity**: all 16 commits are px2-winder noreply. There is no personal data in the rework diff.
- **Full suite**: run on the branch tree, `S\branch`, a `git archive` of 69fa532, with `PY -m pytest -q -p no:cacheprovider` (log `S\suite.log`). It exited 0: 501 passed and 1 skipped, with no F and no E.
  - The skip is `px2_twin/web/3d/test_viewer3d.py:170` ("not a git checkout"). It comes from my archive copy, not from the branch, and it accounts for the difference from the builder's 502.
  - The only warnings are a scipy IntegrationWarning in `draw_force/test_sections_ripped.py` and a starlette deprecation.

## Out-of-scope observations (do not change the verdict)

- **O1. The frozen rows of 10.9 are at a pose the frozen lever cannot reach** (148.07°, past the 140° cap). 10.7 and report item 4 say this; the 10.9 table does not. The as-built lever reaches the stop at 139.69° and WARNs there too, so nothing concluded depends on it. Add the caveat to 10.9 when the file is next touched.
- **O2. On the cocking path the slider flank WARNs before the rear stop.** As-built nominal, point by point on the hooks: 34.94 MPa at rear pin −173.05, higher than the 33.11 at the rear stop. The status list is framed against the scorecard's input (`points`), and it says so; the earlier and higher peak is disclosed in 10.9 and sent to TRIG (TRIG-1796143254). Whoever picks up TRIG-1796142341 should take the flank target as exceeded over the late draw on the as-built lever, not only at the stop.
- **O3. Still open, from earlier rounds, each with an owner:**
  - the pin x-bending (SUP-1796142351; the hand bound is over 500 MPa);
  - the 120 N row on `points` (CORE-1796132778);
  - the plate FE and 7075 (CAD-1796125316);
  - over-push at the stop (SUP-1796132908).

  The first is the one the build relies on most.

## Not checked, and why

- slider_beam's own convergence in `beam_dy_mm`: it is TRIG's model, and CORE-09 reports +0.3 % per halving. The smallest PASS → WARN margin here is 30.44 against 30 (as-built E 30 μ 0.3, 1.5 %). Several halvings in the reported (upward) direction would only push it further into WARN; I did not rerun it.
- Point-by-point peak positions at finer carriage spacing: the positions are sample points about 0.49 mm apart. I did not refine them. The WARN conclusions do not depend on the exact location.
- No SolidWorks read: not a CAD task, and I am not on the MSI.
- The pin x-bending (O3): no model exists. I did not build one.
- The slot friction solver, the hook-held draw model (STR-09) and CAD-11's kink y 10.0: taken as audited or as given, as in rounds 1 and 2. Rework 2 does not touch them.
- Mutation of the new test: not run. It pins 31.36 and PASS → WARN, so it fails if the over-travel list or slider_beam's input changes.
- Carriage tilt, play along y and friction at the kink: not modelled by the builder, and not assessed.
