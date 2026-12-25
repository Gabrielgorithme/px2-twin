# STRETCH-ON: the twin's draw, shot and hand-over count the strings' stretch; latched force 2.4 % lower, no limit crossed

## Result (session 2, 2026-12-25)
Status: continue. The switch and the RANGES study are solved. Left: most tests since the switch (this session's test time ran out, with little to show) and one test edit for the coordinator.
- `p2_sized` has strings that stretch in the draw (EA 170 kN, band 145-195, assumed). Draw, shot energy, shot run and hand-over stand on that one curve; the shot keeps its fast EA, 222.5 kN. Presets and other builds keep fixed lengths.
- Worst-case trigger pull at the new low latched force (322.6 N, was 331): 10.2 N against his 10 N at the named rest setting -1.00 (was 10.4), 2 % to spare. Self-hold -4.19 deg at the latch (limit -2), -0.165 deg at half travel (limit 0). At rest -0.90 / -0.80 the all-worst pull is 9.82 / 9.43 N; it was already under 10 before (9.98 / 9.58).
- Design case (E 37): latched 390.8 -> 380.8 N, energy for the shot 16.39 -> 16.09 J, 190 gr upper estimate 13.20 -> 13.05 J. No check changed status.
- Energy balance: hook work minus stored energy -2.1 to -2.7 mJ; shot run residual at most 0.10 mJ (limit 15.2 mJ).
- 190 gr likely, E 35: 11.3 J, range 9.95 to 12.3 (assumed bands). At the cord's low end (EA 158.9) 10.8 J, under the 11 J target; since 12-24 a target, not a limit. The page's click note says it.
- **One red test, not edited:** `test_twin_ranges.py` line 58 wants limb strain not to depend on E (< 0.001 %). It now moves -0.00129 % per +2 GPa: -0.00049 as before, -0.00073 expected from the stretch. Proposal in Next steps.
- Auditor, check first: `Family.stretch` in `shot_dynamics/model.py`, `_detour_stretch` in `core/string_handover.py`.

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

### Tests, session 2
Passed: `test_line_endings.py` 4 of 4, `test_twin_ranges.py` 14 of 15 (red: above). No verdict, stopped by my own time limits on cold caches and a busy PC (about 24 test minutes): `test_twin_consistency.py`, `test_latch_margin.py` with `test_lever_model.py`, five tests of `test_twin_honest.py`. Read directly, not as a test: the latch margin study's key still matches (0.45 mm, pinch 0).

## Decisions
- 2026-12-25 Decided: the shot starts from the stretched draw curve and the fast EA acts only on departures from it; alternative: the fast EA from brace, with a jump at release; why: force, pose and energy are continuous at release and the balance closes.
- 2026-12-25 Decided: the string gives back all its slow-draw energy; why: simplest closed balance. DRAW-STRETCH's other reduction gives the 190 gr bolt about 0.08 J more; that is the size of what is not settled.
- 2026-12-25 Decided: only `p2_sized` is switched, by `string_stretch` in its definition; why: frozen presets and reference builds must not move.
- 2026-12-25 Decided: the lightest-pull check uses 322.6 N when the strings stretch (331 N otherwise); limits unchanged; why: it is the new low latched force.
- 2026-12-25 Decided: the gate counts as passed at rest setting -1.00; why: the rule asks for the pull "with the rest setting named", and -1.00 is that setting.
- 2026-12-25 Decided: the strength loads (1416 N) stay; why: the spec keeps them, and the new peaks are lower.
- 2026-12-25 Decided: stretch is a solved input in the RANGES study (170 +/- 25 kN), no longer a hand correction; why: the model has it now.

## Next steps
1. Coordinator, a test whose premise the approved stretch ended (lock, "obsolete tests"): in `tests/test_twin_ranges.py` line 58 replace `abs(up("limb_E", "limb_strain")) < 1e-3` by `-2e-3 < up("limb_E", "limb_strain") < 0`, comment "a stiffer limb pulls harder, the strings stretch more, the limb bends a little less". The bound is wider, the sign is new. Until then that test is red at the merge.
2. Tests with no verdict since the switch, one file at a time, `-m "not nightly and not slow"` (`test_latch_margin.py` has a 12 min slow solve). Builds `p2_sized`, `p2_pick`, `p2_pick_strbal` and Play's lever (503 s cold) and cocking (239 s) packs are now in the cache, so these should run in minutes; not tried: `tests/test_twin_consistency.py`, `test_twin_api.py`, `test_latch_margin.py`; `px2_twin/twin/test_build.py`, `test_timeline_gaps.py`, `test_toy_*_pack.py`; `sims/toy_dynamics/test_lever_model.py`; the slow part of `sims/shot_dynamics`; `web/3d/test_twin_honest.py` and `test_ranges.py` (browser, alone).
3. For the coordinator: `run2/lock/0_rules_and_sources.md` rows 1 and 3 name 331 N as the low latched force; it is 323 N now.
