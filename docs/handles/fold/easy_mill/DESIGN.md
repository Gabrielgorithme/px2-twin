# The folding handle's key and bow piece, easy to mill

**Not finished (12-27, end of session 1).** The shapes of sections 1 to 5 are solved as far as section 4 says. The operation plan (section 6) was attacked by a second reader and is corrected where that was simple; what is open stands at its end.

Both stay **one solid piece**. Same pins, links, angles, bones, screws. Nothing is in the CAD, nothing is built. Picture: `easy_mill.png`. Solids: `key.step`, `bow_piece.step` (the handle's own coordinates; the real place is 21 mm higher). Drawn by `easy.py`, solved by `solve.py` (`fe.json`), folded by `check.py` (`check.json`), hand sums in `options.py` (`options.json`). "Today" = grip_a's last solids and solves; the CAD files HandleKey and HandleBowPiece still have the hashes recorded when they were drawn (12-27).

**Gabriel, end of session 1:** "What matters to me is very clever part that do their jobs excellently and are as easy to machine as they could be, even though the mechanism is intricate. They can still be challenging as long as it's justified." So section 6 serves only to find the shape; it needn't become a shop plan.

## 1. Old against new
| | Key, today | Key, new | Bow piece, today | Bow piece, new |
|---|---|---|---|---|
| Pieces | 1 | 1 | 1 | 1 |
| Set-ups | 3 (grip_a says 2: the space between the ends of the first bar needs one from above), **and the hook's underside can't be reached at all** | **3**: above (one short straight pass on the raw blank), one side, other side | 4 or 5 (grip_a says 3: the pocket needs its own tilts) | **3**: rear, one side, other side |
| Tilts | 0 | 0 | 1 or 2 | **0** |
| Surface no cutter direction above reaches | 48 mm2 | 0.2 mm2 (mesh noise) | 387 mm2 without a tilt, 222 with one, 0 with two | **0 without a tilt** |
| Cutters | 4: 4 flat, 2 flat (R1.2 corners), a special with R0.75 corner, small ball | **3**: 4 flat, 4 with R1 corner, 4 with R0.5 corner (groove) | 5: 4 flat, 4 ball (pocket, R3), 3 ball (pocket's end R1.5), 2 flat (R1.2 of the recess), one with R0.5 for the bores | **3**: 4 flat, 4 with R1 corner, 4 with R0.5 corner or the flat one |
| Ball passes | the hook's round top, sideways | **none** | pocket floor, roof, end; ears' foot | **none**; ears' foot R3 in small steps with the R1 cutter |
| Deepest cut | 14.4, or 18.5 through the rod | the same | 28 in a tilted slot 8.4 wide | 29 to 31 in a straight slot 8.4 wide |
| Filing | hook's underside; crown to marking blue | crown to marking blue | seat | seat, 0.05 to marking blue |
| Highest u | 0.58 (0.52 folded lock) | **0.57** hook; folded lock 0.42 (one step before the last corner change) | 0.49 | **0.47** |
| Mass | 8.6 g | 8.7 g | 49.6 g | 45.4 g |

Set-up and cutter counts are a judgement from the shapes, no CAM was run. Reach is simulated (`check.json`, straight lines along the cutter's axis; cutter thickness not included).

## 2. What each feature does, and what was done with it
**Key.** What makes it hard: the hook. Its underside is a wedge only between the bones, shut in from both sides. Then five inside corners that ask for a 2 mm cutter.

| Feature | For | Today | New |
|---|---|---|---|
| First bar, ends as 4 degree wedges | folded lock, drops into the long links' notches | separate block, wedge and rod shapes, steps of 0.15 all round | one outline from side to side, same 4 degree flanks and height. The tip is rounder (R1.0, was 0.5), so nothing hangs over the bar's corner. **Flanks stay exact: they are the lock** |
| Space between its ends | room for the tongue | 8.1 wide, sharp, closed by the rounds | one straight pass from above, 8.4 wide, floor corner R0.5 |
| Rod | joins the bars, takes the pull | 3.8 high, 8.1 wide | the same |
| Second bar (hook) | holds the handle down on the tongue | wedge only in the middle, flat beside it: **a step no mill gets into** | the wedge runs from side to side: part of the side outline. In the bones' slot it leaves up to 0.35 mm more air below |
| Its crown, R120 along and R30 across | keeps the push off the bar's edge (flat it was u 0.95) | ball mill | R120 is part of the side outline; R30 by the same flat cutter in steps of 0.15, ridges about 0.01, rubbed off to marking blue. **Stays: it earned its place in grip_a** |
| Lip room under the hook | the tongue's lip | corners R1.2 | R2.5 |
| Corner under the rod behind the first bar | stress | R1.2 | R2.0, a 4 mm cutter's |
| Foot of the bars on the rod's sides | stress | R0.75 special cutter at one, sharp at the other | R1.0 at both, the 6 mm cutter's own corner |
| Slot for the lever's crank | moves the key | 4.1 wide | the same, 4 mm cutter |

**Bow piece.** What makes it hard: the pocket for the short link. Its roof slopes 23 degrees and its end is two rounds, in a slot 8.4 wide and 28 deep.

| Feature | For | Today | New |
|---|---|---|---|
| Plate | bolted to the bow by three M6 | 12 thick in the middle, 8.5 at the sides with a slope, three bores 11 mm | flat, 10 thick, square edges. Only the middle head needs a bore (it cuts into the ears); at the outer two the same cutter trims the ears' foot round |
| Step 0.1 and a recess with R1.2 at both ends | clears the wider part of the bow | cut into the plate | the plate is 3.0 narrower each side and doesn't reach it |
| Ears | carry pins A0 and B0 | outline with ten arcs | same outline; the bones pass 0.3 beside it, so it can't be simpler |
| Ear foot | highest stress when folded back | R3, broken by the slope and the bores | R3, upright |
| Pocket and seat | the short link's flat side lands on the seat: the stop when folded | curved end, sloping roof, curved front | a slot square to the plate. The seat is its **floor**, a slope of 15.25 degrees cut in steps of 0.1 by the 4 mm cutter with R1 corner. **No tilted set-up: the same clamping as the screw holes** |
| Seat block | backs the seat | 8 wide, sharp corner against the ears | 5.8 wide, R1.0 corner. Without that corner u was 0.69, **worse than today** |
| Front notch 0.6, lower corners 4 mm, lower edge | nothing found that needs them | cut | gone, straight |

## 3. Other ways, and why not
Hand calc. on option 6's knock forces, `options.json`.

| Idea | Easier because | Why not |
|---|---|---|
| Key: flat rod with two hardened dowels as bars | no bars to mill | a round dowel presses on a line: u 1.56 in the bones' slot, 1.13 at the first bar |
| Key: two mirrored halves screwed together | each milled from one side | the joint sits where the hook bends most; its screw pulls 1200 N, 2.8 mm from the edge |
| **Key: solid, one outline, groove from above** | flat cutters, no undercut | picked |
| Bow piece: ears as two plates screwed to a flat one | open pocket | 2700 N per screw, 0.5 mm of metal beside an M4 thread; a 0.1 mm slip moves the grip's end 0.9 mm |
| Bow piece: slot tilted 15.25 degrees, seat a flat floor | plain slot, u 0.48 | a set-up and a tilt more for nothing: the seat's slope can be seen from straight behind. Solved first, then dropped |
| Bow piece: slot from below, 15 deep instead of 29 | short cutter; every cut within 21 | u 0.47, same strength, but a fourth set-up. **The way back if 29 turns out too deep** (its upright corners then R1.6, 3 mm cutter) |
| Bow piece: ears only as high as the screw heads allow (no bore at all) | the rear set-up is just three drilled holes | u 0.84 (0.49 today). Within the target, but worse than today: not picked |
| **Bow piece: solid, slot square to the plate, cut from the rear** | no tilt, three set-ups | picked |

## 4. Strength
Same knock (400 N at the toe, assumed), sideways load (150 N, assumed) and limits as grip_a: 460 MPa, target 0.85. CalculiX, simulated.

| Case | Today, MPa / u | New, MPa / u | How sure |
|---|---|---|---|
| Bow piece, knocked backwards, folded | 226 / 0.49 | 217 / **0.47** | one density |
| Bow piece, twisted, folded | 208 / 0.45 | 214 / 0.47 | one density |
| Bow piece, knocked, down | 187 / 0.41 | 165 / 0.36 | one density |
| Bow piece, knocked backwards, down | 123 / 0.27 | 135 / 0.29 | one density |
| Bow piece, sideways, down / folded | 135 / 0.29, 97 / 0.21 | 125 / 0.27, 87 / 0.19 | one density, held by the outer screw alone |
| Tongue, knock down, real contact | 362 / 0.79 | 354 / 0.77 | one density; today's pair of meshes was 1 % apart |
| Key's hook, same solve | 265 / 0.58 | 261 / 0.57 | one density |
| Bones, same solve | 261 / 0.57 | 260 / 0.57 | one density |
| Folded lock: key / bones / long link | 204, 175 / 146, 172 / 162, 156 | 181 / 193 / 189; **0.46 / 0.49 / 0.48** at the lock's full force (x 1.17, by hand; today 0.52 / 0.44 / 0.41) | one density, key one step before the last |

The bones and the long link come out 0.05 to 0.07 higher in the folded lock than today, still far below 0.85. One mesh; grip_a's own two meshes differed by as much (146 and 172 in the bones). To be solved finer on the final key.

Solve notes: the `bow_folded_turn` balance is 3 % off, as in grip_a (nodes on the mirror plane report the force of the tie they belong to). `lock_folded`: the one node that stops the free turn takes 54 N, 10 % of the load (51 N in grip_a); that key still had R1.3 instead of R2.0 behind the first bar.

## 5. Fold and gaps
47 positions, exact meshes (simulated, `check.json`), same test for both.

| Least gap over the whole fold, mm | Today | New |
|---|---|---|
| Overlaps other than pins in their own holes | none | none |
| Bow piece to the bones | 0.20 (at the seat block) | 0.30 |
| Bow piece to the long links | 0.20 | 0.20 |
| Key to the middle wood | 0.21 | 0.21 |
| Key to the side plates | 0.50 | 0.50 |
| Screw heads, 2 mm farther out, to everything that moves | not looked at | over 3 |

Where key, links, bones and seat are meant to touch, both have 0. With his bow around it: no overlap, old or new.

## 6. Operation plan, first draft
His mill: Genmitsu 3030, cutters of 4 mm or less, 3D probe (`run2/lock/6_solidworks.md`, "His mill's facts"). Reach from MILL-REACH (`REACH.md`, provisional, simulated): 20 mm out of the collet comfortable, 25 to 30 fine with light side cuts 0.2 wide, 35 slow. The slot needs 31 to 34 out: slow. Gabriel, 12-27: "Works but slow" is fine.

### Bow piece: blank 42 x 46 x 34, one face as rolled or rubbed flat: that is the bow face and stays the zero to the end
| | Held | Cuts, 4 mm cutter | Depth | What it makes true |
|---|---|---|---|---|
| 1. Rear | bow face down on parallels, jaws on the 46 mm width, below the head seats | drill three 6.6 through; the three head seats to 11, floor flat; **around the outer seats clear the metal down to the ears' face and foot round** (else 2 mm of it stays under the screw heads in 2 and 3); a small step on the blank's outside as zero for 2; slot 8.4 and seat, seat left 0.05 high | seats 32 on the raw blank, slot 29 to 32 | screw seats and seat to the bow face |
| 2. One side | **bolted by its own three M6x20 to a small square block** (the carrier, three M6 threads, any flat offcut milled square; no lower than the plate's edge at z -16.7, 25 thick, jaws 5 behind the bow face); the block in the vice | outline to just past the middle: plate, ears, seat block's side with R1 corner, ears' foot; both pin holes 7.9, milled round with the 4 mm cutter (his collets stop at 7 mm). Ream 8 by hand through both ears after 3, when the metal under the lower ear is gone | 20.5; pin holes 18.4, but at A0 the cutter stands 31 out: the collet nut would touch the plate's edge | **both pin holes to each other, about 0.02, and to the bow face** |
| 3. Other side | the block turned over in the vice, part never unbolted | same program, mirrored | 20.5 | halves of the outline meet within 0.02 to 0.05: only seen, nothing runs on it |

- **The slot asks for no set-up of its own and no tilt.** Its first 10 to 12 mm go with a normal cutter; the last 10 (about 1.1 cm3) with the long one, entered from the open lower side: slow, machine time only.
- **Pin holes, seat, bow face:** the bow face lies on the parallels in 1 and on the block in 2 and 3, so all three share one zero. The error left is pin A0 to seat, 0.02 to 0.05. The link meets the seat about 5 mm from the pin, so 0.05 turns it 0.6 degrees. That is why the seat keeps 0.05 to rub down.
- **Measure before unbolting:** pins in both holes, distance over them 22.31; short link on pin A0, folded, marking blue on the seat; the bones' outline with a 0.3 feeler.
- **Risky:** the long cutter in the slot's far end (chatter mark on the walls does no harm, the link has 0.2 each side); the seats 32 deep on the raw blank, hence the drill first; the ears are 5 thick and still backed by the metal above the slot.

### Key: blank 60 x 30 x 20
| | Held | Cuts, 4 mm cutter | Depth | What it makes true |
|---|---|---|---|---|
| 1. Above | 30 mm width in the vice, or beside other parts' blanks on the bed | face; one straight groove 8.4 wide over the front, floor 1.8 above the slide line | 11.4 | the groove's middle is the zero across |
| 2. One side | on its other side face, jaws on top and bottom, lower 10 mm | bars down to the rod's side (4.05 from the middle), then the middle right through; wedge end, under the hook, crank slot through; crown sideways in steps of 0.15 | 14.4 to the middle; 18.5 right through the rod and crank slot | **hook, wedge flanks and crank slot to each other** |
| 3. Other side | on the two end pieces left standing (10 mm in front, 10 behind the eye), both gripped top and bottom by jaws at least 60 wide, on the lowest 10 mm (clamps would be in the collet nut's way); zero from the key's own first bar, probed | the same, mirrored | 10.4 | left wedge to right wedge, 0.02 to 0.05 |

- Error between 2 and 3: one wedge end lands before the other in its notch. 0.05 over 28.8 mm twists the key 0.1 degree, less than its play in the bones' slot; blue on both ends shows it.
- Then saw off the end pieces and file. The eye passes the wood at 0.25: nothing may stand there.
- Risky: the rod is 3.8 high once both sides are open. Never squeeze it lengthwise.
- Measure: hook's underside to rod's top 5.8; the hook slides in the bones' slot; blue rubs off in the middle of the hook's ends.

### Open, to settle next
Three other readers worked on this (two planned a part without seeing this plan, one attacked it). Their numbers are from the solids; not checked again here unless stated.
1. **Key in two set-ups instead of three.** His own rounded 6 mm T-cutter (R1.5, shaft 2.7) can cut the groove and the hook's round top from the side. It needs the groove's floor 0.2 higher (1.8 to 2.0) or its shaft rubs by 0.05, and R1.5 in its corners, so the tongue's lower edges need a 0.5 chamfer (another part). It hangs on the T-cutter's free length, about 24 mm: not in the files, ask him.
2. **Bow piece without the carrier block:** front first (bow face, screw holes, undersides), then one side, then the rear, zeroed on a pin in A0. Also three set-ups. For it: the bow face is milled, the seat is measured from the pin itself, nothing to make beforehand, one clamping less. Against it: 41 high on a 7 mm grip in the last one, the second wing 31 deep. It looks better than the plan above.
3. Two set-ups for the bow piece: not found. 265 mm3 under the ears behind the seat block stay out of reach.
4. R2.0 corners equal the cutter's radius: 2.2 where there is room (key: behind the first bar, at the eye).

**Screws:** M6x20 as today, with 10 mm of thread in the bow body instead of 12. Take the middle head's sharp lower edge off.

## 7. For HANDLE-EASY-CAD (after HANDLE-MILL-PLAN)
All sizes with names: `KEY` and `BOW` at the top of `easy.py`, in the CAD parts' own axes. Edit the sketches, don't stack cuts. The three M6 screws move 2 mm out with their seats.

## Still open
- **Seen from outside:** the plate is 3 mm narrower each side and the outer screw heads stand on it instead of in bores, their tops 2 mm farther out. They sit under the bow behind the links, so at arm's length the handle should look the same (judgement).
- Steel pins, tongue contact pressure, wear and a drop on a hard floor: as in grip_a, nothing new.
