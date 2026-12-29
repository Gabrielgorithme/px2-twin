# CARRIAGE-TAPE-CAD: thicker carriage plates, tape on the two outer faces, room to slide

## Why
Gabriel, 12-29: "IF we only tape the outer sides, let's use the extra room to make the sliders thicker", if the plates don't twist onto both faces. The study and its second look say: with the screwed spacer they don't (under 1 N on the outer face, never on the inner one). He has seen the pictures of it. PTFE tape at about 20 euros: his yes the same morning. "No added friction on the carriage" (lock 4) holds.

## Inputs to use, not re-derive
- `docs/carriage_friction/TWIST_CHECK.md`: its table "Draw this", column **New** (not the 0.12 column), and its list "Measure on the copy". It wins over `TWIST.md` and `LINERS.md` where they differ
- `docs/carriage_friction/TWIST.md` (strength table, loads), `docs/handoffs/PLATE-ROUNDS-CAD.md` (how the 1.2 round is built), `docs/cad/CAR-W_design.md`
- `docs/cad/HANDLE-LOOK-CAD/` for saving PX2 with both cams read before and after

## Files
- Change in his CAD: `PlateSliderV3`, `PlateSliderV3_M`, `SliderSpacer`, `IgliCoating` (outer two shown, inner two out), the assemblies that hold them; `docs/cad/CARRIAGE-TAPE-CAD/`, change records with their lines in `classification.json` (twin side waits for CAD-RESYNC-BOW)
- Also: shopping list rows for the tape and the old liner, bench sheet steps 9 and 11 plus the blue test of TWIST.md, the carriage plates' and liner's lines in the machining notes
- Must not change: every other file (hashes before and after), `NutV2`, the closer bushing and its dowel, the body plates, the string window, hook seat and tooth, the full width 6.10, his visible edges

## Steps
1. On a copy: lane 1.90 to 2.25, all on the inner face, by correcting the original sketch or feature, never by stacking one; right plate's round 1.2 to 1.0; spacer 7.80 to 8.00. Liner 0.30 thick on the outer plates' inner faces, material name PTFE glass-cloth tape, the loose front chip gone, slots 0.5 wider all round so that no pin meets an edge of the tape. Display names may change, names other files point to may not.
2. Measure everything in "Measure on the copy". The closer bushing's flange must sit on `MidPlateV2`'s inner face and stay there when the spacer grows: if its mate carries it with the plate, correct that mate. Say what a 0.05 error leaves for each gap.
3. One solve of each plate from the final CAD shape at the design load: right plate about 0.78, left plate (inside only was never solved) under 0.85.
4. The spacer screw stays as it is. Put the study's reason in the record: a small lift at the edge is harmless, checked at 1.3 times the load.
5. On his files with a backup, saved one by one, 0 errors, cams in place. Then "SolidWorks free" to COORDINATOR, one small picture old against new, records, handoff with a line for CAD-RESYNC-BOW: lane thickness, `plate_y_band`, `sliders_edge_y_B`, liner checks in `drift.py`.

## Done when
Saved with 0 errors, the gaps table and both solves are in the handoff, the bench step says how to cut the spacer last, to the measured body with its tape on, for 0.20 total side play.

## Size and budget
- Size: 3 agent-hours. Test budget: 10 min. Memory class: medium. needs_sw: edit. Audit tier hint: full

## Out of scope; stop and park if
The closer no longer closes the nut surely; the cord comes nearer to the window's post than today; a gap goes under 0.10 without a cheap cure; a plate is over 0.85.
