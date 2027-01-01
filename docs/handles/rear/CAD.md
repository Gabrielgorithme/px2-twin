# Sizes for the CAD task: bow piece, grip halves, wood tip, soft strip

Gabriel's yes: 2027-01-01 12:06 ("Yes smooth it and add the tpu layer"), then "TPU layer of the handle should go all around to fill the visible gap". Pictures: `docs/cards/HANDLE-REAR-LOOK_final.png`, `_seam.png`. All numbers: simulated geometry, mm.
Target solids: `docs/handles/rear/step/` (frame B, handle down); woods in `C:/PX2work/scratch/handle_rear/shapes/final/`; drawn by `shapes.py keep halves bow smooth soft` and `gasket.py` (strips, STL in closed shape). Compare the saved parts with these. Frame B to part axes: `data/cad_exports/2026-12-28_CAD-RESYNC-HANDLE/places.json`.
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
| Body's upper outline at the rear, in the flat side's own plane (outer face half-width 9.2, as the side is today) | top edge follows the middle plate's underside, **seam 0.4**, 0.5 square to the edge from x -304 to -293.5 (a flat cut from either side). Points x, z: (-315.5, 4.56) (-312, 4.27) (-309, 3.55) (-306, 2.53) (-303.4, 1.32) (-301, 0.09) (-299, -1.12) (-297, -2.48) (-296, -2.97) (-294.4, -3.02) (-292, -2.96) (-288, -2.9) (-283, -2.9); hollow corner R2 |
| Rear edge | parallel to the bow's face, 0.5 in front of it: (-313.32, 4.5) to (-317.23, -4.6); top corner R1.5 |
| Foot | solid down to z -10.95 and back to x -321.8, joins the metal there: closes the narrow pocket beside the pin's boss. Stay above the hook slot's roof (z -11.46 at x -318) |
| Front end | x -283.0, hidden behind the wood |
| Inner side | above z 0 from half-width 7.7 (HandleMiddle stands at 7.4) |
| **Key's first slot (`Sketch_KeySlots`)** | **cut to half-width 7.25 with the same four flanks and R2 corners: one plane from the lip through the new metal.** The key ends at 7.0. A step of 0.03 there gave 2970 MPa (simulated) |
| Left only, lever's pocket rim and the front edge above it | 1.0 x 45 (the sharp edge a finger met); stops at the wood, and in front at z -9.6, on the plain edge |
| Pockets for the strip's pegs | d 2.1, middle 1.4 under the top edge, neck 1.7. x -311.2 and -307.6: half-width 7.6 to 8.6, cut from inside. x -292.3 and -286.0: 7.6 to 9.2, cut from outside, hidden by the wood. **2 mm flat cutter** |
| Other new edges | broken 0.2 to 0.3 by hand |

## HandleWoodLeft, HandleWoodRight
The tip at the junction (z -3.47 to -7.6) goes on in its own skin from half-width 11.0 down to 9.2. Edge on the metal, x, z: (-291.96, -7.9) (-292.31, -7.3) (-292.8, -6.5) (-293.59, -5.5) (-294.48, -4.5) (-295.27, -3.7). Correct `Surface_Skin`'s boundary and the ledge sketch; +46 mm3 each.

## HandleSealLeft, HandleSealRight (new, printed, TPU 98A from the shopping list)
One unbroken piece per side, top face flat on the bed, everything else stands up from it. Fills the seam and ends flush with the lower handle's skin. Closed shape: `step/HandleSeal*.stl`, 349 and 377 mm3 (as solid). Path: rear edge of the grip half (half-width 7.75 to 9.14, x -312.9 to -296), round the wood and the grip at 4.0 wide, left along the ledge at x -274 and the metal behind the lever, under the side plates to x -252, and across in front under HandleMiddle (x -269.4 to -265.4). The two pieces meet at half-width 4.1 left, where the metal half meets the middle wood.
| Place | Seam height | Shape inside |
|---|---|---|
| Rear edge, sides | 0.4 to 0.5 | sheet 0.33 thick, lies on the handle; a 0.12 rib 1.2 in from the edge lifts the outer flap, whose tip stands `Squeeze` above the seam when free; tip 0.43 thick for 0.5 |
| Behind the lever, under the side plates | 0.6 to 2.5 | foot 0.6, wall 0.4 thick leaning 0.8 outwards, tip `Squeeze` above |
| Front, under HandleMiddle | 3.7 | same wall, one at the front face |
`Squeeze` 0.1 (98A). 95A or softer: up to 0.2. Closing push at the hand about 10 N, 17 N at the seam (hand calculation, 120 MPa assumed, factor 2 either way, friction left out).
Pegs: four snap pegs d 2.0 in the pockets above; the others d 2.1 x 2.5 long in **2.0 mm holes drilled 2.8 deep by hand from above, through a printed template** (no milling set-up). Centres x, y, top z: (-294.1, -6.9, -3.02) (-286.0, 17.5, -3.47) (-277.2, 19.2, -3.47) (-277.2, 8.3, -5.5) (-269.0, 6.5, -4.52) (-268.1, -1.7, -3.73) (-269.3, -10.2, -4.55) (-268.6, -19.0, -3.47) (-274.8, -19.4, -3.47) (-283.7, -18.3, -3.47) (-257.0, 6.6, -3.46) (-257.0, -7.4, -3.46) (-289.5, 13.5, -3.47). Each has solid material 0.6 round it. The holes are not in the strength solves. Leave out -294.1, -6.9 (in the sloping part, the snap peg beside it holds).
Out to replace: handle open, pull the pegs. The lock's stop and the knock stay metal on metal. A strip 0.1 too thick still closes: the flaps bend, nothing solid is squeezed.
No strip at the very rear between the halves: metal seats meet there and the links pass.
