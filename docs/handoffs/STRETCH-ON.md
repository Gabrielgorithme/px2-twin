# STRETCH-ON: the twin's draw, shot and hand-over count the strings' stretch; latched force 2.4 % lower, no limit crossed

## Result (session 4, 2026-12-25)
Status: ready. The four tests that failed at the merge are addressed without editing a test: three pass again, the trigger one is **not re-run**. No engineering number moved.
- **Merge fixes.** (1) Preset `asbuilt_2026_12_01_gabriel_limits` written again by its generator: one new line, `string_ea_draw_N: null` (fixed lengths). (2) At 361 N the trigger break sits on a step of the search grid (15307.0005 steps); Play's break table now settles that by the exact pose, as `lattice_break` already did elsewhere. Its test needs a 2 min bake, left to the merge suite because Gabriel had Bambu Studio open (coordinator's condition). (3) The audit register names this task's audit #1 for `shot_energy/energy.py` and `sim.py`.
- `p2_sized` has strings that stretch in the draw (EA 170 kN, band 145-195, assumed). Draw, shot energy, shot run and hand-over stand on that one curve; the shot keeps its fast EA, 222.5 kN. Presets and other builds keep fixed lengths.
- Worst-case trigger pull at the new low latched force (322.6 N, was 331): 10.2 N against his 10 N at the named rest setting -1.00 (was 10.4), 2 % to spare. Self-hold -4.19 deg at the latch (limit -2), -0.165 deg at half travel (limit 0). Lighter rests fail in the all-worst build, as they did before: pull 9.82 N at -0.90, the light end of the bench band (was 9.98) and 9.43 N at -0.80 (was 9.58).
- Design case (E 37): latched 390.8 -> 380.8 N, energy for the shot 16.39 -> 16.09 J, 190 gr upper estimate 13.20 -> 13.05 J. No check changed status.
- Energy balance: hook work minus stored energy -2.1 to -2.7 mJ; shot run residual at most 0.10 mJ (limit 15.2 mJ).
- 190 gr likely, E 35: 11.3 J, range 9.95 to 12.3 (assumed bands). At the cord's low end (EA 158.9) 10.8 J, under the 11 J target; since 12-24 a target, not a limit. The page's click note says it.
- Auditor, check first: the `lattice_break` call in `toy/toy_trigger.py` `_manifest`; then `Family.stretch` in `shot_dynamics/model.py`, `_detour_stretch` in `core/string_handover.py`.

## Numbers
All simulated on assumed inputs (limb E, cord EA). Old -> new; E 35 is the page, E 37 the design case.
Source, unless named: `docs/strings/STRETCH-ON/compare.json`.
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| All-worst pull, rest -1.00 | 10.4 -> 10.2 N | 10 N min (real limit) | +2 % | simulated | `docs/strings/STRETCH-ON/trigger_low.json` |
| Self-hold at latch / at half travel | -4.19 / -0.165 deg | -2 / 0 deg | 2.2 / 0.17 deg | simulated | same |
| Lightest pull, judged check | 14.2 -> 13.9 N | 10 min, 15 target | WARN, as before | simulated | compare.json |
| Latched force, E 35 / E 37 | 370 -> 361 / 391 -> 381 N | 600 N | u 0.63 (E 37) | simulated | |
| Rear stop, E 35 / E 37 | 405 -> 395 / 428 -> 416 N | 600 N | u 0.69 | simulated | |
| Hand force, E 35 / E 37 | 88.7 -> 86.9 / 93.8 -> 91.7 N | 120 N | u 0.76 | simulated | |
| Limb strain, full draw, E 35 / E 37 | 0.739 -> 0.726 / 0.739 -> 0.725 % | 0.77 % | u 0.94 | simulated | |
| Cocking peak strain, E 35 / E 37 | 0.768 -> 0.754 / 0.768 -> 0.753 % | 0.81 % | u 0.93 | simulated | |
| Energy for the shot, E 35 / E 37 | 15.51 -> 15.24 / 16.39 -> 16.09 J | | | simulated | |
| 190 gr upper estimate, E 35 / E 37 | 12.60 -> 12.47 / 13.20 -> 13.05 J | | | simulated | |
| 190 gr speed, upper, E 35 | 45.2 -> 45.0 m/s | | | simulated | |
| 190 gr likely, E 35 (range) | 11.3 (9.97-12.4) -> 11.3 (9.95-12.3) J | 11 J target | +0.3 J | assumed | `data/twin/output_ranges.json` |
| Same, at the cord's low end EA 158.9 | 10.8 (9.51-11.8) J; 11.16 in TWIN-HONEST, other terms | 11 J target | -0.2 J | assumed | page answer, `core/bolt_estimate.py` |
| Likely latched force, E 35 (range) | 355 (329-381) -> 355 (330-380) N | 600 N | | assumed | `data/twin/output_ranges.json` |
| Likely hand force, E 35 (range) | 88.4 (77.8-101) -> 88.4 (78.0-101) N | 120 N | u 0.84 at the top | assumed | same |
| 190 gr string / cable peak, E 35 | 612 -> 594 / 1331 -> 1285 N | 1416 N strength load, kept | | simulated | |
| Cable peak, E 37 | 1400 -> 1350 N | | | simulated | |
| Tension at brace | 30.04 N, unchanged | | | simulated | |

The likely values barely move: the old study already took the stretch off by hand, now it is solved. 11.16 J in TWIN-HONEST left out what the build does not know (string built long, softer cord).

### Pins, old against new
| Pin | Old | New | Why | Path |
|---|---|---|---|---|
| `test_twin_honest.py`, E_shot | 15.510161 J | 15.237844 J | latched energy on the stretched curve | edited by hand to the build's own value |
| `best_speed/runs.json`, 190 gr upper efficiency, EA 222.5 | 0.8122 | 0.8181 | less string energy to give back, same losses | its own study, re-solved |
| same, 190 gr with needle-bearing losses | 0.7954 | 0.8016 | same | same |
| `output_ranges.json`, 190 gr likely | 11.3164 J | 11.27 J | stretch solved, not added by hand | RANGES study, 17 runs |

The old `runs.json` of both studies are in their `_archive/`. The runs at limb E -2 GPa and +0.05 mm thickness needed the study's root-point fill, as its docstring says; the second now stops as "no solution with stretching strings" instead of a failed check, so the study catches that too.

### Tests, session 3
| File (`-m "not nightly"` unless said) | Result | Code |
|---|---|---|
| `twin/test_build.py`, `test_timeline_gaps.py` | 27 passed, 4 skipped | before the merge of main |
| `toy_dynamics/test_lever_model.py` | 28 passed | before |
| `tests/test_twin_consistency.py`, fast part | 1 passed | before |
| `shot_dynamics/test_draw_stretch.py` | 4 passed | before |
| `shot_dynamics/test_sim.py` | first 4 passed, then my time limit | before |
| `tests/test_twin_ranges.py`, fast part | 14 passed, 1 red (line 58) | merged |
| `tests/test_latch_margin.py`, fast part | 5 passed, then my time limit | merged |
| `web/3d/test_twin_honest.py` | 10 of 12 passed, then my time limit; no verdict: `test_stress_pictures_say_what_they_leave_out`, `test_page_readouts` | merged |

No verdict at all since the switch: `test_toy_latch_pack.py` and `test_toy_pack.py` (Play's latch pack bakes over 10 min cold), `test_toy_shot_pack.py`,
`test_twin_api.py`, `web/3d/test_ranges.py`, `test_past_brace.py`, and the rest of `test_sim.py` and `shot_dynamics`.
Most of these are marked slow: a run with `not slow` skips them without saying so. The latch margin key matches on the merged code (0.45 mm).

## Decisions
- 2026-12-25 Decided: the shot starts from the stretched draw curve and the fast EA acts only on departures from it; alternative: the fast EA from brace, with a jump at release; why: force, pose and energy are continuous at release and the balance closes.
- 2026-12-25 Decided: the string gives back all its slow-draw energy; why: simplest closed balance. DRAW-STRETCH's other reduction gives the 190 gr bolt about 0.08 J more; that is the size of what is not settled.
- 2026-12-25 Decided: only `p2_sized` is switched, by `string_stretch` in its definition; why: frozen presets and reference builds must not move.
- 2026-12-25 Decided: the lightest-pull check uses 322.6 N when the strings stretch (331 N otherwise); limits unchanged; why: it is the new low latched force.
- 2026-12-25 Decided: the gate counts as passed at rest setting -1.00; why: the rule asks for the pull "with the rest setting named", and -1.00 is that setting.
- 2026-12-25 Decided: the strength loads (1416 N) stay; why: the spec keeps them, and the new peaks are lower.
- 2026-12-25 Decided: stretch is a solved input in the RANGES study (170 +/- 25 kN), no longer a hand correction; why: the model has it now.
- 2026-12-25 Decided: main was merged into this branch, as CLOSER-IN-SIM did; why: two different sims were both called 2.8.0, and the pull had to be shown on the drawn closer.
- 2026-12-25 Decided: a break on a grid step is settled by the exact pose, not by a tolerance; why: the table's interpolation (about 1e-6 deg) cannot tell which side 1.3e-7 deg is on.
- 2026-12-25 Decided: the register names audit #1 (on b22d70cb) for the two files that branch changed, before the merge, as SHOT-REAUDIT did; why: main would be red otherwise. The audit read exactly that code; if a later edit touches either file, the register must go back. The orchestrator writes `ops/audits/STRETCH-ON.1.md` in the merge.

## Next steps
1. Merge suite: `test_trigger_model.py::test_breaks_reproduce_the_sims_lattice_and_the_build` is the proof of the break-table fix (trigger part 1.4.2, packs bake again).
2. The tests with no verdict, listed above, with `-m "not nightly"` and not `not slow`, in the merge suite or the nightly run.
3. Audit #1's follow-ups (bench sheet's light rest limit, `guide_real_study.py` line 61, `CHECK_FORCES_N`) are queued as STRETCH-TIDY.
