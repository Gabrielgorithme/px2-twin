# Sizes for the CAD task: the handle's clean skin

Gabriel's yes: 2027-01-01 16:32, "Yes, put it in", after turning it in 3D. Picture: `docs/cards/HANDLE-SKIN_clean.png`. All numbers: simulated geometry, mm. **In his CAD since 2027-01-01, way A** (`docs/cad/HANDLE-SKIN-CAD/CHANGE_LOG.md`); corrected below where SolidWorks asked for something else.
Made on the parts as saved on 1 January (SHA-256 starts): `HandleBowPiece` 0957e954, `HandleCheekLeft` ac741ffa, `HandleCheekRight` 060bbab6, `HandleLeft` 703f15c1, `HandleRight` fb6bd3f0. If one differs, compare shapes first.

## The one surface
`master.json`: one patch, 7 x 5 control heights, over a plane tilted 57 degrees. Where it meets the flat side (half-width plane y 23.5, that is 23.55 from the handle's middle at y -0.05) it makes the crease; a soft turn, 0.8 to each side, runs all along it. Left and right are mirrors about y -0.05.
| File | What | Axes |
|---|---|---|
| `cad/Tool_<part>.step` | solid: everything to take away outside the skin | the part's own, drops in at the origin |
| `cad/Sheet_<part>.step` | the same skin as a sheet, two faces: turn and master | same |
| `step/<part>.step` | target solids | frame B, handle down |
`<part>` is `HandleStock`, `HandleCheekLeft`, `HandleCheekRight`, `HandleBowPiece` (its +y end; the other is its mirror).

## Trap: the metal strip is not in HandleLeft or HandleRight
Both are made from **`HandleStock`**; HandleRight is its mirror. The strip's waves come from `HandleStock`'s loft `Cut_RearFlow` (ten level sketches). Change it there, once; both sides follow. So a sixth file changes: put it in the backup check and in the list of saved files. HandleStock's axes: x = half-width y - 10.5, y = -255.887 - (frame B x), z = frame B z - 23.0.

## Which way to hold the surface, in this order
- **A. Tool solid**: bring `Tool_<part>.step` into the part as a body, subtract it (Combine). **Used.** One bare solid, else SolidWorks opens it as an assembly. Exact. Fixed shape: no sizes inside it, everything round it keeps its named sizes.
- **B. Sheet**: same, with "Cut With Surface". The sheet stops at the crease, flush with the flat side; if that refuses, use A.
- **C. Drawn in SolidWorks, editable**: seven lines **along** the handle, each one style spline of degree 6 with 7 points, and a surface lofted across them. Points: `lines.json`, "seven lines along the handle". Off the master by 0.012 mm and 0.3 deg if the loft ends freely, 0.043 mm and 4.0 deg if it ends straight (calculated; which one SolidWorks does is not known). Extend nothing, measure, look at the stripes. Then the crease as a face fillet, curvature-continuous, chord width 1.55 to 1.59 along its length.
  This replaces the sections **across** the handle: nine of those still miss by 0.17 mm and 1.7 deg.
To change the skin later (A, B): edit `master.json`, run `cad.py <part> OUT`, replace the imported body; the features after it stay.

## HandleStock (metal strip, both sides)
| Feature | Now | New |
|---|---|---|
| `Cut_RearFlow`, `Sketch_Rear0` to `Sketch_Rear7_8`, and the `Plane_Joint_*` nothing else uses | loft through ten levels, the waves | goes. `Cut_Roll` uses the planes 1 to 5: those stay |
| `Cut_Skin` (new, same place in the tree, before `Cut_Pocket`) | | the tool taken off the plain block |
| `Cut_Roll` | | stays as it is. The skin meets it at x -268 (frame B), bottom edge: no ledge, a turn of about 6 deg on a line 1.5 tall. Today's metal turns 5 to 10 deg at the same place |
| `Round_StepEdge` (new) | sharp edge, hidden under the wood | R2.7 on the pocket step's outer edge: centre at x 6.8, z -14.6, from the rear face to y 42.1 (frame B: half-width 17.3, z 8.4, to x -298). Ball R2.5 |
Pocket, holes, top round, nose: not touched.

## HandleCheekLeft, HandleCheekRight (upper woods)
| Feature | Now | New |
|---|---|---|
| `Cut_Flow`, its 11 `Sketch_Level*` and their planes | loft through eleven levels, the ripples | goes |
| `Cheek_T@Boss_Cheek` | 6.3 left, 6.4 right | **6.4 both** (the left stood 0.1 inside the flat side) |
| `Cut_Skin` (new, in its place) | | the tool |
| `Cut_StepRear` (new; was planned as a fill, `Cove_Step`) | sharp inside corner under `Cut_Step` | the step's rear part cut by itself, its corner R2.7, to sit on the metal's round: centre y 17.4, z 11.4, from the rear edge to x 1.0 (frame B x -299), 1 shorter than the metal's |
Outline, step (8.7 up, 2.9 deep, R2.2 in front), rear edge (0.11 off the bow piece): as today.
Least wood over the metal's round: 1.40 (today 1.33). Wood on the flat side 3.5 (today 3.4).

## HandleBowPiece (lower ends; x out of the bow's face, y sideways, z up the face)
| Feature | Now | New |
|---|---|---|
| `Half_W` in `Sketch_EndFace`, `Sketch_EndBack` | 23.45 | **23.55** |
| `LowRound` in both (`LowRound_Z`, `LowStart_Y`, `LowBulge`) | 2.3, 17, 0.55 | goes: the side runs straight down to the low line |
| `Low_Z` in both | 12.0 and 14.0 | **18.0 and 18.0**, below the skin; the skin makes the underside. The equation on `Low_Z@Sketch_EndBack` goes, the other eight stay. `Half_W@Boss_Plate` can't go down to 9.1 any more (foot round fails; 9.15 works) |
| `TopStart_Y`, `TopAim_Z`, `TopBulge` | 19.4, 5.1, 0.3 | same |
| `Boss_Ends` | joined to the plate | **own body first** (Merge off): the tool would cut the ears too |
| `Cut_Skin` (new) | | the tool, on that body only; it carries a strip of the flat side, 2 high, or the bevel fails |
| `Mirror_Ends`, then join | | as today, then one body |
| `Edge_C_Plate` 1.0 x 45, `Fillet_LowFoot` R2.0 | | made again, same sizes, on the new edges |
Gap to the risers 0.32 (today 0.33). Screw pockets, ears, nose: not touched.

## Tried outside SolidWorks (`cad.py`)
Each part drawn from the sizes above and cut with its tool, against its target solid:
| Part | Result |
|---|---|
| Upper woods | within 0.04 on the skin; 0.07 at one hidden corner of the step (x -281.5) |
| Metal strip | one clean piece, 627.96 mm3, same as the target. The first tool was too short underneath and left a chip; this one reaches through |
| Bow piece's end | slivers 0.04 thick at most (volume over area); bevel and foot round not drawn here, the program refused the bevel |
Target solid, one known fault: a step of up to 0.04 on `HandleLeft/Right` near x -269.7, z -1.5, where the skin meets `Cut_Roll`. Tool and `Cut_Roll` together are right there.

## Milling
Same set-ups as today. Tightest hollow in the skin R24, so any ball end mill he has fits; the larger, the smoother. Leave 0.5 on the wood, glue it in, take wood and metal down together, by hand or in one pass. Hidden round R2.7: ball R2.5. Bow piece's foot R2: 3 mm ball, as in `MACHINING_NOTES.md`.

## Check after
Target solids within 0.05 (metal), 0.1 (wood). Stripes on the bow with his views and the worst spot: under the crease, x -304 to -284. Then x -268 at the joint, where skin and `Cut_Roll` meet.
