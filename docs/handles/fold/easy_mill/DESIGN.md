# The folding handle's key and bow piece, easy to mill

Both stay **one solid piece**. Same pins, links, bones, screws. Nothing is in the CAD, nothing is built. Picture: `easy_mill.png`. Solids: `key.step`, `bow_piece.step` (the handle's own coordinates; the real place is 21 mm higher). Drawn by `easy.py`, solved by `solve.py` (`fe.json`, `peaks.json`), folded by `check.py` (`check.json`), seat sums `seat.py` (`seat.json`), other hand sums `options.py`. "Today" = grip_a's last solids and solves, the shapes the CAD has.

**Goal, in Gabriel's words (12-27):** "very clever part that do their jobs excellently and are as easy to machine as they could be ... They can still be challenging as long as it's justified."

## 1. Old against new
| | Key, today | Key, new | Bow piece, today | Bow piece, new |
|---|---|---|---|---|
| Pieces | 1 | 1 | 1 | 1 |
| Set-ups | 3, **and the hook's underside can't be reached at all** | **3**: above (one short straight pass), one side, other side | 4 or 5 | **3**: rear, one side, other side |
| Tilts | 0 | 0 | 1 or 2 | **0** |
| Surface no cutter direction reaches | 48 mm2 | 0.2 (mesh noise) | 387 without a tilt, 0 with two | **0 without a tilt** |
| Cutters | 4 flat, 2 flat, a special R0.75, small ball | 4 flat, 4 with R1 corner, 4 with R0.5 corner | 4 flat, 4 ball, 3 ball, 2 flat, one with R0.5 | 4 flat, 4 with R1 corner, 4 with R0.5 corner |
| Ball passes | hook's round top | none | pocket floor, roof, end; ears' foot | none |
| Deepest cut | 14.4, 18.5 through the rod | the same | 28 in a tilted slot | 30 in a straight slot that is only clearance |
| **What the folded lock hangs on** | | | seat filed at the bottom of the pocket, another set-up than the pins | **seat and both pin holes cut in one clamping** |
| Seat push, cocking / worst knock | | | 882 / 1319 N | **430 / 643 N** |
| Key travel for 0.05 mm of error at the seat | | | 0.86 mm | **0.42 mm** |
| Mass | 8.6 g | 8.6 g | 49.6 g | 45.5 g |

Set-ups and cutters are a judgement from the shapes. The new plans were replayed with the shared cut checker (`C:/PX2work/scratch/mill_all/sim`, simulated, 0.2 mm grid): three set-ups each, no gouge, no holder hit, only corner rounds left. Seat numbers are hand calc. (`seat.json`).

## 2. What each feature does, and what was done with it
**Key**

| Feature | For | New |
|---|---|---|
| First bar, ends as 4 degree wedges | folded lock, drops into the long links' notches | one outline from side to side, same flanks and height. Tip R1.0 instead of 0.5, so nothing hangs over the bar's corner; costs about 14 % of the flank's length. Only the upper flank carries when folded: that is the one to blue |
| Groove between its ends | room for the tongue | one straight pass from above, 8.4 wide, floor corner R0.5. **It costs the third set-up and stays:** his 6 mm T-cutter (shank 2.9, Gabriel 12-23) would rub on the bar's top, which stands 1.7 above the groove's floor and leaves 1.55; a lower bar or a higher tongue takes lock flank or lip |
| Rod | joins the bars; in the folded lock nothing crosses it | the same, 3.8 x 8.1 |
| Second bar (hook) | holds the handle down on the tongue | the wedge runs from side to side: part of the side outline. The step no mill gets into is gone. Low front edge R2.4, to follow the tongue's corner R2.1 (HANDLE-MILL-REST) |
| Its crown | keeps the push off the bar's edge (flat it was u 0.95) | R60 along instead of R120, part of the side outline; R30 across by the same cutter in steps of 0.15, ridges about 0.01. Why R60: with the larger tongue corner the key tips and R120 pressed on its front edge (912 MPa contact, HANDLE-MILL-REST's solve). With R60 it is 466 |
| Inside corners | stress | R2.2 to 2.5 for a 4 mm cutter; R1.0 at the bars' feet, the cutter's own corner |
| Slot for the lever's crank | moves the key | the same, 4.1 wide |

**Bow piece**

| Feature | For | New |
|---|---|---|
| **Bow face at 23.23 degrees** | sits on the bow | **Don't round this angle.** The handle was solved with the face at 23.00 and drawn square to that; his bow's is 23.227 (read from the assembled handle). Square, the whole handle sat 0.23 degrees off and the key 1.18 mm3 in the tongue. In the new solid the pins are within 0.01 mm of A0 (-334.2, 6.7) and B0 (-346.2, 14.5). In the part's own axes (x out of the bow face, z up along it, from the middle M6): **A0 (19.59, -18.14), B0 (33.70, -15.71), seat 6.70 from A0 and 15.49 degrees off the bow face** |
| Plate | bolted by three M6 | flat, 10 thick, 40.6 wide, square edges. Only the middle head needs a bore; it is up to 21 deep beside the ears because the metal behind it ties the two ears together: worth it |
| Ears | carry pins A0, B0 | same outline; the bones pass 0.3 beside it |
| Ear foot | highest stress when folded back | R3, upright |
| **Nose with the seat** | the stop of the folded position | a plain wall **8.1 to 12.6 mm below pin A0**, 5.8 wide, on a nose that reaches 13.3 below A0. It is part of the side outline, so it is cut **in the clamping of the two pin holes**. Today's seat is 2.1 to 8.0 below A0. Above 7.6 a 4 mm cutter from the side would touch the ear's round; below 13.3 pin B sweeps past (1.5 free) |
| Slot | room for the short link | square to the plate, flat floor. Today's sloping roof, curved end and seat floor are gone: the slot is only clearance. Its corners may be anything up to R1.5 |
| Recess at the ends, front notch, lower corners | cleared the bow | gone: the plate is 3.0 narrower each side |

- **The slot with his own cutters.** A plain 4 mm shank has to step away from the wall, 0.05 to 0.1 per flute length. So the slot may be **up to 0.15 wider per side at the mouth, stepping to 8.4 beside pin A0 (x under 24)**, where it guides the link. It thins the ears by 3 %: u 0.42 to about 0.43 (hand calc.; the solid has 8.4 all through). Treat the 30 mm depth as proven only after his test cut. The way back: cut it from below, 14 deep, one set-up more.
- **The seat has no such problem:** the wall is 5.8 high, less than one flute length, 24 out of the collet (simulated).
- **The corner where the plate's low edge meets the ears** may keep the cutter's R1; 0.9 mm is free there.
- **Which part stops the fold:** the nose, alone. Beside it the short link stays clear of the slot's floor, about 0.5 mm at the ears' edge, running to nothing at the seat's top.
- **Fit at assembly:** handle down, key home, tighten the M6, middle one first (their holes have 0.3 of room), scribe a line along the plate's top edge on the bow. If the place doesn't come back after a strip-down, drill one 3 mm dowel through the plate at y 15, z -11, clear of the head and the ear: nothing to draw now. Then rub the 0.2 of stock on the **short link's** flat until, folded, the key has **1 mm of travel left** (the drawn place leaves 0.5): reserve for wear and a grain of dirt, 0.05 mm at the seat being 0.42 mm of key. The seat is small, open below and can be wiped with a finger or a rag. Not the seat: the link is the small loose part.
- **Pin A0** is held by its set screw in the short link, now reachable (HANDLE-MILL-REST). No ledge for the plate: the middle part ends 0.9 mm above it. The force along the bow's face is at most 0.05 kN in cocking and 1.8 kN in a knock, three M6 hold it.

## 3. Other ways, and why not
| Idea | Easier because | Why not |
|---|---|---|
| Key: flat rod with two dowels as bars | no bars to mill | line contact: u 1.56 in the bones' slot, 1.13 at the first bar |
| Key: two mirrored halves screwed together | each milled from one side | the joint sits where the hook bends most |
| Bow piece: ears as two plates on a flat one | open pocket | 2700 N per screw, 0.5 mm of metal beside an M4; 0.1 mm of slip moves the grip's end 0.9 mm |
| Bow piece: slot tilted, seat its flat floor | plain slot | a set-up and a tilt more; seat not cut with the pins |
| Bow piece: seat as the slot's stepped floor | no nose | seat and pins in different clampings, and the push is twice as large |
| Bow piece: **no block or nose at all**, seat inside the ears' outline | all but the plate's low edge in two set-ups | that edge needs the third set-up anyway, and the seat gets worse: cocking push 1143 N, 63 MPa on dry aluminium, 1.11 mm of key for 0.05 |
| Bow piece: low ears without any screw bore | rear set-up is three drilled holes | u 0.84 |

## 4. Strength
Knock 400 N at the toe and 150 N sideways, both assumed. Limit 460 MPa, target u 0.85. CalculiX, simulated, one density unless said.

| Case | Today, MPa / u | New, MPa / u | How sure |
|---|---|---|---|
| Bow piece, knocked backwards, folded | 189 / 0.41 | 194 / **0.42** (217 on the held line, today 226) | one density |
| Bow piece, twisted, folded | 208 / 0.45 | 192 / 0.42 (218 on the held line) | one density |
| Bow piece, knocked, down | 187 / 0.41 | 119 / 0.26 (160 on the held line) | one density |
| Bow piece, knocked backwards, down | 94 / 0.20 | 137 / 0.30, at the middle head's seat | one density |
| Bow piece, sideways, down / folded | 135 / 0.29, 97 / 0.21 | 134 / 0.29, 96 / 0.21 | one density, held by the outer screw alone |
| **Nose, the knock that presses it hardest, all on the nose** (643 N) | not solved | 108 / 0.23 (136 on the held line) | one density |
| Tongue (corner R2.1), knock down, real contact | 362 / 0.79 | 286 / **0.62** | two densities, 284 and 286 |
| Key's hook, same solve | 265 / 0.58 | 319 / **0.69** | two densities, 326 and 319 (2 %) |
| Bones, same solve | 261 / 0.57 | 307 / 0.67 | two densities, 312 and 307 (2 %) |
| Contact pressure on the hook, same solve | 373 | 467 | two densities, 466 and 467 |
| Folded lock: key / bones / long link, x 1.17 by hand | 0.52 / 0.44 / 0.41 | 0.46 / 0.49 / 0.48 **on an earlier key** (corner behind the first bar R1.3, now R2.2) | one density; final key meshes, its solve is in Winder's queue |

The hook chain's highest u falls from 0.79 (tongue) to 0.69 (key): the larger tongue corner and the rounder crown shift some of it to key and bone, whose highest spots now sit under the crown. All below 0.85. The finer mesh (0.24 mm at the peak, 0.33 before) was solved on the final key by HANDLE-MILL-REST; the coarser one is from before the groove's end moved 1.2 mm, away from the hook. They agree within 2 %.

- **Held edges.** The model holds the plate's edge against the bow along a line. The highest number of several bow piece cases sits on that line and says little; old and new are compared 1.5 to 2.5 mm away from it. Both are in `peaks.json`.
- **"Out of balance" warnings (3 to 8 %, 43 % for the tongue)** are not errors: the mirror plane is held in y only, yet its report also lists x and z. Without it the bow piece's reactions add up to the 200 N half load within 1 N (`peaks.json`).

## 5. Fold and gaps
47 positions, exact meshes (simulated, `check.json`), same test for both.

| Least gap over the whole fold, mm | Today | New |
|---|---|---|
| Overlaps other than pins in their own holes | none | none |
| Bow piece to the bones | 0.20 | 0.30 |
| Bow piece to the long links | 0.20 | 0.20 |
| Bow piece to pin B sweeping past the nose | over 3 | 1.55 |
| Key to the middle wood | 0.21 | 0.21 |
| Key to the side plates | 0.50 | 0.50 |

The short link and the nose touch in the folded position only: that is the stop. With his bow around it: only the bow piece's face touching the body and side plates it is bolted to (0.05 to 0.32 mm3, flush within about 0.001).

A 5 mm hex key reaches all M6 with the handle on, down, half-way and folded: 250 degrees of swing or more with the short arm in (simulated, `hexkey.json`, his bow not included).

## 6. For the drawing
- All sizes with names: `KEY` and `BOW` at the top of `easy.py`. Edit the sketches, don't stack cuts. The outer M6 heads stand on the plate, 2 mm farther out; M6x20 stay.
- **Pin holes 8.02 to 8.03, not H7:** the pins turn in the bow piece. Milled round in steps of 0.01 with the real dowel as gauge (as HANDLE-MILL-REST).
- One clamping: pins A0, B0 and the seat. Dimension the seat from pin A0, not from the bow face.
- **Seen from outside:** the plate is 3 mm narrower each side and the nose reaches 3.4 mm lower than today between the bones. Under the bow, behind the links: at arm's length the handle should look the same (judgement).
- Tools: nothing he must buy. Worth having: a slim-neck 4 mm (short flutes, 31 of neck) makes the slot quicker.

## 7. Operation plan that shaped the parts
Set-up by set-up, for the shapes above. Depths and stick-outs from the cut replay (simulated, 0.2 grid, no gouge, no holder hit; cutters with a 3.8 neck); holding and order are a judgement. The key was replayed before its groove's end moved 1.2 mm. The final shop plan for the whole handle is another task's.

**Bow piece**, blank 42 x 41.5 x 34, the bow face milled or rubbed flat first: it stays the zero to the end.
| Set-up | Held | Cuts | Stick-out | What the shape got from it |
|---|---|---|---|---|
| 1. Rear | bow face down on parallels, jaws on the sides | three 6.6 holes through; head seats drilled 10.8 to height 11, floors with the R0.5 corner cutter; slot 8.4 with the R1 corner cutter, entered from its open low side, stepped off the wall | 45 drill, 32.5 seats, 32 slot | slot square to the plate instead of sloping; flat floor; only the middle head keeps a bore |
| 2. One side | its own three M6 on a square block, block in the vice | pin holes drilled 7.9, then milled round to 8.02 to 8.03; outline past the middle; **seat wall on the nose, same clamping** | 31 holes, 21.5 outline, 24 seat | seat became a wall of the outline; it sits below 7.6 from pin A0 so the cutter passes the ear's round; ear foot upright R3 |
| 3. Other side | block turned over, part never unbolted | outline, mirrored | 21.5 | plate 3 narrower each side, recess and notch gone |

Tight: pin hole to pin hole and pin A0 to seat, both inside set-up 2. Check with the two dowels: 22.31 over the outsides. Slowest cut: the slot, about half an hour (simulated); try it on scrap first.

**Key**, blank about 60 x 30 x 20, with 10 mm of end piece left at each end.
| Set-up | Held | Cuts | Stick-out | What the shape got from it |
|---|---|---|---|---|
| 1. Above | 30 mm width in the vice | face; one straight groove 8.4 wide, floor 1.8 over the slide line, R0.5 corner cutter | 13 (walls 0.5 over its flutes: relieved neck or two depths) | groove open to the front, past the round behind the bar |
| 2. One side | other side face down, jaws top and bottom | bars down to the rod's side, then the middle right through; wedge end, under the hook, crank slot; crown across in steps of 0.15; R1 corner cutter | 19 | hook's wedge from side to side; inside corners R2.2 to 2.5; crown as part of the outline |
| 3. Other side | on the two end pieces, zero probed on the key's own first bar | the same, mirrored | 11 | same outline both sides |

Then saw off the end pieces and file. Tight: hook, wedge flanks and crank slot to each other, all in set-up 2; left wedge to right wedge across 2 and 3, 0.02 to 0.05 (judgement): 0.05 over 28.8 twists the key 0.1 degree, less than its play in the slot. Blue on both ends shows it. The rod is only 3.8 high once both sides are open: never squeeze it lengthwise.

**With the cutters he really has** (`run2/lock/6_solidworks.md`, "His cutters", 12-27: 4 mm flat, R0.2 and R0.5 corner, 12 mm flutes, plain shank; 3 mm ball; no 4 mm with R1, no 4 mm ball). The tables above and section 1 say "R1 corner" where that cutter would be handiest; no shape has to change for want of it. Judgement, not replayed with these; HANDLE-MILL-PLAN decides.
| Round | Asks for | His cutter | Change to the part |
|---|---|---|---|
| Key, R1.0 at the feet of both bars | 4 mm R1 corner | 4 mm R0.5 corner, in small steps down the round | none. A plain R0.5 there would be a new shape and needs a solve |
| Bow piece, R3 at the ears' foot | 4 mm ball, or R1 corner in steps | 3 mm ball from the side (about 11 deep, 21 of reach), or 4 mm R0.5 in steps | none |
| Bow piece, R1.0 at the nose's foot | 4 mm R1 corner | 4 mm R0.5 corner in steps | none |
| Bow piece, slot's floor corners | anything up to R1.5 | 4 mm R0.5 corner | none |
| Key's groove, head seats | R0.5 corner | the same one | none |
| Every inside corner of the outlines | R2.1 or more | 4 mm flat | none |

Walls deeper than 12 rub on a plain shank: the bow piece's slot (section 2) and outline (21 deep), the key's middle layer (14.4 to 18.5) and groove (0.5 over). Each needs its lower part 0.05 to 0.1 off the wall, or the last flute length cut from the other side. On the ears that would take up to 0.1 of the 0.30 beside the bones, back to today's 0.20.
