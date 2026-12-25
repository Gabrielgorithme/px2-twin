# STRETCH-ON: the twin's draw, shot and hand-over count the strings' stretch; latched force 2.4 % lower, no limit crossed

## Result (session 1, 2026-12-25)
Status: continue. The switch is made and solved; the RANGES re-run and part of the tests wait for the PC (paused 15:36 for Gabriel's print).
- `p2_sized` now has strings that stretch in the draw (EA 170 kN, band 145-195, assumed). Draw, shot energy, shot run and hand-over stand on that one curve; the shot keeps its fast EA, 222.5 kN. Presets and the other builds keep fixed lengths.
- Worst-case trigger pull at the new low latched force (322.6 N, was 331): 10.2 N against his 10 N at the named rest setting -1.00 (was 10.4). Self-hold -4.19 deg at the latch (limit -2), -0.165 deg at half travel (limit 0). The gate passed with 2 % to spare. At rest -0.90 / -0.80 the all-worst pull is 9.82 / 9.43 N; it was already under 10 before (9.98 / 9.58).
- Design case (E 37): latched 390.8 -> 380.8 N, energy for the shot 16.39 -> 16.09 J, 190 gr upper estimate 13.20 -> 13.05 J. No check changed status between old and new.
- Energy balance: hook work minus stored energy -2.1 to -2.7 mJ; shot run residual at most 0.10 mJ (check limit 15.2 mJ).
- The likely 190 gr bolt at the page's E 35 is about 11.3 J at EA 222.5, but about 10.8 J at the cord's low end (EA 158.9), under the 11 J target. Since 12-24 that is a target, not a limit. The page's click note now says it.
- Until the RANGES re-run, the page takes the stretch off twice in the likely energy (11.21 instead of 11.28 J).
- Auditor, check first: `Family.stretch` in `shot_dynamics/model.py` and `_detour_stretch` in `core/string_handover.py`.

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
| 190 gr likely, E 35, stretch counted once | 11.3 J (11.32 before) | 11 J target | +0.3 J | simulated + assumed losses | hand sum, RANGES pending |
| Same, at the cord's low end EA 158.9 | 10.8 J (11.16 in TWIN-HONEST, other terms) | 11 J target | -0.2 J | simulated + assumed losses | hand sum, RANGES pending |
| 190 gr string / cable peak, E 35 | 612 -> 594 / 1331 -> 1285 N | 1416 N strength load, kept | | simulated | |
| Cable peak, E 37 | 1400 -> 1350 N | | | simulated | |
| Tension at brace | 30.04 N, unchanged | | | simulated | |

11.16 J in TWIN-HONEST left out what the build does not know (string built long, softer cord); on that basis the new value is 11.0 J.

### Pins, old against new
| Pin | Old | New | Why | Path |
|---|---|---|---|---|
| `test_twin_honest.py`, E_shot | 15.510161 J | 15.237844 J | latched energy on the stretched curve | edited by hand to the build's own value |
| `best_speed/runs.json`, 190 gr upper efficiency, EA 222.5 | 0.8122 | 0.8181 | less string energy to give back, same losses | its own study, re-solved |
| same, 190 gr with needle-bearing losses | 0.7954 | 0.8016 | same | same |
Not re-run yet: `docs/twin/RANGES/runs.json`. The old one is in its `_archive/`, as is best_speed's.

## Decisions
- 2026-12-25 Decided: the shot starts from the stretched draw curve and the fast EA acts only on departures from it; alternative: the fast EA from brace, with a jump at release; why: force, pose and energy are continuous at release and the balance closes.
- 2026-12-25 Decided: the string gives back all its slow-draw energy; why: simplest closed balance. DRAW-STRETCH's other reduction gives the 190 gr bolt about 0.08 J more; that is the size of what is not settled.
- 2026-12-25 Decided: only `p2_sized` is switched, by `string_stretch` in its definition; why: frozen presets and reference builds must not move.
- 2026-12-25 Decided: the lightest-pull check uses 322.6 N when the strings stretch (331 N otherwise); limits unchanged; why: it is the new low latched force.
- 2026-12-25 Decided: the gate counts as passed at rest setting -1.00; why: the rule asks for the pull "with the rest setting named", and -1.00 is that setting.
- 2026-12-25 Decided: the strength loads (1416 N) stay; why: the spec keeps them, and the new peaks are lower.
- 2026-12-25 Decided: stretch is a solved input in the RANGES study (170 +/- 25 kN), no longer a hand correction; why: the model has it now.

## Next steps
1. When the coordinator writes that the PC is free, at most two heavy processes: `python -m docs.twin.RANGES.study` (17 runs, about an hour; the draw curves of the first 3 are cached in `scratch/ranges/cache`, their rows are not saved). It now saves after each run. Then replace the two hand sums above and add its pins, old against new.
2. Tests not run since the switch: `tests/test_twin_consistency.py`, `test_twin_api.py`, `test_latch_margin.py`, `test_twin_ranges.py`; `px2_twin/twin/test_build.py`, `test_timeline_gaps.py`, `test_toy_*_pack.py`; `sims/toy_dynamics/test_lever_model.py`; the slow part of `sims/shot_dynamics`; `web/3d/test_twin_honest.py` and `test_ranges.py` (browser, alone).
3. For the coordinator: `run2/lock/0_rules_and_sources.md` rows 1 and 3 name 331 N as the low latched force; it is 323 N now.
4. Run the study here, not on Winder: Winder's Python (`run2/coord/winder_py_requirements.txt`) has no pydantic or shapely.
