# Sizes for the CAD task: bow piece, grip halves, wood tip, soft strip

Gabriel's yes: 2027-01-01 12:06 ("Yes smooth it and add the tpu layer"), then "TPU layer of the handle should go all around to fill the visible gap". Pictures: `docs/cards/HANDLE-REAR-LOOK_final.png`, `_seam.png`. All numbers: simulated geometry, mm.
Target solids: `docs/handles/rear/step/` (frame B, handle down); woods in `C:/PX2work/scratch/handle_rear/shapes/final/`; drawn by `shapes.py keep halves bow smooth soft` and `gasket.py` (strips, STL in closed shape). Compare the saved parts with these. Frame B to part axes: `data/cad_exports/2026-12-28_CAD-RESYNC-HANDLE/places.json`.
**Correct his existing sketches; no cuts or lumps on top. New faces are drawn as single smooth surfaces (planes, one spline outline extruded, one surface per skin), never as a copy of a mesh or a chain of small faces.** HandleLeft, HandleRight, cheeks, HandleMiddle, middle plates, NutV2: untouched.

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
Core between the ears, nose, pocket, pins, screw seats: as today. Gap to the riser at the top corner 0.33 (today 0.60). Cutters: 2 mm and 4 mm flat reach every face in today's three set-ups, except the corner below.
**Added 2027-01-01 (Gabriel: "I think just a R2 fillet would be fine if no bolt head or moving part needs this surface"): `Fillet_LowFoot`, `LowFoot_R` 2.0, was 1.0,** in the low corner between the ends' underside and the ear's side, left and right. No screw head or moving part comes there. 3 mm ball end mill, from the side, reaching 14.3 down past the plate's end.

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

## HandleSeal (new, printed, TPU 98A from the shopping list)
**One unbroken piece**, open at the rear, laid on from above with the handle open; no joint. Fills the seam and ends flush with the lower handle's skin. Closed shape: `step/HandleSeal.stl`, 1034 mm3 as solid (simulated geometry).
| Place | Seam height | Shape |
|---|---|---|
| Rear edge of the grip halves, half-width 7.75 to 9.14, x -312.9 to -296 | 0.4 | sheet 0.33 on the handle; a 0.12 rib 1.2 in from the edge lifts the outer flap, whose tip stands `Squeeze` above the seam when free; tip 0.43 thick for 0.5 |
| Round wood and grip, 4.0 wide | 0.47 | same |
| Left, behind the lever and under the plate, to x -274.4 | 0.6 to 3.5 | foot 0.6, wall 0.4 thick leaning 0.8 outwards, tip `Squeeze` above; end follows the metal's edge |
| **Front lip**, one straight band from the left arm's skin (half-width 9.15) to the right plate's outer side (10.5) | 1.2, level: z -3.47 to -2.27 | front face at x -255.0, 0.3 behind where the metal's edge starts to round. Between the plates its top rises in one slope to HandleMiddle's underside (z 0 at x -264.3). Skin 0.5, hollow from below. Over the middle wood its underside follows the wood's slope down, so nothing stays open |
`Squeeze` 0.1 (98A). 95A or softer: up to 0.2. Closing push at the hand about 9 N, 16 N at the seam (hand calculation, 120 MPa assumed, factor 2 either way, friction left out).
Held by: four snap pegs d 2.0 in the milled pockets (rear); **two pegs, one per side**, d 2.1 x 2.5 long, in 2.0 mm holes drilled 2.8 deep by hand from above at x -258.5, half-width +6.6 and -7.4 (top z -3.47), hidden under the lip; a dab of flexible glue on each side's wood. Solid metal 1.0 all round and below both holes. Stress there 0.9 MPa at most in the knock; with a hole's factor 3, u 0.006 (simulated, one density; `docs/fe/handle_rear/pegs.json`). Glue only, no holes, also works, but then the strip is cut off to replace it.
Print underside down with supports; they touch hidden faces only.
The lock's stop and the knock stay metal on metal. No strip at the very rear between the halves: metal seats meet there and the links pass.

**As drawn in SolidWorks (2027-01-01):** hollow, 358 mm3, 0.44 g. Sheet 0.35, rib 0.10, lip 0.40 with 0.05 of air under it, front skin 0.5, front flap 0.30, rear tongues 0.30 with a rib 0.2 wide. Thinnest 0.30, narrowest link 1.5. `Squeeze` is one named size: 0 in configuration `InBow`, 0.1 in `Print`. The foremost pocket of each side (x -286.0) stays empty: the strip does not pass there, in the target neither.

## Upper woods redrawn: NOT ACCEPTED (Gabriel, 2027-01-01 15:10)
He rejected them at their zebra stripes. Today's upper woods stay in his files; HANDLE-SKIN designs the whole skin anew. What follows is the record of the old proposal.

## Separate item, needs its own yes: the upper wood's curved face (HandleCheekLeft, HandleCheekRight, today's CAD)
**Today:** under the crease, x -302 to -286, a hollow about 1 mm wide and 0.04 to 0.15 deep with a ridge above and below (exact STEP face, `waves_cheek.json`). Front to rear it is clean.
**New:** one smooth surface on the same edges (crease, metal, seam), so the strip and its squeeze stay. Target: `step/proposal/HandleCheek*.step`; picture, last row of `HANDLE-REAR-LOOK_final.png`. The hollow is 0.03 or less from x -298 to -286. What stays: 0.11 at x -300 and up to 0.05 in the last 3 mm at the rear, because there the edge itself bends (`cheek.json`). At most 0.32 mm of wood is added or taken anywhere (fit).
In SolidWorks: one boundary surface from the four edges with one or two calm guide lines in between, no section every few mm; check with zebra stripes. To lose the rest too, the metal strip beside it (HandleLeft, HandleRight) must be drawn as one surface together with the wood: its edge has the same bend at x -302.
The grip halves' own metal swells by about 0.05 up and down (estimate from the bend): leave.
