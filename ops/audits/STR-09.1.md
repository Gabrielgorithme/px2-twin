# Audit STR-09 #1 — REWORK
Branch `task/STR-09`, commit `118fdbd` (base `3fa52f1`), 2026-12-01, auditor AUD-M on MSI.
Four commits and one merge, all by `px2-winder@users.noreply.github.com`. No personal address, path or credential in the diff. Files changed are inside the STR lane's paths plus its own report.

One finding. The code does what the report says and every reported number reproduces, but the numbers at the rear stop are not the loads on the carriage hook, and the number given to BAL is not the energy of the string on the nut. Both come from one assumption that the report states as fact and that the CAD contradicts.

All numbers below are `simulated` with E `assumed` unless marked. "indep" is my own script, which shares no code with the twin for the limb or the cam and string geometry. Scratch files are in `C:\PX2work\run\AUD-M.scratch\str09\`; `PY` is `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`.

## What it has to do (A.1, my words)

The carriage hooks drag the string from brace past the place where the nut will hold it, up to the rear stop. The nut closes behind the string, the carriage runs forward again, and the string settles on the nut. So three states matter and they are not held by the same part:

- **rear stop**: string on the two carriage hooks, carriage rear pin at −183.52. This is where the hook force, the limb strain and the hand force peak. The carriage, hooks, pins and sliders were sized at 517 N nominal and 600 N overload.
- **latched**: string on the nut, carriage gone. The shot starts here, so the limb energy above brace in this state is what BAL may spend.
- **full draw**: the CAD Load pose, string centre −183.643. In the CAD Load configuration the carriage is stowed (rear pin −19.18), so this is also a string-on-the-nut pose.

The task is to solve the limb–cam–string system at these three, at E 30/35/40, list everything over a limit at the rear stop, and give BAL its energy. Whatever holds the string decides where the string bends along y, and that decides how much string is left for the cams. So the holder is part of the boundary condition, not only the string x.

No part is designed or changed in this task; section E has no object.

## Assumptions: mine vs the builder's

Derived before reading the report, from HANDOFF §1, §2, §3.1, §3.4, the frozen snapshot, the CAD-00 export, `2026-11-30_latch_parts_side_faces_B.json`, and the as-built snapshot `2026-12-01_asbuilt.json` (on main, audited as CAD-02).

| Item | Mine (source) | Builder | Difference |
|---|---|---|---|
| Limb, cam, strings, frames | as STR-01 (handoff 3.1) | same | none |
| Rear stop | rear pin −183.52 (handoff 3.4, a document value) | same, and says it is a document value | none |
| String x at the rear stop | rear pin + seat; two seats exist, −2.800 (handoff C(−2.8, 19.5)) and −1.920 (latch_contact); open, TRIG-13 | both solved: −185.440 and −186.320 | none |
| Latched string x | nut geometry: −183.126 on the frozen preset; depends on the nut pivot height, which the handoff lists as open and the CAD puts at z 16.0 | −183.126 read live from latch_contact; pivot not mentioned | observation O1 |
| **Where the string bends, hooks** | the hooks are in the carriage plates `PlateSliderV3` / `_M`, \|y\| 8.1 to 10.0 (frozen snapshot `legacy_stations_Y.D1.plate`, preset `plate_y_band`, CAD-00 `PlateSliderV3-4` T y 10.0) | R1.5 arc centred y ±5.352, called "the two Ø3 hook pins" | **finding 1** |
| **Where the string bends, nut** | the CAD draws it: kink arc of `LoadPrimaryString` Sketch2, corner at NutV2 side face + 1.5. Today face 3.4, arc centre y 3.5236. On 2026-11-29 arc centre 5.352, i.e. face 5.25 (`2026-12-01_asbuilt.json`, `strings/anchors/primary/kink_arc` and `strings/Load/primary/vs_handoff_2026-11-29`; `ops/audits/CAD-02.3.md`). The frozen design narrows the nut to about ±3.25 (handoff 3.4) | same arc at y ±5.352 | **finding 1** |
| Strain | bending + membrane on the compression face | both reported | none |
| Limits | 517 / 600 N at the hook, 1.0 % strain, 120° cam (assumed) | same | none |
| Energy for the shot | U(latched, string on the nut) − U(brace) | U at x −183.126 on the y 5.352 geometry − U(brace) | finding 1 |

The handoff itself calls (x_pin, 5.352) "the hook pin", and STR-01 inherited that. The as-built snapshot is what shows that it is the string's kink at the nut face: the point is read from the CAD Load string, the carriage is not there in that configuration, and the sketch dimension ties the corner to the NutV2 face.

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **The three positions are solved with one string support, and it is neither the hooks nor today's nut.** draw_force bends the string on an R1.5 arc centred at y ±5.352 for every position. That arc is the CAD kink of the string on the 2026-11-29 nut (face 5.25). At the rear stop the string is on the hook plates at \|y\| 8.1–10.0. At the latched position it is on the nut, face 3.4 today (about 3.25 in the frozen design). With the same string (same half length, 186.496 in the twin's convention), a wider support leaves less string for the cams, so the cams are wound further at the same string x. `baseline.md` §8.1 says the three positions "are on one definition" because they share string centre x; the support along y is not the same, and §8.6 and the report mention it as "not modelled" with no size. The size is larger than everything this task resolves (0.517 mm latched against full draw, 1.8–2.7 mm of over-travel). Consequences: (a) acceptance line 3 asks for every value over a limit "at the carriage hook"; the listed forces are 37 to 65 N low at E 35. (b) §8.3 says the 600 N overload is passed "only at the top of the E range" (E 39.15 / 38.46); with the string on the hook plates it is passed at E 34.4 to 36.7, and at E 35 on the outer face. (c) the number handed to BAL, 19.497 J, belongs to no state of this build: the string on today's nut at −183.126 holds 18.766 J with that string length. (d) the same numbers went out in requests CORE-1796091155 and TRIG-1796091158. | E 35, kink arc centre y → hook N at −185.440 / −186.320, bending strain at −186.320: **5.352 (as committed)** 536.3 / 546.0, 1.0267 %. **8.1** (inner face) 572.9 / 583.4, 1.0464 %. **9.05** 586.6 / 597.0, 1.0532 %. **10.0** (outer face) 600.8 / 611.3, 1.0600 % (1.0706 % with membrane). E 40: 654.8 / 666.7 (y 8.1) to 686.6 / 698.6 (y 10.0) against 600. E 30 at −186.320: 500.0 to 523.9 against 517. 600 N crossed at E 36.65 / 36.00 (y 8.1) and 34.95 / 34.35 (y 10.0). Latched −183.126 on today's nut (y 3.5236): 490.5 N, ΔU **18.766 J** against 19.497 (−0.731 J, −3.7 %). Cam rotation at −186.320: 91.7° to 93.9° (88.8° committed), still under 120°. Brace is unchanged in every case (x −38.047, U 0.2854 J). The kink y for the hooks is `assumed` by me from the plate band; the exact bearing edge needs a CAD read. | `PY C:\PX2work\run\AUD-M.scratch\str09\apply_kink_patch.py` then `PY C:\PX2work\run\AUD-M.scratch\str09\kink.py` (output kept in `kink.out`). The patch is three lines in a scratch copy of `draw_force/sim.py`: after the string lengths are fixed at the CAD Load pose with y 5.352, `pin_y` is replaced by the value under test. CAD side: `PY -c "import json;d=json.load(open(r'C:\PX2work\main\data\cad_snapshots\2026-12-01_asbuilt.json'));print(d['strings']['anchors']['primary']['kink_arc'], d['strings']['Load']['primary']['vs_handoff_2026-11-29']['handoff_read']['kink_arc_centre_B'])"` |

What the rework has to deliver, as I read the task (the lane decides how):

1. §8.1 and the report say what the R1.5 arc at y 5.352 is (the CAD string kink at the 2026-11-29 nut face), not "hook pins".
2. The rear stop (both seats) and the over-travel list are solved with the string bent where the hooks are; the latched position with the string bent at the nut face of the build. Same string length in all of them, and the text says which length that is (handoff 166.50 + 20 per half; the CAD string today is 164.81, STR-11). `points` and every full-draw result stay bit-identical, as now.
3. Until the hook's bearing edge is read from the CAD (request to CAD: where the string leaves `PlateSliderV3` in y, and the edge break there), the hook case is given as a bracket, 8.1 to 10.0, and limits are judged on the worse end.
4. §8.3 (limit table, the E at which 600 N is crossed), §8.4 (BAL's energy; the hand work past the latched position is no longer a difference on one curve, because the string changes holder during pull-away) and the two requests are redone with these numbers.
5. Tests cover the new cases.

## Observations (do not change the verdict)

| # | Observation | Numbers | Reproduce |
|---|---|---|---|
| O1 | The latched x is insensitive to the open seat question but not to the nut pivot height. The handoff says not to trust latch results below 1 mm until the pivot is settled; CAD-00 and CAD-02 put the bore at z 16.0; TRIG-14 is the task. With preset `frozen_cad_nut_z16` latch_contact latches the string at −182.058, 1.068 mm forward. On the committed geometry that is 500.5 N and ΔU 18.956 J, 0.540 J (2.8 %) under 19.497. BAL should take the latched x as an input, with dU/dx = hook force (0.51 J/mm), not a fixed energy. With the handoff seat C(−2.8, 19.5) in a copy of the snapshot the latched x moves 0.007 mm (−183.133). | −183.126 → −182.058; 19.497 → 18.956 J | `PY C:\PX2work\run\AUD-M.scratch\str09\conv.py seat`; `PY C:\PX2work\run\AUD-M.scratch\str09\indep.py 35` (row `latched_z16`) |
| O2 | For TRIG-13: with the handoff seat in the snapshot, latch_contact does not put the string at rear pin − 2.800 at the rear stop. It reports −185.498 (rear pin − 1.978): the string is pushed 0.82 mm forward off its seat. So "−186.320 if the handoff seat is right" is the carriage_statics position, not what latch_contact would give with that seat. As a bound for the draw curve −186.320 still stands. | −185.498 against −186.320 | `PY C:\PX2work\run\AUD-M.scratch\str09\conv.py seat` |
| O3 | The primary string's tangent point is near the end of the cam's R6 corner over the over-travel: 177.19° at full draw, 178.56° at −185.440, 179.25° at −186.320, where the corner ends at 180° and the flat begins. About 1 mm past −186.320 the string lies on the flat and the slope of the curve changes. With the string on the hook plates (finding 1) the cams are 2.9° to 5.1° further round at −186.320, so by my estimate (not computed) this happens inside the swept range. The test asserts only that the force rises. | 0.75° left at −186.320 | `PY C:\PX2work\run\AUD-M.scratch\str09\indep.py 35` (lines `tracks:`) |
| O4 | The scorecard check `draw_strain` ("Peak limb surface strain") still reports the full-draw 1.000 % while the cycle now has 1.018–1.036 % at the rear stop on the committed geometry. The builder left the check alone as the task orders and says so. Someone has to decide whether the check moves to the rear stop (SUP, STR-03). | 1.0004 against 1.0181 / 1.0267 % | `docs/strings/positions_metrics.json`, `limit_table` |
| O5 | `draw_force` now reads `design.carriage` and `cad.latch`. Its cache slice was extended correctly, but `design_sections` still lists `limbs_strings, limits, solver`, and `/api/schema` publishes that list. A change of `carriage.hx` or `rear_stop_x_B` now reruns draw_force and every sim after it (2–4 s), although nothing downstream of full draw changes. `version` is still 1.0.0 with new outputs. | — | `px2_twin/sims/draw_force/sim.py:207`, `px2_twin/api/server.py:55` |
| O6 | If a preset puts rear stop + seat forward of full draw, the over-travel list is empty and `overtravel_note` still reads "solved to string x …". No shipped preset does this. | — | `px2_twin/sims/draw_force/sim.py:572-590` |

## Checked and fine

**B. Rule as written**, apart from finding 1. Line 1: `overtravel_points` reaches −186.320, past −185.440; a separate list is a fair reading of "point list", it is logged in `ops/decisions/STR.md` (03:12) and the reason stands (appending would silently move latch_contact's string force and carriage_statics' range). Line 2: the seven quantities are given at the three positions and at E 30/35/40; the reference point of string x is stated per sim; TRIG-13 is quoted as open. Line 3: 60-row limit table, both seats, 517 and 600 N, strain both ways, 120° labelled assumed. Line 4: latched energy and hand work given. Line 5 and 6: see D and the request below. No limit, check or test was touched.

**C. Reproduction.** `PY -m px2_twin.sims.string_opt.positions --out C:\PX2work\run\AUD-M.scratch\str09\rerun` (57 s): `positions_metrics.json` and `overtravel_curve_E35.csv` are byte-identical to the committed files (`cmp`). Clone clean afterwards.

**Bit-identical to STR-01.** Base tree extracted with `git archive 3fa52f1`, then draw_force, carriage_statics, stow_kinematics and latch_contact run at base and at head on `frozen_2026_11_29`, `cad_baseline`, `asbuilt_2026_11_30` and `frozen_cad_nut_z16`: with the five new keys stripped, zero differences in any output or check, all four sims, all four presets. `PY C:\PX2work\run\AUD-M.scratch\str09\cmp.py C:\PX2work\run\AUD-M.scratch\str09` (dumps made by `dump_engine.py`).

**Independent physics on the committed geometry** (`PY C:\PX2work\run\AUD-M.scratch\str09\indep.py 35`, and `40`). For each of the four positions I took the twin's state and checked it with a DOP853 elastica (rtol 1e-12) and closed-form tangents on the R6 corner and the R28 arc.
- Limb: axle position within 1.4 × 10⁻⁶ mm; bending strain and bending-plus-membrane strain equal to 6 decimals (1.018080 / 1.027555 % at −185.440, 1.026707 / 1.036329 % at −186.320); column force at the clamp 634.777 and 644.621 N both ways; U within 0.08 mJ.
- Strings: primary and cable lengths the same at all positions to 10⁻⁶ mm, so the string is inextensible in the solution. Ts, axle force and hook force from my lever arms: 536.3178 and 546.0001 N at E 35, 612.9346 and 624.0001 N at E 40, equal to the twin to the last digit shown.
- Membrane term: N = −F·t(s), sum taken on the compression face, A = 0.8 × 119.63 = 95.7 mm² per limb. Correct, and it matches audit STR-01.1 O1 at full draw (614.9 N, 1.0096 %).

**D. Convergence, all three steps together, both directions** (`PY C:\PX2work\run\AUD-M.scratch\str09\conv.py conv`).

| Steps (draw / RK4 / cam) | Latched hook N | Latched ΔU J | Rear stop hook N | Rear stop ΔU J | Strain % | −186.320 hook N | W − ΔU at rear stop mJ |
|---|---|---|---|---|---|---|---|
| ×4 coarse (2.0 / 20, the sim's floor / 0.1) | 511.5712 | 19.49653 | 536.3189 | 20.70812 | 1.018081 / 1.027556 | 546.0021 | +3.77 |
| ×2 coarse (1.0 / 30 / 0.05) | 511.5700 | 19.49653 | 536.3182 | 20.70846 | 1.018080 / 1.027555 | 546.0003 | +0.77 |
| nominal (0.5 / 60 / 0.025) | 511.5696 | 19.49653 | 536.3178 | 20.70867 | 1.018080 / 1.027555 | 546.0001 | −0.39 |
| /2 | 511.5696 | 19.49653 | 536.3177 | 20.70873 | 1.018080 / 1.027555 | 546.0000 | −0.78 |
| /4 | 511.5696 | 19.49653 | 536.3176 | 20.70874 | 1.018080 / 1.027555 | 545.9999 | −0.83 |

Values hold to 6 figures over a factor 16. W − ΔU changes sign with the step and settles at −0.83 mJ, which is the missing first 2 mm of the trapezoid (audit STR-01.1); the tolerance is 10 mJ. Pointwise |dU/dx − F| over the over-travel: 0.037 N at the nominal step, 0.002 N at a quarter.

**Arithmetic in the write-up.** 600 / 536.318 × 35 = 39.15 and 600 / 546.000 × 35 = 38.46; U above brace at E 30 and 40 are 30/35 and 40/35 of E 35; 20.709 − 19.497 = 1.212 J; forces scale with E to 2 × 10⁻¹⁵. All correct for the geometry they were computed on.

**F. Gaming.** `git diff 3fa52f1 HEAD --stat`: eight files, six new. No existing test, check, limit or tolerance changed (`px2_twin/sims/draw_force/test_sim.py`, `tests/`, `px2_twin/core/`, `data/` untouched). Nothing was tuned: the task reports overruns and the builder reported them.

**Tests fail when the feature is broken.** In a scratch copy (`mutate.py`, then `pytest px2_twin/sims/string_opt/test_positions.py px2_twin/sims/draw_force`): sweep ended at the latch seat only, 5 tests fail; membrane term removed, 1 fails; over-travel appended to `points`, 5 fail; over-travel force 2 % high, 2 fail; probe replaced by the nearest list point, 3 fail. Unmutated copy: 9 pass.

**H. Provenance.** `simulated`, E `assumed`, section `assumed`, 120° `assumed`, rear stop quoted as a document value. "Validated" is not used.

**Requests.** CORE-1796091155 names the file and keys (`overtravel_points`, `overtravel_end_string_x_B`, `strain_total_pct`, `axial_clamp_N`, change point `adapt_draw_force`), which is what line 6 asks. TRIG-1796091158 exists. Their numbers fall under finding 1.

**Full suite.** See the last line of this report.

## Not checked, and why

- **The exact edge the string bears on in the hooks.** I took the plate band 8.1–10.0 from the frozen snapshot and the CAD-00 plate position. I did not open SolidWorks: this is not a CAD task and the bracket is enough to show the size. Finding 1's hook numbers are therefore a bracket, with the kink y `assumed`.
- **The hook case with today's CAD string length** (164.81 per half against the handoff's 166.50). A shorter string raises the hook-carried forces further. Not run; STR-11 owns that string.
- **The transfer from hooks to nut during pull-away.** With two supports the string slides from one kink to the other while the carriage leaves. Neither the twin nor I modelled it.
- **Uniqueness of the equilibrium branch** past full draw. The sweep is a continuation from full draw and energy matches force pointwise, so no jump occurred, but I did not search for other roots.
- **Interference of limbs and cams at the rear-stop pose.** The CAD Load configuration holds the limbs at full draw; nobody has the over-travel pose (cams 2.2° to 3.3° further, more with finding 1) in the CAD.
- **Physics the model does not contain**: string and cable stretch, serving thickness on the R1.5 arc, friction at the kink, the −y side (audit STR-01.1 O2).
- **carriage_statics and the hand force at the rear stop**: unchanged by this task and outside it.
- **Section E**: no physical part.

Full suite at `118fdbd` on MSI: `PY -m pytest -q` exit code 0, no failure (log in `C:\PX2work\run\AUD-M.scratch\str09\full_suite.log`; this configuration prints no count line). Nothing was installed. Nothing in the clone was modified.
