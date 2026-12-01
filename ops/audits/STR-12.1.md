# Audit STR-12 #1 — REWORK

Branch `task/STR-12`, commit b18f5c7 (base 815393d), 2026-12-01, auditor AUD-W2 on WINDER.

`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. `S` = `C:\PX2work\run\AUD-W2.scratch`. `S\branch` and `S\base` are `git archive` copies of b18f5c7 and 815393d. My scripts are in `S\tools`. Every number below is `simulated` unless labelled otherwise.

## What it has to do (A.1, my words)

The crank (pivot B(−229.89, 6), crank R, midarm L) pulls the carriage rearward along the slot. Two pins ride in iglidur sliders: the rear pin at z 6 and the front pin at z 17, 20 mm forward. The string sits on the two hook plates, which are at |y| 8.1 to 10.0, and its seat is at C(hx −2.8, zs 25.5), 19.5 mm above the rear pin. Over the last 2.677 mm, from rear pin −180.843 at full draw to the −183.520 rear stop, the string force is highest. carriage_statics must carry the same rigid-carriage, Coulomb-slot and slider-crank statics over that range, using the force the string really puts on the hooks (bent at the plate face, not at the CAD nut kink y 5.352). It must give:
- the hand force at the grip (ArmSpacer centroid R 216.77, Gabriel), against 100 N, 120 N and 150 N, and where its peak is over the whole stroke;
- the midarm force, the slot normals, the flank pressure and the pin bending at the rear stop, at E 30/35/40 and μ 0.1/0.2/0.3, on both levers.

Over the old range, nothing may change. The side load each plate takes towards the centre plane, Tp(1−|u_y|), must be carried as a plate load against yield, using the backing that CAD-11 reads.

## Assumptions: mine vs the builder's

| Item | Primary source | Builder | Match |
|---|---|---|---|
| Rear stop, rear pin −183.520; seat hx −2.8 / zs 25.5 | presets `carriage` | same; CAD-11 notch-bottom seat run as an alternative | yes |
| As-built lever R 86.4 / L 125.4, grip 216.77; frozen lever 85 / 126.75, grip 228.96 | `asbuilt_2026_12_01`, `frozen_2026_11_29`, Gabriel's answers | same | yes |
| Hook kink y 10.0, R1.5; plates 1.9 mm, faces 8.1/10.0 | `origin/task/CAD-11` snapshot `hooks.kink_construction`, `hooks.plates` | same, labelled as unmerged | yes |
| Side-load backing: SliderSpacer strut gap 0, 4.84 fwd / 2.89 up; MidPlate 0.6 inside; body top 1.669 below the channel bottom | CAD-11 `side_load_backing_at_seat_height` | same | yes |
| Crank cap 140°, HandleSwivel bolt about 141.5° | core/schema.py, CAD_CHANGES sec. 1 | as-built 139.69° at the rear stop; frozen 148.07° flagged as unreachable | yes |
| Over-travel 1.8 mm (Gabriel) | answers 2026-12-01 | −183.643 → −185.440 latch seat = 1.797 mm; rear stop −186.320 a further 0.88 | consistent |
| String force on the carriage along +x at the seat, friction opposing rearward motion | sim | unchanged solver | yes (hand rises with μ) |
| Hand force = crank torque / grip radius, perpendicular push | sim (merged) | unchanged, grip `assumed` | yes |

No unexplained difference.

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **The new engine field `hand_peak_whole_travel_N` (with `hand_peak_xR_B` / `hand_peak_list`) gives a whole-stroke hand-force peak taken from the y 5.352 `points` curve. The task shows that curve is 11.5 % low, and the SUP lines of 03:50 and 05:50 say the hand force against the targets must be given on the hook-held curve.** The field is new, so the bit-identity requirement does not cover it. It takes the max over two lists on different holders (`points` at kink 5.352, `overtravel_points` at 10.0), which meet at the same rear pin −180.843 with a step of 86.28 → 96.60 N (F 517.0 → 578.8 N). On the as-built preset it reads 114.0 N, which is *under* Gabriel's 120 N cap. The task's own hook-held result is 127.1 N, which is *over* it. This is the field CORE is told to carry towards the viewer, so the twin would show the cap as met. `test_hand_peak_is_mid_draw_not_rear_stop` pins `hand_peak_list == "points"`, so the low value is locked in by a test. | as-built, E 35, μ 0.2: engine 114.04 N on `points`; hook-held (outer) 127.07 N; inner 121.45 N. Gabriel cap 120 N. | `cd S\branch && set PYTHONPATH=S\branch && PY S\tools\f1.py`, or in the clone `PY -c "from px2_twin.core.cad_import import load_snapshot as L;from px2_twin.core.engine import load_preset as P;from px2_twin.sims.draw_force.sim import SIM as D;from px2_twin.sims.carriage_statics.sim import SIM as C;c=L();d=P('asbuilt_2026_12_01');o,_=D.run(d,c,{});r,_=C.run(d,c,{'draw_force':o});print(r.hand_peak_whole_travel_N,r.hand_peak_list)"` → 114.04 points. Compare JSON `carriage."35.0"."asbuilt\|handoff\|mu0.2".hook_outer.hand_peak.hand_N` = 127.07 |

Fix options, for the lane to choose:
- Remove the three fields.
- Or rename them for what they are (for example `hand_peak_engine_mixed_holders_N`), with a note that the hook-held peak is in the study.
- Or compute the peak on the hook-held curve: draw_force exposes `solve_at_string_x(..., kink_y=)`, but carriage_statics only receives draw_force output, so this may need a request to draw_force/CORE.

Whichever is chosen, the test must not pin the low value as the whole-travel answer.

## Checked and fine

- **Bit identity (C), with my own dump and compare rather than the builder's tool**: 6 presets, 32 614 to 33 064 leaves each, including all of draw_force's output and checks. Only 3 leaves per preset differ, all in `lever_full_draw_angle` (limit 135 → 112, margin, note), which is the display change STR-1796117553 asked for. Status and value are unchanged. Everything else new is added only: 19 fields and 5 rows. `PY S\tools\dump.py` in base and branch, then `PY S\tools\cmp.py S\base.json S\branch.json`.
- **No test, threshold or check edited (F)**: `git diff 815393d HEAD --stat -- tests px2_twin/core px2_twin/sims/draw_force px2_twin/api data` is empty. The new rows use the existing limits and rules (`test_rear_stop_rows_same_limits_as_existing`).
- **Placement of `draw_strain_rear_stop`**: it is in carriage_statics rather than draw_force, to keep `test_draw_force_cad_baseline` unedited. I checked that this does not hide anything: the WARN (cad_baseline 1.258 %) appears on the scorecard, and the reason is disclosed in baseline.md 10.1 and the report. Not gaming.
- **Reproduce (C)**: `rear_stop_study` rerun in `S\branch` (about 6 min) regenerated `carriage_rear_stop_metrics.json` and `carriage_rear_stop_hand_E35.csv` byte-identical. The headline figures match the JSON: 127.07 / 121.45 N; E 40 μ 0.3 162.77 N, flank 24.34, pin 135.2 MPa; hook 611.27 N (E 35 handoff seat) and 572.91 N (inner face, latch seat), the same as the SUP's figures.
- **Limiting case (simulation)**: frictionless hand force against virtual work, hand·R_grip·dθ = F·dx_R, using my own closed-form linkage. The two agree to 4 decimals at rear pin −160 / −180.843 / −183.52 on both levers (for example as-built at the rear stop: 63.9100 against 63.9100 N, and 139.689° against the sim's 139.689°). `PY S\tools\vw.py`. Friction raises the hand force (μ 0.2: +25 to 30 %), which is the correct direction for cocking.
- **Convergence (D)**: rear-stop F, hand, N1, N2 and C are identical to 9 digits at draw step 0.5/0.25/0.125 with 300/600/1200 samples. These are solved end points, not interpolations. The hook-held peak goes 112.4193 → 112.4213 → 112.4211 N, with its position within one sample, so it moves in both directions and only by noise.
- **Package tests**: `PY -m pytest -q px2_twin/sims/carriage_statics`: 11 passed. The tests would catch the force being taken from the wrong curve (`ov[0].F_N > points[-1].F_N + 40`) and the end point not being exactly at the rear stop.
- **0.65 N at the catch**: the explanation is correct. `np.interp` clamps to the first draw_force point (−40.143, 0.648 N), which lies forward of the brace (−38.047), so samples forward of it carry 0.648 N.
- **Side load (G)**: Tp(1−|u_y|) per plate, giving 271.0 N (E 35) and 309.7 N (E 40) at −186.320, reproduces the SUP's figures. The plate-bending bracket σ = 6P/(k t²) recomputes to 225/450 and 257/515 MPa. The deflection of 0.083 mm (L 5.64, 6061) recomputes. Even with the free length taken down to the front pin (about 7.7 mm, my estimate), it would be about 0.16 mm, still under the 0.6 mm MidPlate gap, so the conclusion that the string cannot ride off the seat holds. "May yield on 6061" is reported plainly, alternatives are given with numbers, and FE and material are requested from CAD (CAD-1796125316 exists in main `ops/requests`). No check row is added for the hand formula; that is right under F.
- **Provenance (H)**: E, μ, grip point, yields and the plate formula are labelled `assumed`, and the solves `simulated`. "Validated" is not used.
- **Lever row display**: frozen 140.5 / 112 / −28.5 / WARN, with the note giving 135 and −5.5. The status rule is unchanged.
- **Requests**: CORE-1796125312 is present in main `ops/requests`.

## Out-of-scope observations (do not change the verdict)

- **O1. Over-pushing into the rear stop is not solved.** The carriage is solved in equilibrium with the string alone at the stop. If the user keeps pushing at the stop, the crank at 139.7° multiplies the push about 10.5 times into the midarm. Scaling the rear-stop point linearly (`assumed`, which ignores where the stop reaction really acts), a 120 N push gives C about 1260 N, flank 28.6 MPa and pin 158.6 MPa; a 150 N push gives C about 1570 N, flank 35.7 MPa (over the 30 target) and pin 198 MPa. The midarm, crank pin and stop itself take this. Worth a load case in STR or CAD (`PY S\tools\f1.py`, last two lines).
- **O2. Strain over the target at the rear stop.** Frozen strain at the rear stop is 1.060 %, over the core 1.0 % `limb_strain_target` that passes at full draw (1.000 %), and over Gabriel's 0.77 %. baseline.md mentions the 0.77 %; the report's item 5 lists only the LimitsSpec status. Those targets are defined at full draw, so this is information for STR-05/STR-03 and not a missed row.
- **O3. Rows that still read `points` (y 5.352).** The engine's `carriage_hand_force` (114.0 as-built) and the core `hand_force_target` still read `points`, as the bit-identity rule requires. The builder flagged this for the next lane; I agree it needs a draw_force task.
- **O4. Frozen-lever rear-stop values come from a pose the CAD cannot reach.** The frozen-lever rear-stop figures in the report table (53.6 / 62.6 / 71.5 N) are at 148°, a pose the CAD cannot reach (the core row FAILs it). They are labelled in baseline 10.7, but the report's results table does not say so.

## Not checked, and why

- No SolidWorks read: I am not on the MSI and this is not a CAD task. The CAD-11 keys come from its unmerged branch, as the builder used them.
- No plate FE. The factor 2 in the hand bracket stays open; it is requested from CAD.
- I did not re-derive the slot friction solver (`_solve_point`) beyond the frictionless virtual-work check and the direction in which μ acts. It is merged code, unchanged here.
- Carriage tilt, play between the plates along y, and friction at the kink are not modelled (the builder states this). I did not assess them.
- The hook-held draw curve itself (`DRAW_SIM.solve_at_string_x`) is STR-09's, under its own audit. I used it as given.
- Today's CAD string (164.81 per half, about +3 % force, STR-11) is not used, as the builder states.
- I did no mutation testing of the new tests beyond reading them.
- Full suite: see the last line.
- Full suite, run on the branch tree in `S\branch` (`PY -m pytest -q -p no:cacheprovider`): exit 0, no FAILED or ERROR line. The only warnings are scipy IntegrationWarnings in `draw_force/test_sections_ripped.py`.
