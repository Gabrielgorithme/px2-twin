# STRETCH-TIDY: rest band -1.04 to -1.10 deg, set at -1.07: the all-worst build keeps 10 N at 322.6 N, strip misread included

## Result (session 1, 2026-12-25)
Status: ready.
- **New rest band on the bench sheet: set -1.07 deg (strip 6.34 mm), lightest -1.04 (6.35), never past -1.10 (6.33).** It was -1.00, -0.90, -1.10.
- **Why:** at 322.6 N the all-worst build pulls 10 N at rest -0.947. The strip is read to 0.03 mm = 0.089 deg, so the lightest reading
  allowed is -1.035. Nothing in the band opens by itself.
- **All-worst build, old set point -> new:** pull 10.2 -> 10.5 N (limit 10); hold at half travel -0.165 -> -0.247 deg (limit 0); hold at
  latch -4.19 -> -4.36 deg (limit -2). Light end: 9.82 N at -0.90 (failed) -> 10.4 N at -1.04.
- **Tight spot:** at the light end with the strip misread by the full 0.03 mm: 10.0 N, no reserve. That takes the strip as reading the rest
  exactly. It really sits between sear pin and block and takes up part of their errors: the lightest build set with it has 11.9 N.
- **Cost:** 0.07 deg more travel; the longest draw breaks at 4.74 deg in the bow (mu 0.30). 4 deg is a guideline.
- `CHECK_FORCES_N` has 322.6 **beside** 331, not instead of it: a test names 331 (Decisions). Play's trigger tables and old breaks did not move.
- `guide_real_study.py` counts the strings: 15.69 -> 16.09 J. BOLT-GUIDE-WALL-CAD's margins move by 0.006 mm at most: no finding.

Auditor first: `rest_band.py` `strip_worst`, `strip_rest`, `report`; then the bench sheet, section 3. Simulated on assumed springs, bands, friction.

## Numbers
All-worst build at 322.6 N, simulated (2D latch_contact), pull at r 38 mm. Source: `docs/strings/STRETCH-TIDY/rest_band.json`.

| Rest (deg) | Strip (mm) | Pull, mu 0.05 (>= 10 N) | Hold half travel, mu 0.30 (<= 0) | Hold at latch (<= -2) | Roller to halves, worst of 28 draws |
|---|---|---|---|---|---|
| -0.90, old light end | 6.396 | **9.82 N** | -0.048 deg | -3.94 deg | 0.100 mm |
| -0.95 | 6.379 | 10.0 | -0.107 | -4.07 | 0.087 |
| -1.00, old set point | 6.362 | 10.2 | -0.165 | -4.19 | 0.074 |
| **-1.04, light end** | 6.349 | 10.4 | -0.212 | -4.29 | 0.063 |
| -1.05 | 6.345 | 10.4 | -0.224 | -4.31 | 0.060 |
| **-1.07, set point** | 6.338 | 10.5 | -0.247 | -4.36 | 0.055 |
| **-1.10, firm end** | 6.328 | 10.6 | -0.282 | -4.43 | 0.047 |
| -1.19, firm end misread | 6.298 | 11.0 | -0.389 | -4.65 | 0.023 |

| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Lightest build set with the strip, 6.35 misread to 6.38 | 11.9 N, hold -0.663 deg | 10 N, 0 deg | +19 % | simulated | rest_band.json |
| Roller to halves, draws set with the strip, 6.30 to 6.38 | 0.055 mm least | > 0 | | computed from CAD | same |
| Roller to halves, every error against the room | -0.056 (-1.00) -> -0.075 mm (-1.07) | > 0 | see below | computed | same |
| Over-travel margin, trimmed halves | 1.73 -> 1.66 deg | > 0.86 | 0.80 | computed | TRIG-TOL-REAL's formula |
| Pull at -1.07, nominal, 323-408 N / 517 N | 14.5-20.1 / 21.2-24.6 N | 10 min, 15 target | | simulated | rest_band.json |
| Shot energy in the guide study, E 37 | 15.69 -> 16.09 J | | | simulated | `docs/strings/STRETCH-TIDY/guide_energy.json` |
| Guide wall margin after 0.05 mm machining, least design bolt | 0.273 -> 0.272 mm | > 0, over a guideline | | simulated | same |
| Same, string low at the latch / 400 gr (moves most) | 0.235 -> 0.234 / 0.293 -> 0.288 mm | same | | simulated | same |
| Play's break at 322.6 N (new check row) | 3.88 deg, table and sim agree | | | simulated | trigger pack 1.4.3 |

- **Roller against the halves with every error stacked:** it already touched at -1.00. TRIG-TOL-REAL showed that such a trigger is pushed back until
  block and halves share the load, about where it sits at -0.80, with 2 deg of hold. Not solved again here.
- **mu 0.30, all-worst build:** the sim squeezes the string by 2.36 mm at cocking, and the build set with the strip does not finish its release
  (`released: false`). NUT-CATCH-REAL looked at both for the same low nut catch: the squeeze is an artefact of the start pose, the hang is the dry
  catch that grease clears. I did not re-check that here. Pull and hold are read before the release.
- **BOLT-GUIDE-WALL-CAD's stated least margin, 0.207 mm,** is the frozen 11-29 build's, with fixed strings: untouched.
- **Bench-sheet table at -1.07:** nominal, all-worst and the two end draws (sh14, sh06) were solved, not all 28 (PC busy); those two were the ends in
  every column at -1.00.

Tests: `test_trigger_model.py`, table, break and self-return tests, and `tests/test_line_endings.py`: 25 passed on the freshly baked pack. That includes
the break-table test STRETCH-ON had left open.

## Decisions
- 2026-12-25 Decided: light end -1.04, set point -1.07; alternative: keep -1.00; why: at -1.00 a strip misread by 0.03 mm gives 9.86 N.
- 2026-12-25 Decided: firm end stays -1.10; why: misread to -1.19 every draw still clears the halves by 0.023 mm.
- 2026-12-25 Decided: keep 331 in `CHECK_FORCES_N` beside 322.6, against the spec's "instead of"; why: `trigger_model_checks.py` line 118 asserts 331 in
  the pack, and a worker does not edit a test to pass. More is checked, nothing less. Proposal: the coordinator changes that literal, then 331 goes.
- 2026-12-25 Decided: 331 N stays in one bench-sheet line (sear on a bare pin, 1.4-1.7 kN); why: that figure was computed at 331 N.

## Next steps
None.
