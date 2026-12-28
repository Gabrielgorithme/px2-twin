# The handle's other parts: what each feature is for, and the easiest way to cut it

27 December. The CAD is untouched: these are the shapes and changes to draw. "Hand calc." is a formula. Nothing is measured.
Covers the bow body (two halves and the middle), the long links, the short link, the thumb lever, the middle wood, the cheeks and the spacers.

![every set-up](setups.png)

**In short**
- **Five faults in the drawn parts, all repaired here.** The long links have almost no stop on their pins (change 13), and two riser holes of the middle cut into a cross M4 hole (2b). The bow piece's M6 holes break into the riser's M4 holes in both halves. The set screw of the short link's upper pin can't be reached at any fold angle (found by the assembly's reviewer, confirmed). And the links' set-screw holes had never been in a stress solve: as drawn the long link is over the limit in the knock (520 MPa, u 1.13).
- **The most loaded corner of the handle gets about 20 % less stress** (354 to 286 MPa in the knock) and is cut with a normal 4 mm cutter. The matching key and grip half stay under u 0.70 with HANDLE-EASY-MILL's rounder key top.
- **The loaded parts here are now under the target of u 0.85** in the assumed 400 N knock: long link 0.78, short link 0.63, tongue 0.62.
- **15 clampings instead of 28.** The old plan wrote 13; it left out every tilted hole and the wood after gluing.
- **It can be opened again and nothing walks out:** the middle wood is glued to one side only, the long pins get a real stop and a thread to pull them by (changes 11 to 14, from the bench walk of 27 December).
- Pieces that go: none. Each one was asked for; the reasons are below.

## 1. Changes to the shapes

| # | Part, dimension | Now | New | Why | Checked |
|---|---|---|---|---|---|
| 1 | Middle: round inside the tongue's hook (`In_R`) | R1.2 | **R2.1** | highest stress of the handle sits exactly there; and no 2 mm cutter any more | solved, two meshes: tongue 354 -> 284 / 286 MPa (u 0.62) |
| 1b | Key: lower front edge of its hook (HANDLE-EASY-MILL, `bar2_low_r`) | R1.0 | **R2.4**, together with that task's rounder top (R60, was R120) | must clear the bigger round; an outside round, no extra work | same solve, two meshes: key 326 / 319 (u 0.69; 261 before), grip half 312 / 307 (u 0.67; 260 before), contact pressure 466 / 467 (423 before). The price: key and grip half carry a fifth more, the tongue a fifth less, and the worst of the three falls from u 0.77 to 0.69. With the old flatter top the pressure at one spot was 912: the two changes go together |
| 2 | Halves and middle: M6 hole depth | 20 / 23 | **13 drilled, 11 of thread** (tap with a flat end) | in the halves the M6 hole cuts into the riser's M4 hole: 0.8 mm overlap, 1.5 with threads | 1.4 mm left between the threads, 1.75 between the drilled holes (`m6.py`); a hand drill half a millimetre too deep still leaves about 1. The M6x20 goes 10 in |
| 2b | Middle: the four M4 holes for the riser (`Tap Drill`, upright) | 23 deep, right through | **12 deep, 10 of thread**, as in the halves | as drawn the two front ones cut 0.5 mm into the lower cross M4 hole, and right through they need a drill about 27 mm out. The M4x18 goes 9 in (riser 9 thick), so it keeps all its thread | read from `HandleMiddle.step`; the hole now ends 4.4 above the cross hole, drill tip included (hand calc.); M6 to these holes 10.5 (`m6.py`) |
| 3 | Right half: M4 nut pocket (`Nut_W`, `Nut_R`) | 7.0, R0.5 | **7.2, R1.1** | R0.5 asks for a 1 mm cutter, 12 to 15 mm deep. At R1.1 no thin cutter is needed at all: **drill the six corners 2.2 first**, then the 4 mm cutter that is already in; it leaves 0.02 beside each drill hole (hand calc.) | the pocket's corners reach 3.99 from its middle, a bought nut's 3.83 to 3.87 (3.83 = 7.66 / 2, the standard's least; the largest possible, 4.04, would need a file stroke). It still can't turn (hand calc.) |
| 4 | Halves: step in the cheek's pocket (`Step_R`) and the cheek's edge there | R1.5 / sharp | **R2.1 / R2.2** | as drawn the cheek's sharp edge meets the pocket's round; and 4 mm cutter | geometry |
| 5 | Cheeks: rear edge | flush with the rear face | **0.1 short** | the bow piece must sit on metal, never on wood | geometry |
| 6 | Long links: the two set-screw holes (`Set0_A`, `Set1_A`) | at the crown (bow end) and square to the arm (handle end) | **both parallel, 30 degrees off the arm: at the bow end beside the crown, at the handle end slanting into the arm**, leaving on the rear edge, away from both notches | **as drawn 520 MPa in the knock, u 1.13; new 359 (u 0.78)**, and one clamping instead of two | solved with both rounded edges, two meshes (357, 359); pushed the other way 210; key reach. 30 is the best angle: 25 gives 372, 27 also 372, 33 gives 379, 36 gives 397, 20 gives 394 (section 5) |
| 7 | Short link: same | at both crowns | **both parallel, 30 degrees off the link's line: at the bow end slanting into the link, at the handle end beside the crown, both leaving on the side away from the seat** | the bow-end screw becomes reachable (handle down the key turns freely, 0.4 mm of way before), one clamping instead of two, and stronger: 388 (u 0.84) -> **289 (u 0.63)** | solved, two meshes; pushed the other way 209; key reach (`keyreach.py`) |
| 8 | Short link: flat that rests on the bow piece | in line with the round end | **0.2 of stock, whole length of that side** | it sets how far the folded lock's key goes home; fitted at assembly, see 3 | hand calc. |
| 9 | Long links: hollow corners of the two notches (`Root_R`) | R2.0 | **R2.2** | the 4 mm cutter does the whole outline without stopping in the corner. The flank ends at 8.85, the key touches from 9.2 | geometry; a bigger hollow round only lowers the stress there |
| 10 | Lever: hollow corner at the neck (`Neck_R`) | R2.0 | **R2.2** | same cutter reason | geometry |
| 11 | Middle wood: the three windows | open | **gone** | their only effect is 3.4 g; without them more glue surface and two pockets less | nothing passes through them |
| 12 | Middle wood: thickness, glue, rear spring's room | 8.3, glued to both halves, room open to both sides | **8.2, glued to the right half only, room 6.9 deep from the glued side** (1.3 of wood left towards the left half), 0.5 round the key | glued to both, key and springs could never come out again; the closed room holds the rear spring while the left half goes on. Same single side to cut | room for the 5 mm spring: 0.2 (hand calc.). The left half slides off sideways when folded: HANDLE-MILL-BONES-2, 30 mm checked |
| 13 | Long pins B and B0 | dowel 8 x 28, plain | **8 x 30 with an M5 thread in one end** (ISO 8735, a stock part), same notches | what stops a long link from walking off is the notch's outer wall, and with 28 it lies in the dowel's end chamfer: 0.15 of its 0.5 mm is left. With 30: 0.42 | hand calc. for a chamfer 1.6 long at 15 degrees (assumed). **Measure the bought pin at both ends: up to 1.6 is right; if it is longer, take 8 x 32.** Nothing stands within 6 mm of these ends at any fold angle (simulated, `pins_cover.json` of the bench walk). Seen from the side the ends stand 0.6 proud, today they are 0.4 sunk. Under one notch lies the M5 hole with 1.0 of steel between: grind it gently |
| 14 | Set screws | one per hole | **two on top of each other** in the slanting holes: M3x5 + M3x5 at the long links' handle end, M3x4 + M3x3 at the short link's bow end | the second one locks the first; costs cents | the hole's shortest side is 11.4 and 7.6 deep, the screws take 10 and 7: nothing stands out. The two crown-side holes (4.0 and 3.5) take one M3x3 |

Only the pin ends of change 13 can be seen. The look he chose does not change.
**Play, fit, fold:** changes 2, 2b and 3 to 7 and 9 to 11 take metal or wood away inside a part, or close a hidden window: no new gap to check. Change 1 adds metal in the hook's corner, 1b takes it back from the key; least room between the two stays 0.10 mm (0.13 before). When the key is pulled the hook moves away from that corner.

## 2. What locates what

The screws don't: they sit in holes 0.1 to 0.6 mm larger. So:

- **Halves and middle to each other: by two flat faces.** Top edges against the riser, rear faces against the bow piece's plate. The top edges are cut in one plane, with the rear faces pushed on one flat bar (set-up 3). At assembly: **riser screws, then the M6, then the cross M4**; the first two only snug until the rear faces lie flat under the bow piece's plate. The middle's groove on the riser's ridge gives the sideways place.
- **Bow piece along its face: by the lock itself.** The hook must meet the tongue within 0.035 mm: more than any chain of milled parts can promise. The M6 holes' 0.3 mm of room is the adjustment: handle down, key pushed home by its springs, then tighten. So the tongue's lip no longer has to be milled proud and filed. Tighten the **middle M6 first**, then the outer two in two rounds, or tightening drags it. When it is right, scribe a line across plate and body: it finds its place again after a strip-down. If it doesn't repeat, one 3 mm dowel drilled through both once it is right.
- **Does friction then hold it?** All pins and the seat together push the bow piece along the face with 0.05 kN in cocking, 0.11 jammed, 1.8 kN at most in the knock (handle down, once): HANDLE-EASY-MILL's sum over all load cases. The review's 1.4 and 3.4 kN are pin A0 alone. Three M6 at 7 kN hold about 3 kN (hand calc., friction 0.15 and 7 kN assumed). If the knock ever moves it, it is set again in a minute.
- **No ledge.** Its only good place is above the plate's top edge. There the middle part has 0.9 mm of rear face left under the riser, and a ledge 1.5 mm deep would have 0.2 mm of height. And a fixed ledge would bring back the 0.035 problem.

**Pin fits (8 mm dowels, 8.006 to 8.015).** Two sizes, because the pin must hold in one part and turn in the other:
- **Links: 8H7 reamed by hand** (8.000 to 8.015), the two long links in one go, one on the other. The pin goes in with a firm push of the hand; one that needs a hammer gets the hole eased a hundredth. The screw in its notch holds it, compound fills what is left.
- **Bow piece and grip halves: 8.02 to 8.03**, milled round in steps of 0.01 with the real dowel as gauge. Here the pin turns. The same reamer would hold it too tightly there (HANDLE-MILL-BONES 1 and 2 found this too, and HANDLE-EASY-MILL has it so for the bow piece).

This matters: folded, the grip's end moves 7.6 times the short link's slack; 0.02 mm in each of the four joints is about 0.6 mm there (reviewer's hand calc.; option 6 wrote 0.2 to 0.3).

**What keeps the pins if the glue lets go.** Handle down, the long links cover the short link's upper pin (0.4 mm beside its ends, bench walk). Everything else is held by nothing but its screw. The screw holds by shape: its end sits in a 0.5 deep notch ground 3.6 long in the pin, so the pin can shift 0.3 mm and no more. Threadlocker on every screw. As drawn, the short link's upper screw could not back out (0.4 mm to the bow piece), but nobody could tighten it either. Tightening it from behind through the bow piece's new slot can't work: that slot has a floor in front of the bow. So it can be reached now and gets the second screw on top (change 14).

**All six set screws can be tightened with the handle down**, whole handle on the bow: a bent 1.5 mm key (arms 45 and 14) goes in with its long arm and turns all the way round; the short link's screws from below, between the grip halves (simulated, `keyreach.py`, on the new bow piece). Folded, and at two angles between, they can be reached too.

**Opening it for a spring or the key** (bow stays strung, bow piece stays on). Fold it and hold the grip: it soon hangs on the short link alone.
1. Out: the screws of pin B, and the left long link's screw on pin B0.
2. Lift the thumb lever (the key presses on the long links) and pull pin B to the left with an M5 screw and a tube.
3. Slide the left long link off pin B0, to the outside. So **no compound in that one hole**, nor on pin B. Swinging the link aside instead only leaves room at about 50 degrees (reviewer's sum).
4. Lever off, three M5 out, slide the left half off sideways: 30 mm of free way folded (HANDLE-MILL-BONES-2). A finger on the front spring: it lies in an open gap and can jump.

A short pin comes out by **pressing** (a clamp and a 7 mm drift; 1.3 to 2.4 kN if glued, hand calc. of the bench walk). **Never heat it:** walnut and epoxy lie 15 mm away.

**Pin A in two blind holes of the grip halves, without screw: not taken.** The pin could then never leave. But the link would turn on 8 mm instead of 13.4 (about 0.1 mm more at the toe, hand calc.), the joint without glue sits where slack counts 7.6 times, only 1.2 mm of metal would close the holes, and they carry 3.7 kN in the knock (`pull.py`), unsolved. Its set screw and notch do the job.

## 3. Part by part

### Bow body, the two halves (one blank, mirrored)
| Feature | Job | |
|---|---|---|
| Inner face, 13 mm thickness | clamps the bow's side plate, 3.1 gap | kept |
| Sloping rear face, M6 | carries the bow piece | kept, hole shorter (2) |
| Top edge, 2 M4 | seat on the riser | kept |
| Arm with M4 at its end | his Handles hole, front clamp | kept |
| R6.1 round, taper, cheek and its pocket | look and hand | kept. The pocket's two depths stay: behind the deep part lies the M6 |
| Lever room, crank and tensioner reliefs | the lever and the tensioner move there | kept, all open to the outer or inner side |
| Nut pocket, screw seats | cross M4 | kept, rounder (3) |

1. **Inside up.** Blank 16 thick, held by its rim. Zero: blank's corner. Face, crank relief, all holes, outline 7 deep. 4 mm cutter, ball for the reliefs. Deepest 13.5. These holes are the reference for everything after.
2. **Turned over, two pins standing in the table in its own M4 holes.** Outline through, except bridges behind the arm; cheek pocket, lever room, seats, nut pocket. Deepest 15.5: about 17.5 out of the collet, comfortable for 4 mm (HANDLE-MILL-REACH: 6 deep by 0.2 wide). His own cutters have 10 to 12 mm of flute and a plain shank (Gabriel, 27 December): keep the slot round the part 5 wide, and below the flute length step 0.1 off the wall per flute length, or the shank rubs. That only touches the outer edge, which is rounded and rubbed smooth anyway (depth card for his cutters: 5 deep by 0.2 wide at 20 out, simulated). With 15 mm plate it is a millimetre less. **Then glue the cheeks in (5-minute epoxy, half an hour), part still clamped, and cut wood and metal together with the 4 mm ball.** That saves the clamping after gluing and makes the joint line flush by itself. *Risk:* thin wood edge; the metal behind it holds it.

### Bow body, middle
| Feature | Job | |
|---|---|---|
| Plate 14.9 | middle of the clamp | kept |
| Tongue with hook | holds the handle down; most loaded | kept, rounder (1) |
| Groove on top, 4 M4 | ridge of the riser | kept |
| M6 | middle of the bow piece | kept, shorter (2) |

1. **One side**, blank 16, held by its rim: face, four holes, outline to just past the middle. 4 mm cutter, 8.5 deep.
2. **Turned over on its own holes:** second face, rest of the outline. Cut the hook's corner last, 0.05 at a time, from the same zero: a step in that corner would sit on the worst spot. *Measure before unclamping:* thickness 14.9, hook against a 5.3 gauge.

### 3. Top edge of all three, in one clamping
Left half, 3.1 plate, middle, 3.1 plate, right half, on their two cross M4, **rear faces pushed on a flat bar** before tightening. Tap the left half's cross M4 first. In the vice: soft pads on the bare metal patch in front of the cheek (x -283 to -262, lower 17 mm), never on the walnut, on the line of the 3.1 plates. Halves on 13 mm parallels, middle on 16: the tongue then hangs 0.85 clear of the vice's floor. **Height:** top edge 39 above that floor, drill 17 out, so the floor may stand at most about 35 mm above the table (93 under the spindle, from the maker's manual). Measure it first. Skim 0.2, groove with the 4 mm ball or a V cutter, eight 3.3 holes 12 deep. **Tap them still bolted, plates in:** their walls to the inner faces are only 1 mm. Truth: riser seat of all three is one plane.

### Rear M6 holes, on the drill press
Standing on end a half is 80.7 mm tall; with drill and collet that does not go under his spindle (78 mm of travel). So: a small **drill guide**, a 47 mm wide bar with three 5.0 holes 15 apart, one long edge milled 8.0 from the hole row. Edge flush with the top edge, sides flush with the stack, clamped, drill press with its stop at 13 (he drills the riser's edge there too). Make the bar 10 thick, so the drill can't lean. The bow piece's 6.6 holes accept 0.3 of error. Worth it: it replaces three tilted clampings.

### Long links (both from one blank)
| Feature | Job | |
|---|---|---|
| Two bores | pins B and B0 | kept, reamed |
| Two notches | folded and down lock | kept, corner R2.2 (9). The down notch only clears: no fitting |
| Inner edge R0.8 | the key bends a little and presses there | kept |
| Outer edge R2 | the hand | kept. It is what makes a second side necessary |
| Two set screws | stop the pin walking; the screw alone holds 480 N against 173 in cocking | kept, moved (6). The pin at the handle must come out, so glue alone is no answer |

1. Bores, notches, outline and inner edge from the inner side: all that must be true to each other. 4 mm cutter, ball for the edge, 5.5 deep.
2. Turned over on two 8 mm pins: outer face, R2.
3. **Set-screw holes, one clamping for the pair:** both links flat against each other in the vice, two pins through them for line, arm set at 30 degrees from upright with an angle gauge, **within 2 degrees, and the hole within 0.1 of the middle of the 5 mm** (3 degrees too much adds 6 %, 0.3 mm towards the grip 5 %; both allowed errors at once, 32 degrees and 0.1 towards the R2, give 387 MPa, u 0.84, simulated). Zero on the upper pin with the probe, then pins out. Both holes straight down. The edge slants, so start each hole with a 2 mm end mill circling to 2.5 until it is round all the way, then the 2.5 drill. Tap M3: the long hole needs 16 to 17 mm of reach, a normal machine tap has about 18 (assumed, measure his).

### Short link
Flat bar, two bores, R1.5 edges (they clear the bow piece's slot), two set screws, one resting flat.
1. and 2. as the long links; blank 10, 8 thick. 3. one clamping for both cross holes, as above.
**The resting flat.** 5 mm wide, straight for 20 mm along one side, so it covers the seat's new place (8.1 to 12.6 mm from pin A0) as well as today's. 0.05 mm there moves the key by about 0.4 mm with the bow piece's new seat, 1.0 to 1.5 with today's (hand calc., HANDLE-EASY-MILL and its review). So it is drawn with 0.2 of stock and **fitted last, dry, with the set screws tight each time** (the screw pushes the pin to one side of its hole, and the fit is only good for that side; glue comes after). Cutting it: two 8 mm dowels in the bores, lying on the vice's jaws, a 0.3 feeler under the bow-end dowel (that end is 0.3 narrower): the flat is then level and square to the bores. One light pass each time; the last hundredths on a stone. Few trials, because each one takes both short pins out: one dry try, work out the rest (0.05 off moves the key 0.42), take 80 % of it, try again. Stop when the key stops 1 mm before home. Wipe the seat before every try: a grain there counts like a wrong fit. Measure over the bow-end dowel: 10.7 when finished, 10.9 before.

### Thumb lever: one side only
| Feature | Job | |
|---|---|---|
| Two bores | its pin and the crank pin | kept |
| Lip, R5 gutter, four grooves | the thumb hooks in; grooves so a wet thumb doesn't slip | kept: he feels them at every use. 4 mm ball for the gutter, 2 mm ball for the grooves |
| Neck | clears the bone | R2.2 (10) |

6 mm plate, its own face is the back. All from the front, 6 deep, held by tape and glue. *Risk:* the grooves come last, light. A blind bore for the crank pin was looked at: it needs a second side to save a glued joint that a drop of retaining compound already holds. Not taken. **Crank pin in the key and a slot in the lever (bench walk): not taken either.** Only the springs push there, 17 to 30 N (assumed), about 11 mm beside a bore 3 mm long: 32 to 57 MPa at its edge (hand calc.), harmless for the metal. It would change three parts, the window in the left half too. Ream the bore 4H7 and use compound. If it ever works loose, the right half stops the pin inwards after 0.7 mm, and outwards it shows at the thumb long before it leaves the key.
The M4 button is tightened **onto the pivot's end**, which stands 0.1 above the lever: the lever turns free and does not unscrew it.

### Middle wood, cheeks, spacers: one side only
- **Middle wood:** board planed to 8.2, cut from the side that is glued: outline, key's room, rear spring's room (a pocket, 6.9 deep), four holes. The three spacers stand in its holes and place it for gluing. The 2 mm cutter only for the spring room's R1.1, where the spring's flat end sits. Springs press on it with less than 2 MPa: no washers (hand calc.).
- **Cheeks:** only their inner side and outline. The outside is cut in the halves (above).
- **Spacers:** three loose rings, bored and skimmed to 8.4 in one go. They stay loose: grown on the bones they would need 22 mm plate. Skimmed with the short link's thickness as gauge they come out 0.4 longer than the link, which is its running gap.

**Shared fixtures:** the two 3.1 gap plates, the drill guide, four 8 mm dowels. That is all. To buy: two dowels 8 x 30 with M5 thread, an 8H7 and a 4H7 hand reamer; M3 set screws: four M3x5, one M3x4, four M3x3.

## 4. Old against new
A clamping = the part is put on the machine and zeroed. Old = as those shapes really need it with one blank per part.

| Part | Old: clampings, of them tilted or on edge | New | Awkward cuts that went |
|---|---|---|---|
| Two halves | 8, 4 | 2, 0 | 1 mm cutter 15 deep; standing 81 mm tall |
| Middle | 4, 2 | 2, 0 | 2 mm cutter in the hook |
| Top edge of the three | (in the above) | 1, 1 | |
| Cheeks | 4, 0 | 1, 0 | wood after gluing |
| Long links | 4, 2 | 3, 1 | |
| Short link | 4, 2 | 3, 1 | |
| Lever | 2, 0 | 1, 0 | |
| Middle wood, spacers | 2, 0 | 2, 0 | three windows |
| **All** | **28, 10** | **15, 3** | |

The bench adds the drill guide (one clamping to make) and the fitting of the short link's flat (one light pass). What got better in the job itself: the long link's worst spot 520 -> 359 MPa, the short link's 388 -> 289, the tongue's 354 -> 286, a real stop for the long links, a lock that is set instead of filed, and a handle that can be opened. In hours, very roughly and assumed at 25 minutes of hands per clamping: **about 12 h before, 7 h after** in front of the machine; cutting time stays about 3 h.

## 5. Checks
- **Reach** (`reach.py`, `reach.json`): every face of every part as drawn, with these directions and cutters, 0.08 mm grid. Left over: 9.4 mm2 at most out of 6525 (grid noise at curved edges). The new corners are all larger than their cutter. The changed set-screw direction is a straight drill hole; the drill needs 21 mm out of the collet for the long hole, and stands above the slanting edge all the way.
- **Depth:** at most 15.5 mm below the raw face with changes 2 and 2b; `reach.json` shows the parts as drawn, so it still lists the old M6 holes (20 and 23) and the middle's old through holes (23.2). HANDLE-MILL-REACH's final table (12-27, 18:18) calls up to 20 mm out of the collet comfortable for 4 mm.
- **Links** (`cross.py`): each link pulled and pushed along its line by the largest knock (`pull.py`: long 1950 and 2016 N each, short 3670 and 3568 N, folded, once). Pins press as a cosine on their half of the bore; no help from screw or glue; the thread's own notch is not in it. In cocking (25 000 times, limit 338 MPa) a long link carries 735 N pull and the short one 1473 push: 135 and 86 MPa, u 0.40 and 0.26 (scaled). **Two earlier mistakes, both corrected:** the first solves used the forces of the lower handle, and until the audit the long link was solved without its R2 hand edge, 12 % too low. Those rows are marked in `fe.json`; the short link never had this fault.
- **Why 30 degrees works for the long link:** the peak sits where the screw hole opens into the bore, on the thin side under the R2, at two edges of the hole. Turning one way loads one edge more, turning the other way the other; at 30 both are equal (357 and 354 MPa).

| Long link, pull 1950 N, one mesh | 20 | 25 | 27 | **30** | 33 | 36 | 30, hole 0.3 / 0.6 nearer the grip side |
|---|---|---|---|---|---|---|---|
| MPa | 394 | 372 | 372 | **357** (359 fine) | 379 | 397 | 376 / 517 |

  20 and 25 are the auditor's solves (1588b3bbb6b2497c, f13d4beca8f0cd5a). Moving the hole away from the R2 only makes the other wall the thin one. The best place would be about 0.1 mm inward and gain a few percent at most (read between the two solves): not worth a dimension, the hole stays in the middle.
- **Tongue** (`lip.py`): HANDLE-EASY-MILL's solve with its final key (commit a36096c7 and the last change to the key's groove), real contact, two meshes within 2.5 %. The coarse one (its `fe.json`, 9b0f9252aa031080) has the key from before that groove change, which lies away from the hook; the fine one (f700ea8d75d0e619) has the final key.
All results are `simulated` and lie in `fe.json`.
