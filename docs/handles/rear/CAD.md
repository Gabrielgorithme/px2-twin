# Sizes for the CAD task: bow piece, grip halves, wood tip, soft strip

Gabriel's yes: 2027-01-01 12:06 ("Yes smooth it and add the tpu layer"). Picture: `docs/cards/HANDLE-REAR-LOOK_final.png`. All numbers: simulated geometry, mm.
Target solids: `docs/handles/rear/step/` (frame B, handle down); woods in `C:/PX2work/scratch/handle_rear/shapes/final/`; drawn by `shapes.py keep halves bow smooth soft`. Compare the saved parts with these. Frame B to part axes: `data/cad_exports/2026-12-28_CAD-RESYNC-HANDLE/places.json`.
**Correct his existing sketches; no cuts or lumps on top.** HandleLeft, HandleRight, cheeks, HandleMiddle, middle plates, NutV2: untouched.

## HandleBowPiece (part axes: x out of the bow's face, y sideways, z up the face; 0 at the middle M6)
| Feature to correct | Now | New |
|---|---|---|
| `Sketch_Plate`, `Plate_T` | plate 10.0 thick at the ends (after HANDLE-LOOK-CAD) | same |
| Outer ends' outline (`Half_W`, `Sketch_PlateCorner`), at the face | half-width 20.3 as it looks today, low end 4.7 below the handle | y, z: top edge z 7.1 to y 19.35, then spline (20.7, 6.0) (21.4, 5.0) (22.0, 4.0) (22.55, 3.0) (23.02, 2.0) (23.34, 1.0) (23.45, 0), straight down to (23.45, -9.7), spline (23.22, -10.65) (22.8, -11.08) (22.0, -11.48) (21.2, -11.69) (20.0, -11.87) (18.4, -11.99), straight to the ears (9.2, -11.99) |
| Underside's slope | none | goes on at the handle's own: 0.2 down per mm out of the face (-12.0 at x 0, -14.0 at x 10) |
| `Corner_C` 2.5 at the ends | bevel | goes, the outline is round now |
| `Edge_C_Plate` | 1.0 | 1.0 x 45 round the outer rim of the ends |
| `Fillet_EarFoot` | R3 | R3, ends with the sloped underside |
| `Slot_C`, low side only | 0.5, filed | square, nothing filed |
Core between the ears, nose, pocket, pins, screw seats: as today. Gap to the riser at the top corner 0.33 (today 0.60). Cutters: 2 mm and 4 mm flat reach every face in today's three set-ups.

## HandleBoneLeft, HandleBoneRight (frame B; left = +y, right mirrored about y -0.05)
| Feature | Sizes |
|---|---|
| Body's upper outline at the rear, in the flat side's own plane (outer face half-width 9.2, as the side is today) | top edge follows the middle plate's underside, **seam 0.4**, 0.5 square to the edge from x -304 to -293.5. Points x, z: (-315.5, 4.56) (-312, 4.27) (-309, 3.55) (-306, 2.53) (-303.4, 1.32) (-301, 0.09) (-299, -1.12) (-297, -2.48) (-296, -2.97) (-294.4, -3.02) (-292, -2.96) (-288, -2.9) (-281, -2.9); hollow corner R2 |
| Rear edge | parallel to the bow's face, 0.5 in front of it: (-313.32, 4.5) to (-317.23, -4.6); top corner R1.5 |
| Foot | solid down to z -10.4 and back to x -321.8: closes the narrow pocket beside the pin's boss |
| Inner side | above z 0 from half-width 7.7 (HandleMiddle stands at 7.4); key's room as today plus 0.3 |
| Left only, lever's pocket rim and the front edge above it | 1.0 x 45 (the sharp edge a finger met); stops at the wood |
| Strip's seat, rear (x -315.5 to -303.4) | groove from half-width 7.7 to 8.6, 1.2 deep square to the edge, open to the inside. Cut from inside |
| Strip's seat, front (x -294.4 to -281.5) | same depth, half-width 7.6 to 9.2, open to the outside, covered by the wood. Cut from outside |
| Four round pockets | d 2.1, neck 1.6, centres (x, z) (-311.6, 2.2) (-309.13, 1.56) inside, (-290.5, -4.85) (-284.5, -4.85) outside; same depths as their groove. **2 mm flat cutter** |
| Other new edges | broken 0.2 to 0.3 by hand |
Between x -303.4 and -294.4 there is no groove: the key's lip stands inside and the skin is bare outside. Wall outside the rear groove is 0.55 thick and 1.2 high: last, light passes.
Floor corner of the rear groove and pockets may keep the cutter's radius up to 0.2; the strip is bevelled there.

## HandleWoodLeft, HandleWoodRight
The tip at the junction (z -3.47 to -7.6) goes on in its own skin from half-width 11.0 down to 9.2. Edge on the metal, x, z: (-291.96, -7.9) (-292.31, -7.3) (-292.8, -6.5) (-293.59, -5.5) (-294.48, -4.5) (-295.27, -3.7). Correct `Surface_Skin`'s boundary and the ledge sketch; +46 mm3 each.

## HandleSealLeft, HandleSealRight (new, printed, TPU)
One piece, printed lying on its side, flat face (half-width 7.75) on the bed; 42.5 mm3 each. Foot 0.5 high on the groove's floor, lip 0.4 thick leaning outwards, free tip **0.2 above the seam's upper side** (the squeeze; one dimension, `Squeeze`). Flat band 0.4 high where there is no groove, not squeezed. Four round bulbs d 2.0 on 1.5 necks snap into the pockets.
| TPU (stiffness assumed) | Extra closing push at the hand, hand calculation, about a factor 2 either way |
|---|---|
| 85A, 25 MPa | 4 N |
| 95A, 60 MPa | 9 N |
| 98A, 120 MPa | 18 N; with `Squeeze` 0.1: 9 N |
Out to replace: handle open, lift the lip and pull; the front bulbs come up through their necks behind the wood, which stays on.
The lock's knock goes key to metal, seam stays 0.4 open: the strip never carries it. A strip printed 0.1 too thick still closes (the lip folds, the band then just touches).
Assembly: the strip moves with its half.
