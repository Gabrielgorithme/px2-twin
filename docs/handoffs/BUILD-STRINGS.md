# BUILD-STRINGS: one sheet to wind, twist, bed, serve and check the string and cables

## Result (session 1, 2026-12-23)
Status: ready. Docs only; no design number changed. Nothing is measured.
- `docs/strings/BUILD_STRINGS.md` takes him from cord to bow. Pointers: shopping list assembly notes, and new bench test 12 (bolt speed, one number to write in).
- String 10 strands, 11 turns, 553.3 mm pin to pin (0 to +2 aim). Cables 14 strands, 3 turns, 178.7 mm on Ø12 pins (0 to +2). Computed on assumed cord diameters.
- Bedding: 10 slow pulls to 650 N (string) and 1400 N (each cable), the simulated peaks of a normal shot. The eyes hold 4.8 and 3.4 times that (assumed strength).
- New numbers: mm per turn of twist (0.37 string, 0.5 cable, ±20 %), and what 1 mm of length does in the bow. Best check of the lengths: 256.0 mm axle to axle, uncocked; 1 mm longer cables open it by 2.4 mm (simulated).
- Auditor, check first: the pin-to-pin lengths and the twist formula (`_log/BUILD-STRINGS.md`), and the rig in section 3 of the sheet.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Bedding pull, string | 650 N | 3091 N at the post eye | 4.8 | load simulated, strength assumed | DRAW-STRETCH/README.md, STR-SIZE.md |
| Bedding pull, cable | 1400 N | 4777 N at the knob eye | 3.4 | same | same |
| Cable, dry fire (quoted) | 3481 N | 7200 N / 4777 N | u 0.48 / factor 1.37 | same | dryfire/rejudge/table.md, STR-SIZE.md |
| Cables 1 mm short, limb strain | 0.760 % (0.737 nominal) | 0.77 % | u 0.99 | simulated, E 35, fixed-length strings | _log/BUILD-STRINGS.md |
| Served centre diameter | 2.67 mm | 2.85 mm | 0.02 mm left at the nut at 2.85 | assumed diameters | established/STR-MODEL-CAD.md |
| 190 gr speed, best estimate | 43.8 m/s (41.9-45.4) | 42.3 (11 J) | +1.5 m/s | simulated less assumed losses, E 35 | data/twin/bolt_best_estimate.json |

## Decisions
- 2026-12-23 Decided: bed at the shot load (650 / 1400 N, 10 pulls); alternative STR-SIZE's 300 / 600 N for 30 min; why: below the shot load the shots finish the job (CORD_STIFFNESS section 3).
- 2026-12-23 Decided: aim 0 to +2 mm on the whole string; STR-SIZE's 0 to +2 per half stays the usable limit; why: inside 8 to 15 turns, twist can only take out about 1.7 mm.
- 2026-12-23 Decided: a long cable is taken up on the Tensioner, not by twist; why: 3 turns is already the low end, and 5 is past BCY's range.
- 2026-12-23 Decided: served centre at most 2.85 mm, not STR-SIZE's 2.9; why: STR-MODEL-CAD leaves 0.02 mm beside the nut at 2.85.
- 2026-12-23 Decided: knots under an eye serving, at most one loose end under the string's end serving; alternative both; why: 12 strands served reach 3.10 mm in a 3.0 groove. How well a knot holds is assumed; the bedding pull tests it.
- 2026-12-23 Decided: DRAW-STRETCH's cable 0.59 mm shorter is not used; why: it is a tuning option, not today's design.

## Next steps
None. For the coordinator: against STR-SIZE's stricter eye strength, the 3481 N dry-fire load leaves a factor of 1.37, under that task's own 1.5 target (set at 1866 N); 1.5 is an agent's guideline, not his limit. Not re-judged here, as the spec says.
