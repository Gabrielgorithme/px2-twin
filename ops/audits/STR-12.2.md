# Audit STR-12 #2 — REWORK

Branch `task/STR-12`, commit d9bf7d5 (base 829606e), 2026-12-01, auditor AUD-M on MSI. Re-audit after STR-12.1 (AUD-W2, rework, one finding).

`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. `S` = `C:\PX2work\run\AUD-M.scratch`. `S\base` and `S\branch` are `git archive` copies of 829606e and d9bf7d5; my scripts are in `S\tools`. Every number below is `simulated` unless it is labelled otherwise.

One finding. The earlier finding is fixed, and everything the builder computed reproduces and converges. The new finding is about what the rear-stop result is said to mean. The report says that nothing changes status at the rear stop except one strain row, and that the pins and sliders need no resizing at 611–699 N. Both claims rest on carriage_statics' concept rows. The twin's own pin and flank model, `slider_beam`, is merged and unedited. Fed the rear-stop loads, it turns its flank row from PASS to WARN on both shipped presets at the nominal case. Separately, nothing in the twin carries the rear pin's bending from the midarm pull (observation O1, pre-existing). My hand estimate (`assumed`) puts it over the 500 MPa limit at the rear stop even at its lower bound (575–1169 MPa as-built, nominal case), and at full draw at its upper bound.

## What it has to do (A.1, my words; written before reading the report, `S\A_notes.md`)

The crank pulls the carriage rearward along the slots: pivot B(−229.89, 6); as-built R 86.4 / L 125.4 with the grip at the ArmSpacer centroid, R 216.77; frozen R 85 / L 126.75 with the grip at 228.96. The carriage has a rear pin at z 6 and a front pin at z 17, 20 mm forward, both in 4.1-wide stadium sliders in 4.2 slots. It carries the string on two 1.9 mm hook plates (|y| 8.1–10.0) at the handoff seat C(−2.8, 19.5), with the low-friction seat C(−2.656, 18.669) as the alternative.

The string pulls +x at the seat. The moment about the pins loads the slot flanks (N1 front, N2 rear) with Coulomb friction μ, the midarm carries C along u, and the hand force is the crank torque divided by the grip radius.

carriage_statics has to carry this from the brace through full draw (rear pin −180.843) to the rear stop (rear pin −183.520, string x −186.320). The force must be the hook-held one: the string bent at the plate face, with the outer face y 10.0 the worse case. The CAD Load kink at y 5.352 is not used for this.

It has to give:
- the hand force against 100, 120 and 150 N, and where its peak is over the whole travel;
- C, N1, N2, flank pressure and pin loads at the rear stop, at E 30/35/40, μ 0.1/0.2/0.3, on both levers;
- every check that passes at full draw and fails at the rear stop, listed;
- the side load per plate, Tp(1−|u_y|), with its plate bending against yield;
- a strain row beside `draw_strain`, and the lever row showing 112;
- the old range bit-identical, convergence, the CORE request, and a green suite.

## Assumptions: mine vs the builder's

| Item | Primary source | Builder | Match |
|---|---|---|---|
| Rear stop: rear pin −183.5197 | CAD-02 `pin_paths.rear.x_from` (slot end cap −184.9697 + 1.45); front pin reaches its OutPlate end cap (−164.9697 + 1.45 = −163.52) at the same pose | preset −183.52 | yes |
| Seat C(−2.8, 19.5) handoff (no-slide seat to 0.11 mm); C(−2.656, 18.669) low-friction seat | `2026-12-01_asbuilt_2.json` `string_seat.seats` | both run | yes |
| Hook plates y 8.1–10.0, t 1.9; kink at the sharp edge y 10.0 | `asbuilt_2.carriage_plate`; my audit CAD-11.1 (STEP read) | 10.0 outer, 8.1 inner bound | yes |
| Lever R 86.4 / L 125.4, grip R 216.7747 | `2026-12-01_asbuilt.json` `linkage`, `lever_grip` | same | yes |
| SliderSpacer above the notch bottom | my audit CAD-11.1 F2: 2.728 (CAD-11 states 2.89) | 2.89 (from CAD-11, as the acceptance line names it) | no: CAD-11's error, effect nil (O2) |
| **Rear-pin y stack** | CAD-02 `y_extents`: midarm pair −2.0…0.5 / 0.5…3.0 (rear end 2.5 thick); 4.3x0 slider 3.2…7.5 in the MidPlate slot; PlateSliderV3 8.1…10.0; 2x2 slider 10.5…14.5 in the OutPlate slot | only the slot normals N1/N2 are used for pin bending (concept a = 1.8) | **no: the midarm's pull along x crosses the pin from \|y\| ≤ 3 to the plates at \|y\| 8.1–10, with only sliding sliders between. Not in any sim (O1)** |
| Downstream pin/flank model | `slider_beam` (TRIG lane), Winkler dowel, reads `carriage_statics.points` worst point | not consulted | **no → finding 1** |

## Earlier findings (STR-12.1)

| # | Status | Evidence |
|---|---|---|
| 1 Whole-travel hand peak across two holders, 114.0 N where cocking is 127.1 N | **Fixed.** draw_force 1.3.0 `hook_points`, carriage_statics 1.2.0 `hook_points`; the peak is over `hook_points` + `overtravel_points` only; new row `carriage_hand_force_hooks`. Engine as-built 127.0745 N at rear pin −161.852, frozen 112.4193 N at −160.391, both `hook_points`, kink 10.0. The test pins 127.07 / 112.42. The full-draw hook F, 578.807 N, equals `overtravel_points[0]` on all 7 presets. | my dump (below); mutation M1 |
| O1 over-push | Request SUP-1796132908 exists (done) | `ops/requests/done/SUP-1796132908.md` |
| O2 strain over 1.0 / 0.77 % | Stated in item 5 | report |
| O3 rows on `points` | Request CORE-1796132778 exists (done) | `ops/requests/done/CORE-1796132778.md` |
| O4 frozen lever at 148° | Labelled in the result table and in item 4 | report |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **The rear-stop status list and the pins/sliders conclusion are drawn from carriage_statics' concept rows only. The twin's own pin and flank model contradicts them** (acceptance line 4: "every check that passes at full draw and fails at the rear stop is listed"; the Gabriel line: "above 600 N … pins and sliders are resized if needed"). The deliverables say:<br>• report item 5: "No check passes at full draw and fails at the rear stop … The only status change is `cad_baseline`'s strain";<br>• baseline.md 10.4: "the only status change at the rear stop is cad_baseline", and "the pin bending (112–135 MPa) and flank (20–24 MPa) above say the pins and sliders do not need it";<br>• the acceptance table, Gabriel row: "Pins and sliders at 611–699 N are within limits".<br>`slider_beam` (merged, unedited, TRIG's) solves the dowels as beams on Winkler sliders with the midarm load on D2. It is the twin's version of the handoff's beam-on-Winkler model (`code/slider_detailed/slider_check.py`), on which the concept constant a = 1.8 was calibrated (HANDOFF 3.2). It reads only the worst point of `carriage_statics.points`, so it never sees the rear stop. Given `overtravel_points` instead, with no edit, its existing row `beam_flank_peak` goes **PASS → WARN on both shipped presets at the nominal E 35, μ 0.2**. Its pin bending is 1.4 to 1.9 × the concept value the report quotes (frozen 156.3 against 112.4 MPa, as-built 200.4 against 112.1). That is a status change the list omits, and a conclusion about the sliders that the twin's better model does not support. The pins cannot be called "within limits" at all while the bending from the midarm pull along x is unmodelled (O1). | `beam_flank_peak` (target 30, limit 60), E 35 μ 0.2, full draw on `points` → rear stop on the hooks: **as-built 28.91 PASS → 33.11 WARN; frozen 27.44 PASS → 31.36 WARN.** `beam_dowel_bending`: as-built 187.5 → 200.4 MPa, frozen 152.9 → 156.3 MPa (limit 500).<br>Worst study case (as-built, E 40, μ 0.3): flank 40.59 MPa and dowel 254.1 MPa, against the 24.34 / 135.2 MPa the report quotes for the same case.<br>WARN at the rear stop in 12 of 18 lever × E × μ cases (every as-built case except E 30 μ 0.1/0.2; frozen at E 35 μ ≥ 0.2 and every E 40). Six of these 12 are PASS at full draw on `points` and WARN at the rear stop: as-built E 30 μ 0.3, E 35 μ 0.1, E 35 μ 0.2; frozen E 35 μ 0.2, E 35 μ 0.3, E 40 μ 0.1. The maximum over `hook_points` + `overtravel_points` is always at the rear stop. All `simulated` with the twin's merged models; μ and E `assumed`. | In the clone: `PY -c "from px2_twin.core.cad_import import load_snapshot as L;from px2_twin.core.engine import load_preset as P;from px2_twin.sims.draw_force.sim import SIM as D;from px2_twin.sims.carriage_statics.sim import SIM as C;from px2_twin.sims.slider_beam.sim import SIM as B;c=L();d=P('asbuilt_2026_12_01');o,_=D.run(d,c,{});s,_=C.run(d,c,{'draw_force':o});[print(k,[(x.id,x.value,x.status) for x in B.run(d,c,{'carriage_statics':s.model_copy(update={'points':v})})[1]][:2]) for k,v in (('points',s.points),('rear stop',s.overtravel_points))]"` → `points [('beam_flank_peak', 28.91, 'PASS'), ('beam_dowel_bending', 187.5, 'PASS')]` / `rear stop [('beam_flank_peak', 33.11, 'WARN'), ('beam_dowel_bending', 200.4, 'PASS')]`. Every case: `cd S\branch`, `set PYTHONPATH=S\branch`, `PY S\tools\sb_rearstop.py` (output `S\sb_rearstop.txt`) |

What would close it, within STR's lane (slider_beam is TRIG's and needs no edit):
- In `rear_stop_study`, evaluate the unedited `slider_beam` on `overtravel_points` and on `hook_points` + `overtravel_points`, for every lever × E × μ case. Put the results in the JSON and in baseline.md 10.4.
- List `beam_flank_peak` PASS → WARN at the rear stop in report item 5 and in baseline.md 10.4, and correct "the only status change".
- Replace "the pins and sliders do not need [resizing]" and "within limits" with the slider_beam numbers. State that the rear pin's bending from the midarm pull along x is not modelled (O1), so no pin conclusion is drawn.
- File a request to TRIG (slider_beam owner) to evaluate slider_beam over the cocking path on the hooks, or to add a rear-stop row beside its existing ones. File a request to SUP for O1.

## Checked and fine

- **Bit identity (C), my own tool, whole engine.** `S\tools\dump_engine.py` runs `TwinEngine` on all 7 presets in `data/presets`, in base and branch. It dumps every sim (draw_force, carriage_statics, slider_beam, stow_kinematics, latch_contact, shot_energy, string_opt), every check including the core rows, and the summary. `S\tools\cmp_engine.py` compares them: 129 936 to 130 785 leaves per preset. The only differences are:
  - the three display fields of `lever_full_draw_angle` (limit 135/140 → 112, margin, note). Its status is unchanged on every preset;
  - the summary pass/warn/fail counts, which move because six rows were added.

  Everything else is added only: 25 carriage_statics fields, 3 draw_force fields, 6 rows. `git diff 829606e HEAD --stat -- data tests px2_twin/core px2_twin/api` and the existing `test_sim.py` / `test_sections_ripped.py` are empty. Log: `S\cmp_engine.txt`.
- **Statuses, every preset (engine).** Old row → rear-stop row, carriage_statics: flank, pin, jam and hand all PASS → PASS on the six 517 N presets. `draw_strain` PASS 1.0 → `draw_strain_rear_stop` PASS 1.06; on `cad_baseline` PASS 1.19 → WARN 1.258, as reported. `carriage_hand_force_hooks`: 112.4 (frozen), 121.1 / 127.1 (as-built 11-30 / 12-01), 737.3 FAIL (cad_baseline).
- **Reproduce (C).** I reran `rear_stop_study` in `S\branch` on MSI. The CSV is byte-identical. The JSON differs in one line only: the indentation of the plate-model docstring (Python 3.12 here, 3.13 on WINDER). Every number is identical. The report's table matches the JSON (as-built 99.2 / 108.9 / 122.1 … 162.8 N; inner face in brackets). In every case the engine peak equals `hook_outer.hand_peak` to the printed digit.
- **Convergence (D), every solver step halved twice.** Frozen, E 35, μ 0.2; `S\tools\conv.py`, log `S\conv_frozen.log`:
  - draw step / samples 0.5/300 → 0.25/600 → 0.125/1200: rear-stop F 611.267857 → identical → 611.267857, hand 62.562503. Peak 112.4193 → 112.4213 → 112.4211 N (−160.39 / −160.18 / −160.20). This reproduces the builder's 10.5.
  - RK4 steps 60 → 120 → 240: rear-stop F moves by 2.5e-6 N, peak by 1.6e-7 N.
  - Cam polyline 0.025 → 0.0125 → 0.00625: rear-stop F +1.4e-5 then +8.4e-6 N; full-draw hook F −1.1e-4 then −2.8e-5 N; peak −1e-5 N.
  - All four quartered together: peak 112.4210 N.

  The values move both ways, and only at the noise level.
- **Limiting case: virtual work, μ 0, on the hook-held curve, with my own linkage closure** (`S\tools\vw.py`). Hand·R·|dθ/dx| = F at 5 points per lever, including the peak, full draw and the rear stop. |Difference| < 1e-8 N, and the lever angles are equal. For example, as-built at the rear stop: 65.1103 against 65.1103 N at 139.689°.
- **Conservation on `hook_points`.** The work from the brace equals ΔU to 0.26 mJ of 21.895 J (frozen) and 0.76 mJ of 49.56 J (cad_baseline). `points` close to 0.45 mJ.
- **Mutation testing of the new tests** (`S\tools\mutate.py`, one tree copy per mutation). All four are caught:
  - M1, peak taken over `points` + over-travel (the old bug): fails `test_hand_peak_is_mid_draw_on_the_hooks`;
  - M2, hook sweep bent at y 5.352: fails;
  - M3, coverage guard removed: fails `test_partial_hook_draw_is_not_used`;
  - M4, wrong limit on the hooks row: fails `test_hook_points_are_the_cocking_curve`.
- **No test, threshold or check edited (F).** The test that was replaced is in `test_rear_stop.py`, which this task created. The audit asked for that replacement. The new rows reuse existing limits and rules. The lever-row display change is in the acceptance (STR-1796117553).
- **Side load (G).** 271.0 N per plate (E 35) and 309.7 N (E 40) at −186.320 reproduce. In the leg direction, about 7° outboard of x, Tp ≈ 308 N gives 271 N side and 306 N along x. σ = 6P/(k t²): 225/450 and 257/515 MPa. Deflection at L 5.64: 0.083 mm. The 7075 + FE pick and the alternatives table stand.
- **Gabriel's lines.** 216.77 grip and the 120 N target are reported: as-built 127.1 N over at the nominal case, and the report says so. The as-built rear stop is at 139.69°, under the 140° cap. Nothing is proposed between the plates. Raised hooks are not proposed.
- **0.65 N at the catch.** The explanation is correct (`np.interp` edge, first draw_force point −40.143, 0.648 N). `hook_points` has 0.674 N at the same place.
- **Provenance (H)**: E, μ, the grip point, yields and the plate formula are `assumed`, and the solves `simulated`. "Validated" does not appear.
- **Commit identity**: all 13 commits are px2-winder noreply. There is no personal data in the diff. The largest new file is 241 kB.
- **Requests** CORE-1796125312, CORE-1796132778, SUP-1796132908 and CAD-1796125316 are in main `ops/requests/done`.
- **Full suite**: see the last line.

## Out-of-scope observations (do not change the verdict)

- **O1. The rear pin's bending from the midarm pull along x is not modelled anywhere. A hand estimate puts it over the 500 MPa limit at the rear stop even at its lower bound, and at full draw at its upper bound, on both shipped levers.** For the supervisor; this predates STR-12. Nothing in the twin models it: the handoff's `slider_check.py`, `slider_beam` and the concept formula all apply only the z component of the midarm force (−C·u_z) and the slot normals.

  The CAD rear-pin stack (CAD-02 `y_extents`):
  - the midarm pair sits at −2.0…3.0;
  - the 4.3x0 sliders at |y| 3.2–7.5 ride in straight slots, so they take no x;
  - the carriage plates at |y| 8.1–10.0 react the string force.

  So C·|u_x| (≈ F plus friction) crosses an 18 mm span of a Ø3 pin. **Hand estimate, `assumed`** (Euler beam, uniform load over the midarm bands; upper bound pinned at the plate centres ±9.05, lower bound clamped at the plate inner faces ±8.1):
  - as-built, E 35, μ 0.2, full draw on `points`: P 663.7 N, 479–915 MPa (twin bands), 517–975 MPa (CAD bands);
  - the same at the rear stop on the hooks: P 796.1 N, 575–1098 / 620–1169 MPa;
  - as-built, E 40, μ 0.3, rear stop: 739–1412 / 797–1503 MPa.

  Against `pin_bending_limit_MPa` 500: at the rear stop even the clamped lower bound is over in every case I ran (as-built and frozen, E 35/40, μ 0.2/0.3: 575 to 825 MPa). At full draw the lower bound is 479 to 679 MPa. The concept rows give 94.6–135.2 MPa and slider_beam 187–254 MPa. A real model must say what the dowel is (hardened or not), what fixity the 1.9 mm plates give, and whether the sliders' end caps share the load at the stop. That is a new load case: STR (carriage_statics) or TRIG (slider_beam), with a CAD read of the dowel spec. `cd S\branch && set PYTHONPATH=S\branch && PY S\tools\pin_x.py` (output `S\pin_x.txt`).
- **O2. CAD-11 audit F2 reaches baseline.md 10.6.** The SliderSpacer lower edge is 2.728 above the notch bottom, not 2.89, and its corner is 5.56, not 5.64. In the builder's model σ does not depend on L. The deflection becomes 0.081 mm, not 0.083. Nothing concluded changes. Update the spans when CAD-11's rework lands.
- **O3. The scorecard on `asbuilt_2026_12_01_gabriel_limits` still shows no row that fails Gabriel's 120 N.** The core row `hand_force_target` reads 114.04 PASS on `points`. The new `carriage_hand_force_hooks` reads 127.1 PASS against the 150 N fail limit. That is correct by its rule, and the 120 N fix is CORE's (CORE-1796132778, done). The supervisor should check that CORE's change landed before anyone quotes the scorecard on hand force.
- **O4. Hook plate, part sanity (E).** The plate is 1.9 mm, under the 2.0 mm look-closely line. Not stated: at +50 % load or 0.1 mm under, the E 40 lower bound goes from 257 MPa to 386 or 287 MPa. Both are past the 6061-T6 minimum yield of 240 MPa. This supports the 7075 + FE pick; the FE request should carry it.

- **O5. The report's suite count is wrong.** It says the full suite "reached [100%] with 535 tests" on 95c4f52. At d9bf7d5, which changes only the report, baseline.md and the archived wip note relative to 95c4f52 (`git diff --stat 95c4f52 d9bf7d5`), 440 items are collected, both in the clone and in a `git archive` (`PY -m pytest --collect-only -p no:cacheprovider | grep -c "::"`). Correct it in the same rework.

## Not checked, and why

- No SolidWorks read: this is not a CAD task. The rear-pin y stack comes from the CAD-02 snapshot (`2026-12-01_asbuilt.json`), not from a fresh read. The dowel material and hardness are not in any snapshot I read.
- O1 is a hand formula only. I did not build a 3D or two-plane pin model, and I did not combine the x and z bending.
- slider_beam's own convergence in `beam_dy_mm`: CORE-09 reports +0.3 % per halving in the same direction. I did not rerun it; a 10 % WARN margin (33.1 against 30) is not at risk from that.
- The slot friction solver `_solve_point` beyond the frictionless virtual-work check. It is merged and unchanged.
- The hook-held draw model itself (STR-09: string length set at the 5.352 kink, bend at the plate face) is taken as given. So is CAD-11's kink y 10.0, which my CAD-11.1 audit reproduced from the STEP.
- Carriage tilt, play along y, and friction at the kink: not modelled by the builder, and not assessed by me.
- `hook_points` on the inner face (8.1) in the engine: not in the engine, only in the study.
- How the viewer or API displays the new fields: CORE's.
- Full suite, run on the branch tree (`S\branch`, a `git archive` of d9bf7d5; `PY -m pytest -q -p no:cacheprovider`, log `S\pytest_full.log`): exit 0, 439 passed, 1 skipped, no F or E. The only warnings are scipy IntegrationWarnings in `draw_force/test_sections_ripped.py` and a starlette deprecation. 440 items are collected, the same in the clean clone. The 14 + 4 new tests are among them.
