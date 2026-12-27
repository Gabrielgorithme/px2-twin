# The two grip halves, designed around the cutter (plan 1 of 2)

HandleBoneRight, HandleBoneLeft, their four walnut pieces and the middle wood. Picture: `setups.png`. **Nothing is in the CAD, nothing is cut.** |y| is the distance from the bow's middle: inside face 4.2, plate face 9.2. x to the front, z up, from the parts' origin. The outside look stays as Gabriel chose it.

| | As drawn | **This design** |
|---|---|---|
| Can be made at all | no: 82 and 50 mm3 of the side plates' room lie under metal seen from both sides | **yes, all of it** |
| Clampings, both halves and all woods | 9: 6 metal, 1 fixture plate, 2 wood boards. 11 with the covered room | **2** |
| Tilted parts, special cutters | each half on its edge with a T-cutter his doesn't match (2.6 deep needed, 1.65 there) | none |
| Clamp screws | end 0.4 off the tap hole's bottom, in the turns a tap doesn't finish: may bottom before they clamp | 5.6 mm in the thread, 2.2 to spare |
| Walnut seat | two levels, rims under 1 mm wide | one flat face |
| Hidden levels to hit in each half, field and hollow floors | 6.2, 9.2, 10.0 | 9.2 |
| Highest stress in the halves | u @OLDU | u @NEWU |
| Mass, both halves with walnut | 0 | +24 g on 511 g |
| His hands, rough (`hours.json`, assumed minutes) | 8 h; 5.5 h if both halves lie side by side each time | 3.5 h |
| Machine cutting, rough | 5 h | 5 h |

## 1. Every feature: its job, and what becomes of it
**Changed**

| Feature | Job | Change | Why |
|---|---|---|---|
| Room of the frame's side plates | lets the handle fold up past the bow's plates | **opened to the inside face from x 5.8 to the front**, \|y\| 4.2 to 11, joins `Cut_PlateCorner` | the only way in with a straight cutter. What goes is a hidden fin 2.8 thick, 0.8 to 2.6 high, that carried nothing. Ends at x 5.8 and \|y\| 11: at 4.0 and 13 the stress in the pocket's round rose from 245 to 278 MPa and the small stub behind the lever pocket lost half its foot |
| Fields for the walnut | seat, glue, place of the wood | **flat at the plate face**; the 3 mm deeper middles and their R1.6 corners go | one face does the job of three. The 2.0 mm floors under the wood become 5.0, the feather rims go, the walnut's glue side is flat. The curved metal band still locates each wood: one push against it. Glue 619 mm2 at the front, 1130 or more at the back: 0.65 MPa if one piece took the whole 400 N knock, wood glue on metal holds several times that (assumed) |
| Head seats, left | floor for the clamp screws | **1.0 higher, \|y\| 10.2** | the bought M5x20 no longer bottoms. Low heads (3.5) still end 0.2 to 1.0 under the skin. 6 mm of metal under them instead of 5 |
| Tap holes, right | thread | **7.8 deep instead of 7.0** | the same. 1.9 mm of skin or more stays over them |
| Screw holes, left | let the screws through | **5.3 instead of 5.0** | pins and lever pin place the halves; three hand-cut threads would bind in 5.0 |
| Hollows, inside | weight only | **upper one goes, the other two 5.0 deep instead of 5.8** | the upper saved 1.9 g. At 5.0 their floor is the plate face's level, the 0.75 mm walls beside the field and the lowest screw go, and the toe keeps 2.6 of skin where a knock lands instead of 1.8 |
| Rear upper corner of the first bar's slot | clears the key's bar | **R2.7 instead of R2** | the wall between this slot and the side plates' room was 0.8 thick, now 1.1 (thinner at the slot's rounded outer edge, before and after). The key as drawn still clears by 0.05 |
| Foot of the stub behind the lever pocket, left | holds the band's end | **round R0.5** | drawn as a sharp corner, though the floor cutter leaves this round anyway; R1 would take a 2 mm ball 11 deep. The lever keeps its 0.30 through its whole swing |
| Heel of the butt | the outline | **R10 on both** (the right one was 11) | the halves meet there; 11 was only a SolidWorks failure |
| Middle wood | fills the gap | **glued to the right half only** | glued to both, key and springs could never come out |
| Side woods | - | undersides flat; `Cut_BackLedge`, `Cut_FrontLedge` and their corner rounds go, `Cut_PlateRoom` stays | follow the fields |

**Kept, and why it is worth its cut**

| Feature | Why it stays |
|---|---|
| Pins (milled to 7.9, then the 8 mm hand reamer already on his tool list), lever pin, key slots, stop step, crank window | the lock and its play. All cut in one clamping from the inside, so they are true to each other |
| R1 on the slots' edges (ball 2) | the bars press there; the contact solves are tuned to it |
| R0.75 at the floor of the side plates' room (small corner radius, in steps) | the most loaded spot in the halves. R1.0 would leave 0.29 to the plates instead of 0.4 |
| R1.5 corners at the neck's top | the plates' sharp corners swing through there; the walls round them carry the key. The 4 mm cutter leaves 1 mm2 in all, at most 0.5 high: a needle file, no long 3 mm cutter needed |
| Wavy rear end of that room | follows the plates' path with the solved gap. One line instead would save seconds |
| Screw spacers as loose parts | as part of a half they would cost 8.4 mm more plate over the whole face |
| Curved outside, one surface over metal and walnut | the look and the feel in the hand. Half an hour of ball cutter |

## 2. The CAD changes
Nine small edits per half, each a dimension, a deletion or one short sketch:
- New `Sketch_PlateOpening` on `Plane_Inside`, cut 6.8 toward the outside, before `Cut_PlateCorner`: lower line collinear with `PlateEdge`; `Rear_X` 5.8; corner `Corner_R` 1.5, `Corner_Z` 6.9 (dips 0.4 under the line, as Sketch_PlateCorner does); `Lip_R` 1.3; `Front_X` 19, open at the top.
- Delete `Cut_BackDeep`, `Cut_FrontDeep`, `Fillet_DeepCorners` with their sketches; in the woods `Cut_BackLedge`, `Cut_FrontLedge`, `Fillet_BackCorners`, `Fillet_FrontCorners`.
- `Hollow_T` 5.0; the upper hollow's four lines out of `Sketch_Hollows`.
- Right: `Tap_L` 7.8; `Heel_R` 10. Left: `Screw_D` 5.3; the head seats start on a plane at 10.2.
- `Fillet_KeySlots`: that one edge in its own fillet, R2.7. Left: new fillet R0.5 at the stub's foot.

Fold: the only metal added where something moves is the slot corner (key, checked) and the stub's foot (lever, checked). The rest lies under the walnut, inside the hollows and head seats, or is taken away; the outer skin moves nowhere else (height maps old against new, simulated), so the fold's gaps stay as solved.

## 3. Strength
HANDLE-GRIP's own cases, contacts and supports with only the halves replaced (`fe.py`, `fe.json`; simulated; the 400 N knock and 150 N push are assumed). Limit 460 MPa, target u 0.85.

@STRENGTH

The solved halves have the opened room and the flat fields. Left out: higher seats, shallower hollows, slot corner and stub foot, which only add metal; the deeper taps and 5.3 holes, which lie outside the loaded neck (hand judgement).

## 4. How it is cut, checked on the solid
**Clamping 1, insides up.** Both halves lie mirrored in one plate on tape and superglue, the walnut blanks beside it. Inside face, hollows, opened room, half the groove round each part; then in one go pins, slots, stop, windows, screw holes, and the R1 edges. The four walnut undersides and the middle wood.

**Clamping 2, turned over on two pins in the scrap.** Outsides, fields, side plates' room, lever pocket, head seats. The through holes opened by now are probed first and tell how true it turned over. Walnut glued in without taking anything off, dried overnight, then one ball cutter over metal and walnut. Knurl. Last the edges, and the 0.5 mm skin that still holds each neck to the scrap.

| Cutters run over the solids, scrap and bed (`reach.py`, `reach.json`; simulated, 0.2 grid, 0.1 left counts) | Not reached | Out of the collet's nut, 2 to spare |
|---|---|---|
| 1, insides | nothing over 0.15 mm2 | 11 |
| 2, outsides, metal | 1.0 mm2, the corners for the needle file (0 with a long 3 mm cutter) | 17; the edges 22 |
| 2, walnut in | nothing over 0.15 mm2 | 17 |

By MILL-REACH's table (final, 12-27) 17 and 22 are cut 0.2 wide and 6 deep at 2000 mm/min; no full-width cut is needed beyond 15. Cutters: flat 4, flat 4 with corner 0.5, ball 4, ball 2, a short flat 3 for the insides; the 4 mm ones on a 4 mm shank. **No tool to buy.**

The coordinator's cut checker, a second program with its own method, replayed both clampings on each half alone with a 19 mm nut (simulated): 0.00 cm3 left on either part, no gouge, no hit; 1.3 mm2 of corner on the right half, 1.7 on the left.

**Where an error of turning over goes:** outer shape, lever pocket (0.3 free), plate thickness at the neck (0.2 free), the wall in the slot corner. Nothing that carries the lock's fit. Walnut against metal: 0.

**Why not one clamping:** blind taps, hollows, the slots' pressed edges and the opened room need the inside, and the walnut's underside needs a cut anyway.

**What can go wrong:** tape letting go once the groove is through (about 90 N of cutting push on 53 cm2 of tape, 0.02 MPa, hand calc.): a test cut in an offcut first. The plate bending as its stress is freed: outside roughed before it is finished, pins and key tried before lifting. Superglue softening under the wood glue's solvent: wipe with water only.

## 5. Ideas not taken
- **Front lip of the lever pocket (left)** runs out to a feather edge above \|y\| 11 as drawn (0.8 thick at z 0, nothing at 12.5). It shows, so it stays; breaking it by hand 0.5 flat would be enough.
- The 24 g back: the same fields as 3 mm pockets from the inside. Not worth thin floors again.
- A tongue of the middle wood under the key against skin and dirt: needs the short link's sweep checked.
