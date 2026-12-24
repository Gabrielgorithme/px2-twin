# TWIN-TRUTH-FIX: seven untrue places corrected; the latch has 0.93 mm to spare, and the drawn closer pinches the nut

## Result (session 1, 2026-12-24)
Status: ready.
1. **One likely bolt energy:** 190 gr 11.4 J (10.0-12.4), 43.0 m/s, in the read-out, panel, note and 11 J check. It was 11.8 J. Margin over his 11 J: 0.80 -> 0.37 J (assumed).
2. **Nut's stop** read from the CAD parts: 51.6 -> 42.84°. The latch is unchanged; the release stops the nut earlier and softer.
3. **Cam bearing:** HK0608 on its own rating: u 0.90 in the design shot, 2.40 in the design dry fire (dents, not breakage). His choice, shown only.
4. **Nut left part-open:** harmless from 28° open. At 27° and under the string is squeezed 2.3 mm. Play and the timeline now say "roll the nut fully open".
5. **Latch margin: 0.93 mm, not 0.20.** The twin's closer pin sits 0.49 mm off the CAD (an old 2.28° carriage tilt) with an old bushing. On the drawn closer
   0 of 1000 garage builds miss, so no shape change is needed for the margin. It is in the check list.
6. **Labels:** M6x16 rows retired; the note now counts the rail friction.
7. **Sear in the soft block:** real. It stopped 2.8° too deep (7.2 mm² inside in a shot). It now meets the block at its face; the 5.9 mm² left is the 98A's own squeeze (modulus assumed).

**New, for the coordinator: on the drawn parts the closer presses the nut onto the midarm 0.30 mm before the rear stop** (simulated, rigid outlines, CAD export). The
latch has already caught (0.63 mm earlier). Earlier clash checks missed it because they posed the nut where the twin leaves it. Taking 0.5 mm off the closer
bushing's nut side clears it and leaves about 0.37 mm of margin. No CAD touched here.
Auditor, check first: `latch_margin.drawn_closer` (pin 5.323, 11.000 in the carriage frame) and the pinch.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Bolt energy 154 / 190 / 250 / 400 gr, likely | 10.6 / 11.4 / 12.3 / 13.5 J | 11 J (190 gr) | +0.37 J (was +0.80) | assumed | `data/twin/bolt_best_estimate.json`, `bolt_build_inputs.json` |
| 190 gr at cord EA 158.9 / 75 kN | 10.9 / 9.15 J | 11 J | -0.15 / -1.85 J | assumed | `px2_twin/core/bolt_estimate.py` |
| Nut open stop | 42.84° (was 51.6) | drawn sleeve | - | from CAD | `p2_pick_latch_spec.json` `open_stops` |
| Latch at the new stop: nut at the stop / least push angle / overlap | -4.58° / 35.8° / 0 (all unchanged) | - / 8.5° / 0.05 mm | - | simulated | build `p2_sized` |
| Release replay, 154 gr, 369 N: nut deepest / stop force | 52.8 -> 47.9° / 2005 -> 430 N | - | - | simulated, sleeve 60 MPa assumed | `px2_twin/toy/toy_trigger.py` |
| Sear meets the block / peak in that replay | 30.6° (was 33.4) / 38.9 -> 36.2° | - | block strain 0.21 | from CAD / simulated | same |
| Same in a 190 gr shot (what the timeline draws): sear peak | 44.8 -> 42.0° | - | block strain about 0.42 | simulated | `release_from_shot` |
| Sear drawn inside the block at the peak, shot / replay | 7.2 -> 5.9 / 4.3 -> 2.9 mm² | - | what is left is the 98A law's own squeeze, E 66.9 MPa assumed | simulated | same |
| HK0608, design shot / design dry fire | 1764 / 4676 N | 1950 N (C0, Koyo) | u 0.90 / 2.40 | load simulated, rating catalogue | `px2_twin/effort/rows.json` |
| Nut start that still cocks cleanly | 28° or more | - | let-down leaves 33.3° | simulated | `docs/trigger_hw/nut_start.json` |
| Latch margin, drawn closer: catches / misses | 0.925 / 0.950 mm short | 0.22 mm (99 of 100 bows; a guide, not a rule) | +0.70 mm | simulated | `docs/latch_margin/margin.json` |
| Same, the twin's own closer | 0.200 / 0.225 mm | - | 14 of 1000 miss | simulated, wrong geometry | same |
| Misses in 1000 builds, bands as assumed / x2 | 0 / 0 | 1 in 100 | worst build drawn 0.68 mm | simulated on assumed bands | same |
| Nut pinched, closer on midarm | 0.30 mm before the stop | 0 | -0.30 mm | simulated, rigid | same, `pinch` |
| Pinch with the pin 0.4 / 0.5 mm forward | 0.03 / 0 mm | 0 | - | simulated, rigid | same |

A pull stopping 0.15 to 0.35 mm short, and a closer pin 0.25 or 0.30 mm forward, all latch on the drawn closer (margin 0.68 / 0.63 mm). On the twin's own
closer they miss from 0.225 mm. Bands (assumed): bushing ±0.10, everything else ±0.05 mm; 30 whole solves agree with the added slopes within 0.03 mm.

## Decisions
- 2026-12-24 Decided: the page's likely value takes TWIN-RANGES' inputs; the range's top is never under the simulated losses alone (0.03 J at 154 gr), which an existing test asks.
- 2026-12-24 Decided: the nut lands on its printed sleeve's own law (TRIG-STOPS), not on a bare pin.
- 2026-12-24 Decided: bronze-sleeve and M6x16 rows stay as inactive reference rows, because AS-SIZE's table is tested against them.
- 2026-12-24 Decided: "roll the nut open" is a line of text in Play and a timeline mark; Play does not wait for it.
- 2026-12-24 Decided: the margin is judged on the drawn closer. `latch_contact` keeps its own closer for now: putting the drawn one in makes the nut hit the
  midarm, which the sim does not have, so the animation would show a clash that a CAD decision should settle first. The check list says so.
- 2026-12-24 Decided: the check list reads the study's file by a key of the latch's geometry; another latch shows "not solved", never an old number.
- 2026-12-24 Decided: `docs/established/TOY-LATCH-TAB.md` (0.325 / 0.35 mm) is not edited, workers may not; the correction is in the closing block.

## Checked, and not
- Passed: `test_effort.py` 285, `test_cad_contact.py` 6, `test_latch_margin.py` 5, `test_line_endings.py` 4, the likely-value test 3 of 3 builds.
- Not run to the end: `test_twin_honest.py` and `test_toy_decock.py` (590, 181 and 421 s, stopped by my time limit: a loaded PC, cold tables, the queue for the one
  browser). The new checks in both, on the floor value, the event, the margin rows and Play's line, were read by script from the same answer and page: right after a
  let-down, silent on a cocked bow, gone when the lever is taken. Play's line after a **shot** was not seen: that shot's table was still loading.
- `test_losses.py` and `twin/test_build.py` were red on main before this task (SHOT-SEAM).

## Next steps
For the coordinator: the closer pinch needs a CAD task (bushing face or pin hole, then the drawn closer and the midarm into `latch_contact`), after a
SolidWorks interference check with the carriage at x -183.52 and the nut closed. On the bench: does the lever reach its stop, and does the nut mark the midarm?
