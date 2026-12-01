# STR-09 Draw curve to the rear stop and at the latched position
Branch `task/STR-09`, 4 commits plus 1 merge of `origin/main`, 2026-12-01, WINDER.

## Result
`draw_force` now solves the whole system past full draw to the rear stop. The new list `overtravel_points` runs to string x −186.320. The existing `points`, the full-draw results and the checks are bit-identical to STR-01. Every point also carries the bending-plus-membrane strain (`strain_total_pct`, `axial_clamp_N`). `DrawForceSim.solve_at_string_x` solves exactly at given string positions. The runner `px2_twin/sims/string_opt/positions.py` writes `docs/strings/positions_metrics.json` and `overtravel_curve_E35.csv`. `docs/strings/baseline.md` §8 has the tables. There are 7 new tests.

All values are `simulated`; E is `assumed`.

| E 35 (E 30 / E 40) | Full draw −183.643 | Latched −183.126 | Rear stop −185.440 | Rear stop, hx seat −186.320 |
|---|---|---|---|---|
| Hook N | 517.0 (443.2 / 590.9) | 511.6 (438.5 / 584.7) | **536.3 (459.7 / 612.9)** | 546.0 (468.0 / 624.0) |
| U above brace J | 19.762 | **19.497** (16.711 / 22.282) | 20.709 | 21.185 |
| Strain bending / + membrane % (E-free) | 1.0004 / 1.0096 | 0.9953 / 1.0044 | 1.0181 / 1.0276 | 1.0267 / 1.0363 |
| Tp / Ts N | 264.2 / 360.1 | 261.6 / 357.1 | 273.2 / 370.5 | 277.8 / 375.6 |
| Axle load N, column angle | 618.4, 23.1° | 613.0, 23.2° | 637.5, 22.8° | 647.1, 22.7° |
| Cam rotation from brace | 85.52° | 84.89° | 87.73° | 88.81° |

Found and reported. Nothing was fixed or relaxed.
1. **At E 40 the hook force at the rear stop exceeds the 600 N overload:** 612.9 N, or 624.0 N with the handoff seat. The 600 N line is crossed at E 39.15 (E 38.46 with the hx seat). At E 35 the force is 19.3 N over the 517 N nominal.
2. **The rear-stop string x depends on the open seat question (TRIG-13).** latch_contact carries the string at rear pin −1.920 (−185.440). carriage_statics and the handoff carry it at −2.800 (−186.320). The difference is 0.88 mm, 9.7 N at E 35 and 11.1 N at E 40. Both are solved, and the sweep covers both.
3. **latch_contact applies a constant 517.0 N** (`points[-1]`) through approach and rear stop. draw_force gives 536.3 N at the rear stop and 511.6 N at the latched position. TRIG has been told (TRIG-1796091158); latch_contact was not touched.
4. **carriage_statics stops at rear pin −180.843**, so the hand force over the last 2.677 mm is still not simulated. It reads `points` only, which I left unchanged on purpose. The owner of carriage_statics is not listed in `BOARD.json` `lanes`, so I raised it in the CORE request.

## Acceptance
| Line | Status | Number | Command |
|---|---|---|---|
| Solved to the rear-stop string position; points and results up to −183.643 bit-identical to STR-01 | PASS | `overtravel_points` reaches −186.320 (6 points at 0.5 mm), covering −185.440; exact probe at −185.440. Whole output compared field by field on `frozen_2026_11_29` and `cad_baseline` (new keys stripped): identical. Committed `baseline_curve_E35.csv` reproduced exactly | `python -m pytest -q px2_twin/sims/string_opt/test_positions.py -k "unchanged or reaches"` |
| Three positions: hook, U, strain (bending and membrane), Tp, Ts, axle, cam rotation, E 30/35/40; definition of string x per sim; TRIG-13 quoted as open | PASS | table above; baseline.md §8.1 (draw_force: string at y = 0 behind the hook pins = pin x − 1.5; latch_contact: string centre at rear pin + (−1.920, 18.807); carriage_statics: rear pin + hx). Latched and rear-stop x read from a live latch_contact run | `python -m px2_twin.sims.string_opt.positions` → `positions_metrics.json` keys `positions_string_x_B`, `E_sweep` |
| Every value over a limit at the rear stop listed | PASS | baseline.md §8.3; `limit_table` (60 rows). Over at −185.440: 517 N at E 35 (536.3) and E 40 (612.9); 600 N at E 40 (612.9); strain 1.0181 % bending / 1.0276 % with membrane at every E. Cam rotation 87.7° is under 120°. No limit, check or threshold changed | `git diff bc2f7f3 -- px2_twin/sims/draw_force/sim.py` (checks untouched) |
| Shot starts at the latched position: limb energy above brace there for BAL, and hand work beyond it to the rear stop | PASS | **19.497 J** at E 35 (16.711 / 22.282). Work at the string from latched to rear stop: 1.212 J (1.039 / 1.385); 1.688 J to −186.320. CORE-04's 511.6 N / 19.78 J (absolute U) reproduced as 511.57 N / 19.782 J | `positions_metrics.json` `E_sweep.<E>.energy` |
| Convergence: draw step halved twice, values at the positions hold; W = ΔU to the rear stop within the STR-01 tolerance | PASS | exact values identical to 7 significant figures over draw step 0.5/0.25/0.125, RK4 60/120/240 and cam 0.025/0.0125/0.00625 (ΔU at the rear stop moves by 0.07 mJ with RK4). W − ΔU to the rear stop −0.39 mJ (−0.77 mJ at 0.125 mm) against 0.01 J | `positions_metrics.json` `convergence`; `pytest ... -k work` |
| Request to CORE: missing rear-stop values can be filled, with file and keys | PASS | CORE-1796091155: `DrawForceOutput.overtravel_points`, `overtravel_end_string_x_B`, `strain_total_pct`, `axial_clamp_N`; change point `cycle_adapters.adapt_draw_force` | `ops/requests/CORE-1796091155.md` |

Tests: `python -m pytest -q px2_twin/sims/string_opt px2_twin/sims/draw_force` gives 16 passed. Full suite `python -m pytest -q`: all passed, 5 min 36 s, run alone.

## Assumptions
- E 35 GPa, range 30–40: `assumed`. Every force is shown across the range and scales with E to 2 × 10⁻¹⁵.
- Section `scaled_25mm` (I 191.2 mm⁴, A 95.7 mm² per limb): `assumed`, as in STR-01. The membrane term uses the same section scaling for A.
- Limits 517 / 600 N and 1.0 % strain come from the North Star defaults. The 120° cam limit is `assumed` (lane brief).
- Latched −183.126 and rear stop −185.440 are latch_contact outputs (`simulated`). The rear stop x −183.52 in the preset is quoted from a document, not read from the CAD (docs/core/drift.md).
- The hx seat −2.8 is the handoff value. Which seat is right is TRIG-13's question.

## Alternatives considered
| Option | For | Against | Pick |
|---|---|---|---|
| Append over-travel to `points` | the contract reads it unchanged | peak, stored energy, stroke and checks would move to the rear stop; carriage_statics would extend its range and latch_contact's F_string (`points[-1]`) would become 546 N. Silent changes in two other lanes' sims | no |
| **Separate `overtravel_points`** | full-draw definitions and downstream sims unchanged; the contract change is one line, requested | CORE has to read a second key | **yes** (decision logged) |
| End at −185.440 only | exactly the task's position | misses the hx-seat case while TRIG-13 is open | no: end at −186.320, which covers both |

## What I did not do or check
- No CAD read. The seat offset, the rear stop x and the string diameter all come from the twin's inputs.
- Hand force at the lever and carriage forces at the rear stop: carriage_statics, not changed.
- At the latched position the nut holds the string. draw_force still wraps it on the hook pins (y ±5.352), and the nut's string contact width is not modelled.
- No check added for the over-travel. The task said nothing is to be fixed or changed. Whether a rear-stop check should exist is for SUP, STR-04 and TRIG.
- The −y side (audit STR-01.1 O2), string stretch and 3D effects: not done, as in STR-01.
- Mutation of the code to watch the tests fail: not done.

## For the next lane
- BAL: the shot starts from the latched position. Use limb energy above brace **19.497 J at E 35** (`positions_metrics.json` `E_sweep.35.energy.shot_dU_latched_J`), not 19.762 J.
- CORE (CORE-1796091155): add `df["overtravel_points"]` to `adapt_draw_force`. The new optional point keys are `strain_total_pct` and `axial_clamp_N`.
- STR-03 / STR-04: use `DRAW_SIM.solve_at_string_x(design, cad, [-183.126, -185.440, -186.320])` or `positions.solve_positions`. Judge 600 N on the larger of the two rear-stop seats until TRIG-13 closes. Strain with membrane is `strain_total_pct`.
- TRIG (TRIG-1796091158): the string force at the rear stop and at the latched position are as above. latch_contact's constant 517.0 N is not the force at either.
