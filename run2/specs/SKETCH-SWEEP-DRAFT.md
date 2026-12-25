# SKETCH-SWEEP-DRAFT: the feature clean-up tried out on copies, part by part

## Why
Gabriel 12-23 ~22:10: "the CAD is a lot of agglomerated features instead of correcting for earlier on". Tried on Winder, so it runs beside CAM-FLOW-CAD on this PC; CAD-SKETCH-SWEEP then replays the proven scripts on his files.

## Inputs to use, not re-derive
- SKETCH-INTENT: `patch_audit`, the fold recipe, `sketch_quality`, the edit test. `run2/specs/CAD-SKETCH-SWEEP.md` steps 1 to 3 (same rules). `docs/cad/sketch_method/scan_2026-12-23.json`; sketches added since 11-29 on older ones: Sear 12 on 3, SliderBody_OutPlateV2 7 on 8, TriggerRight 6 on 6, TriggerLeft 6 on 4, MidPlateV2 4 on 12, PlateSliderV3 4 on 5, HandleLeft 4 on 4, BoltGuide 4 on 1, HandleRight 3 on 10.
- **A "yes" row in `patch_audit` is a suspect, not a safe fold** (SKETCH-INTENT audit): `Boss_HubNotch_z42` folded into `Sketch_NeckWall` moved the shape 2.73 mm; its home was `Sketch1`. One fold at a time, in the home sketch the audit names, `shape_compare` after each, never in a batch. In an old sketch you fold into, name and round what you add; clean the rest only where it changes no geometry.

## Lock lines
`run2/lock/6_solidworks.md` "Correct the original, don't stack features" and "Sketches a person can edit" (12-23).

## Files
- Change: `docs/cad/SKETCH-SWEEP-DRAFT/` (one edit script per part and its read-back), copies in `sw_jobs/SKETCH-SWEEP-DRAFT/` on Winder. Never his files. Not the cams (CAM-FLOW-CAD), not the nut.

## Steps
1. `patch_audit` on copies of every part: the table (patches found, the sketch each belongs in, features before).
2. In the order above, one script per part: fold, same shape (volume, largest distance under 0.001 mm; a wanted rounding listed apart), derived parts and mates' faces kept, 0 rebuild errors in the copied assemblies, edit test. Commit after each part, so a stop loses nothing.
3. Handoff: parts ready to replay, parts better left alone and why.

## Done when
At least the sear, both trigger halves and the outer plate have a proven script, and every part is in the table.

## Size and budget
- Size: 5 agent-hours. Test budget: 10 min. Memory class: light. needs_sw: draft. Audit tier hint: full

## Out of scope; stop and park if
A part cannot keep its mates' faces: leave it, name it, go on with the next.
