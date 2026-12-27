# The folding handle's key and bow piece, easy to mill

Both stay **one solid piece**. Same pins, links, angles, bones, screws. Nothing is in the CAD, nothing is built. Picture: `easy_mill.png`. Solids: `key.step`, `bow_piece.step` (the handle's own coordinates; the real place is 21 mm higher). Drawn by `easy.py`, solved by `solve.py` (`fe.json`), folded by `check.py` (`check.json`), hand sums in `options.py` (`options.json`). "Today" = grip_a's last solids and solves; the CAD files HandleKey and HandleBowPiece still have the hashes recorded when they were drawn (12-27).

## 1. Old against new
| | Key, today | Key, new | Bow piece, today | Bow piece, new |
|---|---|---|---|---|
| Pieces | 1 | 1 | 1 | 1 |
| Set-ups | 3 (grip_a says 2: the space between the ends of the first bar needs one from above), **and the hook's underside can't be reached at all** | **3**: above, one side, other side | 4 (grip_a says 3: the pocket needs its own tilts) | **4**: one side, other side, rear, rear tilted 15.25 degrees |
| Surface no cutter direction above reaches | 48 mm2 | 0.3 mm2 (mesh noise) | 222 mm2 with one tilt; 0 with a second one | 0 |
| Cutters | 4: 6 flat, 2 flat (R1.2 corners), a special with R0.75 corner, small ball | **3**: 8 flat with R0.5 corner, 6 flat with R1, 4 flat | 6: 10 and 6 flat, 8 ball, 3 ball (pocket's end R1.5), 2 flat (R1.2 of the recess), one with R0.5 for the bores | **4**: 8 flat with R1.5 and with R0.5, 6 flat with R1, 6 ball |
| Ball passes | the hook's round top, sideways | **none** | pocket floor, roof, end; ear foot | one line, the R3 at the ears' foot |
| Filing | hook's underside; crown to marking blue | crown to marking blue | seat | none planned; seat measured from a pin |
| Highest u | 0.58 (0.52 folded lock) | KEYU | 0.49 | **0.48** |
| Mass | 8.6 g | 8.7 g | 49.6 g | 46.0 g |

Cutter and set-up counts are a judgement from the shapes, no CAM was run. Reach is simulated (`check.json`, straight lines along the cutter's axis; cutter thickness not included).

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

**Bow piece.** What makes it hard: the pocket for the short link. Its roof slopes 23 degrees and its end is two rounds, in a slot 8.4 wide and 27 deep.

| Feature | For | Today | New |
|---|---|---|---|
| Plate | bolted to the bow by three M6 | 12 thick in the middle, 8.5 at the sides with a slope, three bores 11 mm | flat, 10 thick. The outer heads sit on the flat rear face; only the middle one needs a bore (it cuts into the ears) |
| Step 0.1 and a recess with R1.2 at both ends | clears the wider part of the bow | cut into the plate | the plate is 3.0 narrower each side and doesn't reach it |
| Ears | carry pins A0 and B0 | outline with ten arcs | same outline; the bones pass 0.3 beside it, so it can't be simpler |
| Ear foot | highest stress when folded back | R3, broken by the slope and the bores | R3 all along, one line of a 6 ball |
| Pocket and seat | the short link's flat side lands on the seat: the stop when folded | curved end, sloping roof, curved front | a straight slot; its **floor is the seat**. 0.3 deeper above the seat, where the link's round end turns |
| Seat block | backs the seat | 8 wide, sharp corner against the ears | 6 wide, R1.0 corner. Without that corner u was 0.69, **worse than today**; with it 0.40 |
| Front notch 0.6 | nothing found that needs it | sharp notch | gone, straight front 0.3 behind the bow's face |
| Lower corners | clearance | 4 mm | 4 x 45 degrees |

The tilt of 15.25 degrees stays: it is the angle at which the folded link lies. A slot square to the plate would need a rounded seat, which touches on a line (549 MPa, u 0.67, hand calc.) and dents.

## 3. Other ways, and why not
Hand calc. on option 6's knock forces, `options.json`.

| Idea | Easier because | Why not |
|---|---|---|
| Key: flat rod with two hardened dowels as bars | no bars to mill | a round dowel presses on a line: u 1.56 in the bones' slot, 1.13 at the first bar |
| Key: two mirrored halves screwed together | each milled from one side | the joint sits where the hook bends most; its screw pulls 1200 N, 2.8 mm from the edge |
| **Key: solid, one outline, groove from above** | flat cutters, no undercut | picked |
| Bow piece: ears as two plates screwed to a flat one | open pocket | 2700 N per screw, 0.5 mm of metal beside an M4 thread; a 0.1 mm slip moves the grip's end 0.9 mm |
| Bow piece: slot square to the plate, round seat | one set-up less | line contact, above |
| **Bow piece: solid, straight tilted slot** | one cutter, flat floor | picked |

## 4. Strength
Same knock (400 N at the toe, assumed), sideways load (150 N, assumed) and limits as grip_a: 460 MPa, target 0.85. CalculiX, simulated.

| Case | Today, MPa / u | New, MPa / u | How sure |
|---|---|---|---|
| Bow piece, knocked backwards, folded | 226 / 0.49 | 221 / **0.48** | one density |
| Bow piece, twisted, folded | 208 / 0.45 | 185 / 0.40 | one density |
| Bow piece, knocked, down | 187 / 0.41 | 133 / 0.29 | one density |
| Bow piece, knocked backwards, down | 123 / 0.27 | 132 / 0.29 | one density |
| Bow piece, sideways, down / folded | 135 / 0.29, 97 / 0.21 | 114 / 0.25, 79 / 0.17 | one density, held by the outer screw alone |
KEYROWS

One case of the bow piece rose by 0.02; the worst case fell. Solve notes: the `bow_folded_turn` balance is 3 % off, as in grip_a (nodes on the mirror plane report the force of the tie they belong to).

## 5. Fold and gaps
47 positions, exact meshes (simulated, `check.json`), same test for both.

FOLDTABLE

## 6. How to make the key
**Stock:** 7075-T6, 20 thick, sawn 30 x 60 (20 is up, 30 across, 60 along the slide). 10 mm is left at both ends as handles: in front of the first bar and behind the eye, each joined to the part over about 8 x 5 mm (inside the rod's width).

1. **From above.** Vice on the 30 mm faces, parallels under it. Face the top. One straight pass, 8 mm flat with R0.5 corner, two cuts to 8.4 wide: from the front over the first bar's length, floor 1.8 above the slide line (3.8 above the rod's underside). Zero for everything after: the middle of this groove.
2. **One side.** Turn 90 degrees, resting on the other side face. Outline with the 6 mm R1 cutter down to the rod's side (4.05 from the middle): first bar, rod, hook with its R120 top, eye. Then the wedge end, 5 long. 4 mm cutter: under the hook, corner under the rod, crank slot right through. Then the crown: the same 6 mm cutter in steps of 0.15 down, from the bar's end to 5.9 from the middle.
3. **Other side.** Turn over, the two handles on parallels and a clamp on each (not squeezed lengthwise: the rod is only 3.8 high). Zero from the groove and from the crank slot (4 mm pin). The same program, mirrored, light cuts.
4. Saw off both handles; file the front face and the eye's back to the line. The front touches nothing; the eye passes the wood at 0.25, so leave nothing standing there.

**Tight:** hook's underside to rod top, and wedge flanks to hook, 0.05: all cut in one set-up per side. Middle to both sides 0.05. **Check:** pin of 4.0 in the crank slot and callipers to the hook's front; the hook slides in the bones' slot; marking blue rubs off in the middle of each bar's end, not at an edge. If not, a few strokes of 600 paper. The wedge ends drop in the links' notches and both sides show blue.

## 7. How to make the bow piece
**Stock:** 7075-T6 block 50 x 45 x 35 (finished 41.2 x 40.6 x 32.1), as today.

1. **One side.** Vice, 45 mm across, bow face against the fixed jaw. Outline with the 10 or 8 mm flat: ears, plate's rear face, lower edge. 6 mm R1 for the ears' low edge down to the seat block's side (3.0 from the middle): its corner leaves the R1. 6 ball: one line along the ears' foot. **Drill 7.8 and ream both 8 mm pin holes through in this set-up**: their distance is what counts.
2. **Other side.** Turn over on two 8 mm pins in those holes and the bow face. The same, mirrored.
3. **Rear, square.** Bow face down on parallels. Drill 6.6 at the middle and 15 each side; mill the middle bore 11 with the R0.5 cutter, floor level with the rear face. Break the two lower corners (4 x 45).
4. **Rear, tilted 15.25 degrees.** Put 8 mm pins through both holes and lay them on supports that differ by 12.95 mm (B0 the higher): that sets the angle. Clamp on the plate. 8 mm flat with R1.5 corner, 27 deep, in steps of 1 to 2 mm; then both walls to 8.4. **Seat floor 2.70 under the surface of the pin in A0 (6.70 from its centre), within 0.05.** Then 0.3 deeper from 2.1 below the pin's centre to the slot's end, which is 8.4 above the pin.

**Tight:** pin holes to each other 0.02 (one set-up), seat 0.05, slot width +0.1. **Check:** pin in A0 and a 2.70 stack of feelers or gauge blocks between pin and floor; then the short link on its pin, folded, blue on the seat. If it lands early, take the slot's floor down 0.05 again: no filing.

**Screws:** M6x20 as today, but with 10 mm of thread in the bow body instead of 12: enough, a steel M6 holds in 7075 at 1 x its diameter well above the 3120 N it sees. Take the heads' sharp lower edge off for the middle bore.

## 8. For HANDLE-EASY-CAD
All sizes with names: `KEY` and `BOW` at the top of `easy.py`, in the CAD parts' own axes. Edit the sketches, don't stack cuts:
- **HandleKey:** Sketch_Rod takes the new corners (R2.0 at FootRound, R2.5 at RodRound and NeckRound, neck front 27.6). Boss_FirstBar and Boss_SecondBar become one outline from side to side; the second one's underside is Sketch_Rod's wedge line. New cut from above, 8.4 wide. Fillet_FirstBarFoot 0.75 becomes 1.0, at both bars. Tip_R 1.0.
- **HandleBowPiece:** plate 10 thick, 40.6 wide, no BowStep, no outer head bores. Sketch_Pocket becomes a straight slot square to the seat. Seat block 6 wide with R1.0 against the ears.
- The three M6 screws move 2 mm out with their seats.

## Still open
- **Seen from outside:** the plate is 3 mm narrower each side and the outer screw heads stand on it instead of in bores, their tops 2 mm farther out. At arm's length the handle looks the same; the shapes sit under the bow, behind the links. If Gabriel would rather have sunk heads, two more bores with the same cutter do it.
- Steel pins, tongue contact pressure, wear and a drop on a hard floor: as in grip_a, nothing new.
