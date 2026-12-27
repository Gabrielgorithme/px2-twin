# GUIDE-PAD: the carriage's front pads clear the bolt guide by 0.5 mm

## Result (session 1, 2026-12-27)
Status: ready.
- **Saved in his CAD, `2x1 Oblong Slider` only** (two pieces): the flange is 4.8 mm high instead of 6.0 and 7.8 long instead of 7.1, an even 0.35 mm rim round the slot body. Corrected in its original sketch, no feature added, 0 errors in the part and PX2 (`Preload`), 0 mate errors in A. Slider.
- **Front pads to guide, whole travel: 0.50 mm** (before: 0.09 mm overlap at the rear stop); 0.40 with the pads 0.1 mm up in their slots. SolidWorks reads 0.520 where A. Slider is saved.
- **The flange still holds the pad, with less rim:** 0.30 mm over the slot's edge instead of 0.90, area 2.74 mm2 instead of 5.33. At an assumed 50 N sideways: 18 MPa (29 with the slot's edges broken by 0.1); W300 takes 60.
- **The closer pads are now the nearest: 0.33 mm** under the guide's rear end, 0.28 with 0.05 mm of play. No contact; not changed (spec: this pad only).
- **The run now checks it:** `tests/test_twin_cushions.py` runs `tools/pad_room.py` on every mesh set the twin draws and fails under 0.30 mm. It sees his CAD only after a resync; `PLATE-CAD/check.py --cad` does the same on a fresh CAD read.
- **Found, not fixed: PX2 has the four rear-pin pads turned end for end again** (CAD-GAB2's fault): their long end meets the slot's end 2.0 mm early at the rear stop. The 12-25 mesh set still had them right.

Check first: `tools/pad_room.py` (`pad`, `gaps`), `docs/cad/GUIDE-PAD/CHANGE_LOG.md`.

## Numbers
| Quantity | Before | Now | Limit | Label | Source (`docs/cad/GUIDE-PAD/`) |
|---|---|---|---|---|---|
| Front pads to guide, whole travel (least at the rear stop) | -0.09 mm | **0.50** | 0.30 | simulated on his CAD's triangles, nominal | `room_before.json`, `room_after.json` |
| same, pads 0.05 / 0.1 mm up | -0.14 / -0.19 | 0.45 / 0.40 | 0.30 | same | `poses.json` |
| Latched; rear pin x -179.4; mid-travel; stowed | -0.08; -0.08; 0.18; over 2 | 0.51; 0.51; 0.77; over 2 | 0.30 | same | `poses.json` |
| Front pads to guide, A. Slider as saved | 0.061 mm3 overlap | 0.520 mm | 0.30 | measured in CAD | `CHANGE_LOG.md`, GUIDE-LUG |
| Closer pads to guide, nominal; 0.05; 0.1 mm up | 0.33; 0.28; 0.23 | same | 0.30 nominal; 0.2 (guideline, rule 19) | simulated | `poses.json` |
| Front pads to FrontLock | 1.62 | over 2 | 0.2 (guideline) | simulated | `room_*.json` |
| Flange on the plate, outside the 4.2 mm slot; slot edges broken 0.1 | 5.33; 4.48 mm2 | 2.74; 1.72 | - | geometry, by hand from the outlines | here |
| Pressure at 50 N sideways, same two cases | 9.4; 11 MPa | 18; 29 | 60 (W300, as SLIDE-CHK) | hand, load assumed | here |
| Flat mill check, tool along the bore | not run | 0 FAIL | 0 | CAD | `CHANGE_LOG.md` |

`room_*.json` list all ten pads against every part, 1 mm / 1 deg steps. How to read the values near 0 or below:
- By design: each pad's own pin, its spacer, the plate and liner it runs in.
- Not real: the closer pads against NutV2 (-0.42). The check leaves the nut at its stowed angle and it turns; CLOSER-CLEAR-CAD has that margin.
- Real drawing fault: the rear pads against MidPlateV2 (-2.0) and OutPlateV2 (-1.0, cut off by the pad's thickness), the turned pads above.

The guide sinks another 0.008 mm when PX2 is rebuilt (PLATE-CAD): inside the rounding.
`sketch_quality`, `edit_test`, `patch_audit`, tree before and after: `CHANGE_LOG.md`.

## Decisions
- 2026-12-27 Decided: an even rim, R2.4 ends on the body's own centres; alternatives: the 6.0 circle cut flat at the top only (more rim below, but it can go in upside down and rub), a 4.8 circle (almost no rim over the slot); why: it cannot be fitted wrong and one named dimension sets it.
- 2026-12-27 Decided: 4.8 high, not 4.9; why: 0.40 mm is left after 0.1 mm of play, as the spec asks.
- 2026-12-27 Decided: the closer pads stay; why: 0.33 meets 0.30 as drawn, nothing touches with play, and their collar was sized for the latch margin (CLOSER-CLEAR-CAD).
- 2026-12-27 Decided: CUSHION-ONE-OP's room check made reusable (`tools/pad_room.py`, pads read from the CAD), hung on the existing slider test and on PLATE-CAD's check; why: the older checks are scripts nobody reruns.
- 2026-12-27 Decided: rehearsed on a copy in this PC's SolidWorks, called directly; why: as PLATE-CAD and GUIDE-LUG (lock 12-26).

## Next steps
For the coordinator: `python -m tools.cad_sync accept "2x1 Oblong Slider" --by GUIDE-PAD` (after PLATE-CAD's and GUIDE-LUG's). Not run here.
Before the next resync: turn the four rear-pin pads back in PX2 (CAD-GAB2's fix), or the twin takes them over turned.
`PLATE-CAD/check.py --cad` was compiled, not run (it needs that task's STEP files); the function it calls is the one used here.
Picture: `docs/cad/GUIDE-PAD/old_new.png`.
