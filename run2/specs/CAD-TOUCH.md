# CAD-TOUCH: small CAD touch-ups and the twin's colourful look

Gabriel 12-13, his words: "Small cad touchups :
 Iglicoating interferes with midplate
ClampSpace is black PLA
Cams and other 7075 components still have 6061.
Strings should have a string material and appearance
Colorful mode should be colorful for all components added (make neighbours components different colors)"

He asked for these edits on his CAD, so this task may save his files. Rules:
- Before the first edit, zip every file you will save to `C:/PX2work/_archive/cad_backup_2026-12-13_touch.zip`, check the zip
  opens, and record its sha256.
- Change only what is listed. Save each file once, at the end of its edits; list every saved file in the handoff.
- If an edit fails or does something unexpected, close without saving and say so.
- SolidWorks crashed twice on 12-13: keep sessions short.

## 1. IgliCoating vs MidPlate
The iglidur coating part(s) (`IgliCoating-*` in the assembly) interfere with the mid plate. Measure the interference
(SolidWorks interference detection: which instances, the volume, where). Fix it by the smallest change that keeps the
design intent: the coating's job is a low-friction sleeve, and the mid plate's slot or hole is a load path, so prefer
changing the coating (thickness, length, its mate) over the plate. Re-run interference detection: zero for those pairs.
Check what reads that geometry (carriage pins, slot clearances in the sims).

## 2. Materials and appearances
- The limb clamp spacers (`LimbClampSpacer`, `MirrorLimbClampSpacer`, his "ClampSpace"): black PLA, using the existing
  PLA material and black appearance of the other printed parts.
- Every part that is 7075-T6 by design (the cams, and the others; find them from the design lock, the FE studies'
  materials and the parts list) but is still 6061 in the CAD: set it to 7075-T6. List each part and its mass before and
  after.
- The strings and cables: a string material (Dyneema/UHMWPE, density and modulus from a sourced figure) and a string
  appearance.

## 2b. The limb against the TPU pad (Gabriel 12-13, added)
His words: "To add to the cad touchups : limb should be clipping the TPU instead of the limb retainer, same in the twin".
Today the limb overlaps (clips into) the limb retainer. It should press into the TPU pad instead, as the real soft pad
takes the limb, with the retainer clear of it. Measure the limb's overlap with the retainer and with the TPU in the CAD,
at rest and at full draw, and in the twin through the cycle. Fix the CAD by the smallest change (the limb's or the
pad's position or mate, or the retainer's pocket) so the limb meets the TPU and stays clear of the retainer. Then make
the twin show the same: no limb-retainer overlap at any sample, and the limb against or into the TPU. Report the
distances before and after. If this changes the limb's pivot or support point that the draw-force sims use, say so and
show what moves.

## 3. Twin side
- Re-read the CAD into the twin (`tools/cad_sync.py` and the steps it needs) so masses and materials follow. Report
  every mass, centre of mass or inertia that changes by more than 0.5 %, and say whether any simulation uses it (the shot
  dynamics uses the cams' inertia). Re-run any simulation whose input changed. If a result moves, show old vs new.
- **Colourful mode (in SolidWorks, not the twin).** His "Colorful mode" is listed with the CAD touch-ups, and the
  twin has no such mode (its multi-colour look, "engineering", is being removed at his request). So it is most likely
  a display state of his assembly. Look for a display state with per-part colours in the top assembly and
  sub-assemblies. In it, give every component a colour, including recently added ones, so that components that touch or
  sit next to each other differ (graph colouring over mates or interference proximity, with a fixed palette). The other
  display states stay unchanged. If no such display state exists, stop that item and ask with a short card.

Hand in `docs/handoffs/CAD-TOUCH.md`: a plain summary first, the table of edits and masses, then `## Decisions`.
