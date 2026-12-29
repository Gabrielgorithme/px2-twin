# OTHER-EDGES-CAD: the four soft edges are in his CAD

## Result (session 1, 2026-12-28)
Status: ready.
- **Saved in his files, 0 rebuild errors:** the carriage plates' front corner (two R3.0), the front spacer's notch (R2.5), the trigger's smooth front corner (R3.0) and its 0.5 bevel behind. 5 files changed, the other 256 keep their hash.
- **Against the solved shapes:** plates 0.002 mm, spacer 0.000 mm, trigger halves 0.014 mm at most (limit 0.02).
- **Whole bow:** no part moves, no clash changes, 0 errors in both configurations. The clash check ran on the rehearsal copy with the same edits; his real assemblies were opened and rebuilt in the configuration they open in, 0 errors, nothing moved.
- **One thing done differently from the study:** the trigger's bevels are two small features of their own, not two more edges in Chamfer4. Tried there, SolidWorks cut 22.6 mm3 out of the trigger instead of 1.8. Same cutter, same pass, no operation more.
- **Warnings, all older than this task:** two parts show an "Equations" warning until their first rebuild; `A. Slider-1` says "needs a rebuild" in Load.
- Picture, old against new: `docs/cad/OTHER-EDGES-CAD/old_new.png`.
Auditor first: `docs/cad/OTHER-EDGES-CAD/CHANGE_LOG.md`, "Why the bevels are not in Chamfer4", then `compare.json`.

## Numbers
All "simulated", read from the saved CAD. Files in `docs/cad/OTHER-EDGES-CAD/` unless named.
| Quantity | Value | Limit / target | Margin | Source file |
|---|---|---|---|---|
| Rebuild errors, 5 parts, A. Slider, PX2 | 0 | 0 | - | `real_runs.jsonl`, snapshot |
| Largest distance to the solved STEP: plates / spacer / trigger halves | 0.002 / 0.000 / 0.014 mm | 0.02 mm | 0.006 mm at the trigger's web edge | `compare.json` |
| Volume change, left plate / right plate | -0.397 / -0.396 mm3 | -0.40 | - | `real_runs.jsonl` |
| Volume change, spacer | +0.371 mm3 | +0.37 | - | same |
| Volume change, each trigger half | +11.31 mm3 | +11.23 | 0.08, from the web's edge set level at 17.0 | same |
| Parts moved / clashes changed by over 0.02 mm3 in PX2 (copy) | 0 / 0 | 0 | - | `data/cad_snapshots/2026-12-28_OTHER-EDGES-CAD.json` |

Strength and clearances are the study's, on these shapes: right plate u 0.845, plate to spacer 0.395 mm (`docs/handoffs/OTHER-EDGES.md`). Nothing was solved again.
Sketch quality, edit tests, patch audit, trees before and after: `CHANGE_LOG.md`.

## Decisions
- 2026-12-28 Decided: bevels as two swept cuts before Fillet7; alternative two edges in Chamfer4; why: Chamfer4 runs on through the trigger, and after Fillet7 the blade's edge is split and 0.07 higher.
- 2026-12-28 Decided: the trigger web's lower edge level at 17.0, end at 7.45; alternative its old decimals (16.995 to 17.011); why: round sizes he can edit, at most 0.014 mm away.
- 2026-12-28 Decided: the plate's rounds are sketch rounds that keep his sizes on the sharp corners.
- 2026-12-28 Decided: the assemblies are not saved; why: nothing in them moves.

## Next steps
For CAD-RESYNC-BOW: changed parts are `PlateSliderV3`, `PlateSliderV3_M`, `FrontSpacer`, `TriggerLeft`, `TriggerRight`. STEPs of the saved files are in `docs/cad/OTHER-EDGES-CAD/`. The twin still shows the old edges.
