# BAR-NECK: the cable bar's neck drawn as one clean shape, approved by Gabriel

## Result (session 2, 2027-01-02)
Status: ready. Gabriel said yes on `docs/cards/BAR-NECK_neck.png` ("Yes, put it in"); BAR-FLARE-CAD builds it. Shape and numbers are those of session 1.
- **Ledge and hollow are gone.** The mount's underside runs on as flat, R3.5, 42 degree ramp, R12, flat; the side outline and both edge breaks run through. Redrawn in the arms' own surfaces: nothing stuck on, filled or cut.
- **Cause:** the optimised underside sat up to 0.8 mm above the mount's own line just ahead of the joint.
- **Seam check** `tools/seam_check.py` (23 s a part, 62 s with the PC busy; run again in session 2, same answer): finds the 0.26 mm ledge at part x 25 in `Tensioner_final.step`, no ledge on the new bar. It still names 2 small kinks (20 degrees, 1.4 mm) where two bevels of his own mount meet, part x 17.9: on the old bar too, left as they are.
- **Nothing else moved:** 0.012 mm at most outside the neck. In it up to 0.79 mm, that is the ledge and hollow.
- **Corner with ringing u 0.837 / 0.808** on two meshes (was 0.852 / 0.843, limit here 0.87). Frequencies 3 % off: 0.914 / 0.909 (was 0.899 / 0.896), under yield, told here because it went up.
- **Plate:** gap 0.300 to 0.316 mm along the whole edge; two sizes of `Sketch13` change. Its edge u 0.59, as before.
- His CAD was not touched. Flare R10 x 3.5 until KNOB-ON-FLARE names it.
- Auditor first: `docs/cad/BAR-NECK/check.json`, `docs/tens_topo/judge.json` ring `neck` / `neck_fine`, `arms.json`.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Sharpest turn in lengthwise cuts, per 0.1 mm, old -> new | 39.7 -> 6.1 degrees | one tangent line | R1 breaks give 6 | computed | `docs/cad/BAR-NECK/check.json` |
| Moved: mount / neck / ahead of it | 0.010 / 0.787 / 0.012 mm | 0.05 outside the neck | ok | computed | same |
| Volume | 18 331 -> 18 379 mm3 (+0.13 g) | none | | computed | same |
| Dry fire 5050 N with ringing, worst corner | 0.837 / 0.808 | 0.87 (yield 460 MPa) | 0.84 | simulated, two meshes | `docs/tens_topo/judge.json` ring |
| Same, middle of the bar / round the knob | 0.794 on the coarse mesh, 0.707 fine / 0.786, 0.777 | as above | 0.79 | simulated, two meshes | same |
| Same, frequencies 3 % off | 0.914 / 0.909 | 1.0 | 0.91 | simulated, two meshes | same |
| Shots, 25 000 cycles, worst | 0.505 / 0.471 (was 0.575 / 0.642) | 0.85 | 0.51 | simulated, two meshes | same, shot |
| Gap bar to `MidPlateV2` and mirror | 0.300 to 0.316 mm | 0.3 even | ok | computed | `docs/cad/BAR-NECK/plate.json` |
| Gap over the cycle, `MidPlate2` left / right | 0.27 / 0.28 mm (was 0.27 / 0.31) | no touch | ok | simulated motion | `docs/tens_topo/whole/gaps.json` |
| Same, outer plates; handle halves | 0.29 / 0.34; 0.12 / 0.15 mm (was 0.31 / 0.36; 0.05 / 0.02) | no touch | ok | simulated motion | same |
| Risers, M3x8, cables | 0.35, 0.42, 0.53 mm | no touch | unchanged | simulated motion | same |
| Hidden from a cutter above and below; thinnest | 0 mm2; 2.25 mm | 0; as before | ok | computed | `docs/tens_topo/mill.json` |
| Plate's edge, 600 N latched | 199 / 198 MPa (was 198 / 199) | 0.85 x 338 MPa (fatigue, assumed) | 0.59 | simulated, two meshes | `docs/cad/BAR-NECK/plate.json` |
| Plate's edge, lever at the rear stop / carriage load | 33.1 / 5.1 MPa | same | 0.10 / 0.02 | simulated, one density | same |

`gaps.json` shows -0.17 mm to `MidPlateV2`: the twin still holds the old plate (CAD-RESYNC-FIT); the row above is from the STEP files.

## How to build it in SolidWorks
1. **Mount: no sketch changes.** `Sketch_Mount` (R3.5 at 20.7), `Cut_CornerPass` and `Chamfer1` already are the first part of the new line. `Joint_X` stays 21.8: there the underside is his R3.5 and the side his R8, and the new body begins with the same two surfaces.
2. **`Skin_Arms`:** the old body out, `docs/cad/BAR-NECK/Skin_Arms_neck.step` in at the same place in the tree, `Join_Arms` again. It has no holes, his own sketches after it cut them. Read the STEP once (`skin_in.py`). Replacing it was never tried: rehearse on copies.
3. Knob holes: `Flare_R`, `Flare_H` of `Sketch_KnobSeat` from KNOB-ON-FLARE.
4. **`Sketch13` of `SliderBody_MidPlateV2`:** `Bar_Ramp_A` 140.5 -> 138, `Bar_Crown_R` 4.5 -> 12. Kept: `Gap` 0.3, `Bar_Flat_H` 13.5, `Bar_Top_H` 17.9, `Bar_Round_R` 3.5, `Bar_Round_Y` 9.1. Rebuild the mirror. The plate's edge becomes R3.8, ramp, R11.7.
5. Check against `docs/tens_topo/result/Tensioner_neck.step` (0.05 mm), then `tools.seam_check` on the STEP exported from his part.

What stays fixed: ramp and R12 of the bar are in the arms' body, not sizes he can type.
Milling: along the underside R3.5 is an outside round and R12 a hollow one; the sides' tightest hollow round is R8.0, as on the mount today. Any stock ball end up to 12 mm cuts them with room. No toolpath made.

## Decisions
- 2027-01-02 Decided: change the two height surfaces and the outline, read out of the approved STEP; alternative drawing the arms again; why: a redraw today lands up to 0.17 mm off the approved shape.
- 2027-01-02 Decided: underside R12 after the ramp; why: it lands on the arm's flat without the hollow and leaves the plate one even edge.
- 2027-01-02 Decided: left outline ends at frame B x -218, right at -216.5; why: with both at -216.5 the left corner bends tighter, 0.95 with frequencies 3 % off.
- 2027-01-02 Decided: joint stays at 21.8 in his CAD; alternative his sketch through the whole neck; why: ahead of the joint the sides are no longer an extrusion, a sketch there would leave a new seam.
- 2027-01-02 Decided: no separate contact solve at 5050 N; why: the ringing model glues the knob on, and on the approved bar its plain 5050 N answer at the neck is within 3 to 5 % of the contact solve (348 against 358 MPa on top, 246 against 237 below; `judge.json` bridge).
- 2027-01-02 Decided: nothing registered in `manifest.d`; why: it feeds the twin's pictures, and this shape is not in the twin yet.

- 2027-01-02 Gabriel: yes to the new underside and to the middle plate's edge that follows it. The neck goes into his CAD in BAR-FLARE-CAD, not here: its spec step 4 holds the edit.

## Next steps
1. BAR-FLARE-CAD takes "How to build it in SolidWorks" above.
2. KNOB-ON-FLARE was not finished at this handover. If it names another flare: `python -m docs.tens_topo.whole.neck flare=<R>,<height>`, and the mount's corner once more (0.87 or under); `Skin_Arms_neck.step` doesn't change.
