# STR-09 Draw curve to the rear stop and at the latched position
Branch `task/STR-09`, second submission (rework after audit STR-09.1), 2026-12-01, WINDER. First submission: 4 commits and a merge; rework: 3 commits and a merge of `origin/main`.

All values are `simulated`. E is `assumed` (30–40 GPa). Where the string bears on the hook plates is `assumed` (band 8.1–10.0, CAD-11 reads it).

## Result

The audit's finding holds and is fixed. The first issue solved every position with the string bent at y ±5.352 and called that "hook pins". It is the kink of the CAD Load string of 2026-11-29; no part of the frozen build bends the string there. `draw_force` now takes the bend point (kink y) as an input of the solve, with the string lengths unchanged, and each position is solved on the part that holds the string: **the hooks** (plates at |y| 8.1–10.0) at the rear stop, **the nut** (kink y 3.5236, as-built CAD) when latched.

| E 35 (E 30 / E 40) | Full draw −183.643, CAD Load kink (`points`, STR-01) | Latched −183.126, on the nut | Rear stop −185.440, hooks inner — outer face | Rear stop, hx seat −186.320, hooks inner — outer |
|---|---|---|---|---|
| Holder force N | 517.0 (443.2 / 590.9) | **490.5** (420.5 / 560.6) | **572.9 — 600.8** (491.1 — 515.0 / 654.8 — 686.6) | 583.4 — 611.3 (500.0 — 523.9 / 666.7 — 698.6) |
| U above brace J | 19.762 | **18.766** (16.085 / 21.446) | 21.987 — 22.955 | 22.496 — 23.488 |
| Strain bending / + membrane % (E-free) | 1.0004 / 1.0096 | 0.9823 / 0.9911 | 1.0378 — 1.0515 / 1.0478 — 1.0619 | 1.0464 — 1.0600 / 1.0566 — 1.0706 |
| Tp / Ts N | 264.2 / 360.1 | 252.2 / 344.9 | 289.9 — 302.9 / 391.8 — 408.1 | 294.9 — 307.8 / 397.2 — 414.2 |
| Axle load N, column angle | 618.4, 23.1° | 592.1, 23.7° | 674.0 — 702.0, 21.9° — 21.3° | 684.3 — 712.9, 21.8° — 21.2° |
| Cam rotation from brace | 85.52° | 83.14° | 90.61° — 92.73° | 91.73° — 93.88° |

Against the first issue (E 35): rear stop +37 to +65 N; latched −21 N and −0.731 J.

Found and reported. Nothing was fixed, re-sized or relaxed.
1. **The 600 N overload is reached at the rear stop at the nominal E, not at the top of the range.** Hooks at the outer face: 600.8 N at E 35 (611.3 N with the handoff seat); 600 N is crossed at E 34.95 (34.35). Inner face: E 36.65 (36.00). At E 40: 654.8 to 698.6 N. The first issue said E 39.15.
2. **517 N nominal is exceeded on the hooks for every E above 29.6 to 31.6**, by 56 to 94 N at E 35 at the rear stop.
3. **New, not in the audit: the hooks already carry 552 to 579 N at E 35 when the string passes full-draw x**, against the 517.0 N of `points`. The "517 N" of the target build is a number of the 2026-11-29 CAD kink. The hooks see more than it over the whole end of the draw (+14 N per mm of kink y), and the nut sees less (490.5 N). carriage_statics reads `points`, so its hook load there is 7 to 12 % low. Not changed here (see requests).
4. **Strain at the rear stop: 1.038 to 1.060 % bending, 1.048 to 1.071 % with membrane**, once per cycle.
5. **The shot has 18.766 J at E 35, not 19.497 J** (−3.7 %), and that number moves 0.49 J per mm of latched x: 18.247 J with the nut pivot at the CAD bore (latched x −182.058, TRIG-14).
6. **The primary string leaves the cam's R6 corner inside the over-travel on the hooks** (audit O3): at 179.94° of 180° at −185.440 (outer face), on the flat by −185.643, on the R33 arc from −186.143. The slope drops from 12.4 to 11.7 N/mm; the force keeps rising. On the nut it stays on the corner.
7. The rear-stop string x still depends on the open seat (TRIG-13); both are solved. latch_contact still applies a constant 517.0 N; carriage_statics still stops at rear pin −180.843.

## Answer to audit STR-09.1

| Item | Answer |
|---|---|
| Finding 1 (one support for all positions, neither hooks nor nut) | Holds. Fixed as the audit's five points ask: (1) baseline.md §8.0 / §8.1.2 and this report say what y 5.352 is; (2) rear stop and over-travel on the hooks, latched on the nut, same string (Lp 186.496 = 166.50 + 20; today's 164.81 is STR-11's), `points` bit-identical; (3) hooks as the bracket 8.1–10.0, limits judged on the outer face, CAD-11 already has the read; (4) §8.4 limits, §8.5 energy and the requests redone; (5) 12 tests. My numbers equal the auditor's patch to the digit shown: 572.9 / 583.4, 586.6 / 597.0, 600.8 / 611.3 N; 1.0464, 1.0532, 1.0600 %; 490.5 N, 18.766 J; 600 N at E 36.65 / 36.00 and 34.95 / 34.35. |
| O1 latched x and nut pivot | Taken up: latched x read live from `frozen_cad_nut_z16` as well (−182.058); nut-held energy there 18.247 J; `nut_hold_curve_E35.csv` gives BAL the curve so the latched x is an input. |
| O2 latch_contact with the handoff seat gives −185.498 | Quoted in §8.1.1; −186.320 kept as a bound. TRIG-13's. |
| O3 cam flat | Computed, see Result 6 and §8.3. Tested (first over-travel point on the R6 corner, last on the R33 arc). |
| O4 scorecard `draw_strain` | Not touched (SUP 03:45: STR-12 adds the rear-stop row). |
| O5 cache slice / `design_sections` / version | `design_sections` now lists `carriage` and `plates_sliders`; the slice has `plate_y_band`; version 1.1.0. The rerun cost on a carriage knob stays (2–4 s): the over-travel end depends on it. |
| O6 empty over-travel says "solved to" | Fixed: note reads "no over-travel: …"; tested. |

## Acceptance

`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`.

| Line | Status | Number | Command |
|---|---|---|---|
| Solved to the rear-stop string position; points and results up to −183.643 bit-identical to STR-01 | PASS | `overtravel_points` (on the hooks, outer face) runs from −183.643 to −186.320 (7 points at 0.5 mm), covering −185.440; exact solves at −185.440 on each holder. draw_force output at commit `3fa52f1` and now, new keys stripped: identical on `frozen_2026_11_29`, `cad_baseline`, `asbuilt_2026_11_30`, `frozen_cad_nut_z16`. Committed `baseline_curve_E35.csv` reproduced exactly | `PY -m pytest -q px2_twin/sims/string_opt/test_positions.py -k "unchanged or reaches or whole_run"` |
| Three positions: hook, U, strain (bending and membrane), Tp, Ts, axle, cam rotation, E 30/35/40; definition of string x per sim; TRIG-13 quoted as open | PASS | table above and baseline.md §8.3; §8.1.1 string x per sim (one definition: string centre x in B), §8.1.2 the holder along y; TRIG-13 open, both seats solved. Latched and rear-stop x from live latch_contact runs | `PY -m px2_twin.sims.string_opt.positions` → `positions_metrics.json` keys `holders`, `positions_string_x_B`, `E_sweep.<E>.holders.<holder>.positions` |
| Every value over a limit at the rear stop listed against that limit | PASS (as a list; the values themselves are over) | baseline.md §8.4; `limit_table` (165 rows, 86 over), `E_at_limit_GPa`. At −185.440 on the outer face: 517 N exceeded at E 35 (+83.8) and E 40 (+169.6), 600 N at E 35 (+0.8) and E 40 (+86.6); at E 30 515.0 N, 2.0 under 517. Strain 1.0515 % / 1.0619 %. Cam rotation 92.73°, under 120° (assumed). No limit, check or threshold changed | `git diff 3fa52f1 -- px2_twin/sims/draw_force/sim.py` (checks block untouched); `git diff 3fa52f1 --stat -- tests px2_twin/core data px2_twin/sims/draw_force/test_sim.py` (empty) |
| Shot starts at the latched position: limb energy above brace there for BAL, and hand work beyond it | PASS | **18.766 J** at E 35 (16.085 / 21.446), string on the nut. Hand work at the string brace → rear stop on the hooks 21.987 to 22.955 J; given back during pull-away 3.222 to 4.189 J (1.162 J of nut-held travel + 2.059 to 3.027 J change of holder). CORE-04's 511.6 N / 19.78 J is reproduced on the CAD Load kink (511.57 N, 19.782 J) and is not a state of the build | `positions_metrics.json` `E_sweep.<E>.energy` |
| Convergence: draw step halved twice, values hold; W = ΔU to the rear stop within the STR-01 tolerance | PASS | on the hooks (outer) and on the nut: 6 significant figures over draw step 1.0 → 0.125, RK4 30 → 240, cam polyline 0.05 → 0.00625, one at a time and all together. W − ΔU to the rear stop on the hooks −0.18 mJ (−0.76 mJ all quartered) against 0.01 J | `positions_metrics.json` `convergence`; `PY -m pytest -q px2_twin/sims/string_opt/test_positions.py -k work` |
| Request to CORE: missing rear-stop values can be filled, with file and keys | PASS | CORE-1796099295 (supersedes CORE-1796091155): `overtravel_points`, `overtravel_end_string_x_B`, `overtravel_kink_y_B`, `kink_y_B`, `strain_total_pct`, `axial_clamp_N`; latched values through `solve_at_string_x(..., kink_y)` and `positions_metrics.json` keys | `ops/requests/CORE-1796099295.md` |

Tests: `PY -m pytest -q px2_twin/sims/string_opt/test_positions.py px2_twin/sims/draw_force` → 14 passed (12 in `test_positions.py`); with `px2_twin/sims/string_opt` as a whole 21 passed. Full suite: see the last line of this report.

Reproduction: `positions` run twice; the three output files are byte-identical (`cmp`).

## Assumptions
- E 35 GPa, range 30–40: `assumed`. Forces scale with E to 6 × 10⁻¹³.
- Section `scaled_25mm` (I 191.2 mm⁴, A 95.7 mm² per limb): `assumed`, as STR-01.
- **Hook kink y 8.1 to 10.0: `assumed`** from `plates_sliders.plate_y_band` (= frozen snapshot `legacy_stations_Y.D1.plate`, as-built `y_extents.PlateSliderV3-4`). The bearing edge and its break are not read. My reading: a string crossing a flat-backed plate leaves at the outer edge, so 10.0 is the physical end and 8.1 a lower bound. The engine's `overtravel_points` use the outer face.
- Nut kink y 3.5236: CAD (`2026-12-01_asbuilt.json`, `strings.anchors.primary.kink_arc`). Frozen-design nut 3.3736: derived (face 3.25 from handoff 3.4, same construction).
- The string model on any holder: straight along y, R 1.5 arc of the centreline, span, wrap. String x is the centreline at y = 0.
- String length: handoff Load string 166.50 + 20 per half (twin Lp 186.496), cable 165.020. Not today's CAD string (164.81, STR-11).
- Limits 517 / 600 N and 1.0 %: North Star defaults. 120° cam: `assumed` (lane brief).
- Latched −183.126 and rear stop −185.440: latch_contact outputs (`simulated`). Rear stop x −183.52: a document value (docs/core/drift.md). Seat −2.8: handoff; TRIG-13 open.

## Alternatives considered
| Option | For | Against | Pick |
|---|---|---|---|
| Change `hook_pin_y_B` / move `points` onto the hooks | one curve, on the real holder during the draw | `points`, peak, stroke, checks and every downstream sim would move; the task orders them bit-identical; the snapshot is frozen | no |
| **Kink y as an argument of the solve; engine over-travel on the hooks (outer face); `points` untouched** | each state on its holder, nothing upstream of full draw moves, one string | two lists on different holders that must not be joined: stated in the schema, the doc and the note field | **yes** (decision logged) |
| Engine over-travel at both faces | the bracket in the output | doubles the list for a value CAD-11 will fix; the inner face is available through `solve_at_string_x` and in `positions_metrics.json` | no |
| Latched state inside the engine output | CORE reads one object | draw_force runs before latch_contact and does not know the latched x; the nut kink y is not in the twin's schema (CORE's) | no: `nut_hold_curve_E35.csv` + API, schema fields requested |

## What I did not do or check
- No CAD read: the hook bearing edge (CAD-11), the groove ends, the rear stop x.
- The hand-over from hooks to nut (string on both, sliding between kinks): only the end states.
- The hook-held case with today's CAD string (164.81): STR-11. It raises the forces further.
- carriage_statics, latch_contact: not changed. Hand force at the lever at the rear stop and with the hook-held force: not simulated.
- Edge break on the hook plate, serving thickness, friction at the kink, string stretch, the −y side, 3D effects.
- Uniqueness of the equilibrium branch past full draw: continuation only, energy matches force pointwise, and two paths to the same state agree (kink moved at full draw vs drawn on the hooks from brace); no search for other roots.
- Interference at the over-travel pose (cams 5 to 8° past the CAD Load pose on the hooks).
- An independent second solver: the auditor's patch and elastica are the independent check of the first issue; this rework reproduces the auditor's holder numbers. My own independent check is the closed-form string length per state (test) and work = energy per holder.
- Mutation of the code to watch the new tests fail: not done.
- `test_positions.py` is this task's own unmerged test file; I rewrote parts of it because the over-travel list changed holder (the old test compared it with `points[-1]`). The first issue's values on the CAD Load kink are still asserted unchanged. No other test was touched.

## For the next lane
Requests filed: CORE-1796099295, TRIG-1796099299 (supersedes TRIG-1796091158), BAL-1796099303 with a correction, SUP-1796099306 (carriage_statics reads `points`).
- **BAL**: limb energy above brace for the shot = string on the nut at the latched x: **18.766 J at E 35** (`positions_metrics.json` `E_sweep.35.energy.shot_dU_latched_nut_asbuilt_J`), not 19.497 or 19.762. Take the latched x as an input: `docs/strings/nut_hold_curve_E35.csv` (× E/35), slope = nut force 490.5 N = 0.49 J/mm. After release the string is on the bolt nock (kink near y 0), not on the nut: the force along the power stroke is the curve for that kink y, not computed here (nock width not in the twin); the energy total is path-independent. Requests BAL-1796099303 and its correction.
- **CORE**: `df["overtravel_points"]` is on the hooks (kink y in `overtravel_kink_y_B` and on each point as `kink_y_B`); its first row is at full-draw x and is not `points[-1]`. Do not join the lists into one curve. Rear stop values: interpolate in it. Latched values: `DRAW_SIM.solve_at_string_x(design, cad, [x], kink_y=<nut>)`. Schema fields for the nut and hook kink y would remove my constants (requested).
- **STR-03 / STR-04 / STR-11 / STR-12**: `from px2_twin.sims.string_opt.positions import holders, solve_positions`; `solve_positions(design, cad, {"rear": x}, kink_y=holders(design, cad)["hook_outer"]["kink_y"])`. Judge 517 / 600 N at the rear stop on the outer face and the larger seat until CAD-11 and TRIG-13 close. carriage_statics needs the hook-held curve (a whole-draw run with `kink_y`), not `points`.
- **TRIG**: nut load latched 420.5 / 490.5 / 560.6 N (E 30 / 35 / 40); hook load at the rear stop as above. latch_contact's constant 517.0 N is neither.

Full suite at the submitted tree, run alone on WINDER: `PY -m pytest -q` exit code 0, no failure or error (this configuration prints no count line). Nothing was installed. No tool or PC problem this session.
