# TWIN-RANGES: a click on a main output shows its likely range and what moves it most; readings have a file

## Result (session 1, 2026-12-23)
Status: ready.
- A click on latch force, stored energy, bolt speed or energy, hand force or limb strain (HUD, workstation readouts, headline, bolt panel) opens a note: likely range, page's value, largest contributor, every cause. At rest nothing shows. Where no range fits what is shown (other bolt weight, other cord, dry fire, changed bow), the note says why and gives no number.
- Nominal values are unchanged: no file in `px2_twin/core`, `twin`, `sims` or `effort` changed, the build key is still `af7aed28fb4cf708`, and the study's nominal run equals the cached build to 1e-9.
- Readings go in `data/twin/measured_points.json` (empty now; how to: `docs/twin/HOWTO.md`, "Measured points"). They draw over the draw curve and appear in the notes.
- Play trigger gauge: mark at 10 N, text "min 10 N, target 15 N, cap 45 N".
- **Reported, nothing changed:** the 190 gr bolt's likely energy is 11.4 J, low end 10.0 J (assumed). The low end is under row 31 of `0_rules_and_sources.md`, "More than 11 J at the bolt | real limit (goal) | Gabriel, NORTH_STAR". The likely value passes by 0.4 J; the page shows 12.6 J, an upper estimate. No other limit is crossed.
- Audit first: the bands below (most are assumed), and the two runs solved with filled root-table points (Decisions).

## Numbers
Simulated slopes on mostly assumed bands, so every range is labelled assumed. File: `data/twin/output_ranges.json`.

| Quantity | Page (simulated) | Likely (low to high) | Limit | Moved most by |
|---|---|---|---|---|
| Latch force | 369 N | 354 (328 to 380) N | 600 N | limb E |
| Stored energy | 15.4 J | 14.8 (13.7 to 16.0) J | none | limb E |
| Hand force | 88.4 N | 88.0 (77.5 to 101) N | 120 N | slider friction |
| Limb strain, full draw | 0.730 % | 0.709 (0.692 to 0.726) % | 0.77 % | cable length |
| Bolt 154 gr | 48.9 m/s, 11.9 J | 46.1 (42.8 to 48.4), 10.6 (9.15 to 11.7) J | see 190 gr | losses not modelled |
| Bolt 190 gr | 45.3 m/s, 12.6 J | 43.0 (40.3 to 44.9), 11.4 (10.0 to 12.4) J | > 11 J | losses not modelled |
| Bolt 250 gr | 40.7 m/s, 13.4 J | 39.0 (37.1 to 40.6), 12.3 (11.1 to 13.4) J | > 11 J | limb E |
| Bolt 400 gr | 33.3 m/s, 14.4 J | 32.3 (30.9 to 33.6), 13.5 (12.4 to 14.6) J | > 11 J | limb E |

The latch force's low end, 328 N, is 3 N under the 331-408 N band the trigger minimum is judged on: 1 %. It matters to one thin margin only, row 3's self-hold second part
(-0.03° at 331 N, simulated by TRIG-REAL-LOAD, being settled by TRIG-SELFHOLD); not evaluated at 328 N here.

At cord 170 kN the build's own check `shot_dynamics_vs_energy_balance` warns (it does not fail); the run is kept.

Inputs (full sources in `docs/twin/RANGES/study.py` and the data file):

| Input | In the build | Band | Label | Source |
|---|---|---|---|---|
| Limb E | 35 GPa | 33 to 37 | measured (one blank) | `docs/tests/limb_bending_2026-12-09.md` |
| Limb thickness | 5.00 mm | ±0.05 | assumed | TWIN_ACCURACY section 2 |
| String length, per half | 0 mm | 0 to +2, best +1 | assumed | `data/string_spec.json` build rule |
| Cable length after setting | 0 mm | ±0.5 | assumed | this task |
| Cord stiffness, shot | 222.5 kN | 170 to 250, best 209 | assumed | CORD_STIFFNESS |
| Slider friction | 0.2 | 0.1 to 0.3 | assumed | TWIN_ACCURACY section 2 |
| Tip mass, per side | 73.1 g | ±2 | assumed | TWIN_ACCURACY section 2 |
| String stretch while drawing | none | 145 to 195 kN, best 170 | assumed | `docs/strings/DRAW-STRETCH/results.json` |
| Lever pin friction | none | +3 to +4 % hand force | assumed | TWIN_ACCURACY section 2 |
| Shot losses not modelled | none | per bolt | assumed | `data/twin/bolt_best_estimate.json` |

Pictures: `docs/twin/RANGES/range_before_after.png` (notes), `docs/twin/RANGES/gauge_before_after.png` (gauge).

## Decisions
- 2026-12-23 Decided: contributors add as root of sum of squares about the likely value; alternative: worst-case sum; why: independent inputs do not all go wrong together. "About 2 chances in 3" treats each band as one standard deviation, itself an assumption.
- 2026-12-23 Decided: the range is centred on the likely value, not the page's, because the model leaves out stretch, pins and losses that go one way. The page's number is kept and named beside it.
- 2026-12-23 Decided: E 33 GPa and t 5.05 mm are solved with unconverged limb-root table points filled from neighbours up to 2000 N mm away (8 and 4 points, listed per run in `runs.json`), in the study only. Unfilled, the draw stops 137 mm out and `draw_work_energy` fails. At E 33 the fill moved the latched force by 0.0004 N; at t 5.05 the full-stroke result has only its symmetry with t 4.95 (+11.9 / -11.6 N) as a check.
- 2026-12-23 Decided: the study skips the nut-to-hook hand-over table: it feeds none of these outputs, and an old claim file in the shared cache blocked it.
- 2026-12-23 Decided: the bolt's stretch loss (0.05 to 0.07 J) was solved at 190 gr and is assumed the same in J for the other bolts.
- Existing test edited, as the spec asks: `test_toy_trigger.py` gauge text, old `"15 N"` and `"45 N"`, new `"min 10 N, target 15 N, cap 45 N"`.
- The HUD's own best-estimate bolt range covers losses only (TWIN-HONEST); the note's covers every input, so it is wider.

## Tests
All pass on the final data: `tests/test_twin_ranges.py` (15), `px2_twin/web/3d/test_ranges.py` (1, browser), `test_toy_trigger.py` (3, with the nightly Play test run by name), `tests/test_line_endings.py`, `tests/test_test_sets.py`, `tests/test_slow_list.py`.
The first browser runs failed on "no reading leaves no trace": reading pixels moves the canvas to software drawing, which alone changes 3021 values. The test now compares pictures from one renderer: a plain redraw changes 0, the readings 618, and removing them leaves 0.
Not run: the other viewer and workstation tests.

## Next steps
None for this task. Run the study again after any change to the build (`python -m docs.twin.RANGES.study`, delete nothing: move the old `runs.json` aside first); the note refuses its numbers if shot energy moves by more than 0.5 %.
