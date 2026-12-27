# Grip A, raised 21 mm: strength, fold and the CAD list

Gabriel's pick (metal band, walnut on top) on the option 6 hinge, the whole folding handle 21 mm higher and the bow body 21 mm shorter. **Nothing is in the CAD, nothing is built.** Look: `C:/PX2work/scratch/grip/mockup/final/`. To hold: `C:/PX2work/scratch/grip/mockup/` (two halves to print, `README.md`). Drawn by `up.py` and `final.py`; the hinge is `../option6/` with `LIFT=21`. Coordinates in the result files are the handle's own: the real place is 21 mm higher.

## 1. Strength
Knock 400 N at the toe (assumed, once), limit 460 MPa for 7075, target u 0.85. Sideways 150 N at mid-grip (assumed). Cocking 25 000 times, limit 338 MPa. **All without the wood: glue is not needed.** Source: `fe.json`, `sums.json`.

| Case | Highest stress | u | How sure |
|---|---|---|---|
| **Tongue (HandleMiddle), knock down, real contact** | 358 / 360 MPa; 362 on the final key | **0.79** | simulated, two meshes, 1 % apart (key with the R120 top); final key: one density |
| Key, where its second bar presses in the bones' slot, same solve | 265 / 253 MPa | 0.58 | simulated, 0.25 / 0.125 mm at the spot, 5 % apart |
| Bones, highest, same solve | 261 / 261 MPa | 0.57 | the same, 0 % apart |
| Bones, the R0.75 at the plates' pocket / short link, same solve | 245 / 28 MPa | 0.53 / 0.06 | simulated, two meshes, 1 % apart |
| Folded, lock at its worst (130 degrees), real contact: key / bones / long link | 204, 175 / 146, 172 / 162, 156 MPa | 0.44 / 0.37 / 0.35; **0.52 / 0.44 / 0.41** at the lock's full force | simulated, two meshes (0.25 and 0.18 mm where the parts touch), u from the higher one; full force: scaled by hand x 1.17 |
| Folded, largest pull on the pins (55 degrees), real contact: bones / long link | 180 / 94 MPa | 0.39 / 0.20 | simulated, one density |
| Bones bent by the knock, left / right | 202 / 260 MPa | 0.44 / 0.57 | simulated, one density; the peak is where the model holds the bone's top edge |
| Bow piece, worst of four directions (folded) | 226 MPa | 0.49 | simulated, one density |
| Bow body under the M6 pull: left / right / middle | 69 / 68 / 45 MPa | 0.15 / 0.15 / 0.10 | simulated, one density, held by its M4 alone |
| 150 N sideways, down: bones / long link / short link | 218 / 75 / 66 MPa | 0.47 / 0.16 / 0.14 | simulated, one density |
| 150 N sideways, folded: bones / short link / long link | 221 / 135 / 89 MPa | 0.48 / 0.29 / 0.19 | simulated, one density |
| Steel pins, sideways | 97 MPa | 0.09 | simulated, limit 1100 MPa |
| Largest pull on one M6 (knock folded) | 3120 N | 0.27 of an 8.8's proof load | from the solve |
| Cocking 25 000 times, worst spot (bow piece) | 100 MPa | 0.30 | hand calc., scaled from the knock |

**The locked handle, solved again (12-27, after the audit).** In the first contact solve the short link could not turn on pin A0: its mirror plane held the edge of the bore in y, which in the bore's own axes is the turning direction. That took 5230 N mm, and the tongue got 754 N per half instead of 863. Now the edge is held along the pin: 864 N on the lip with the first key, 852 with the final one, no moment on the pin (`balance.json`: forces rebuilt from the displacements, no other case has nodes held that way). The bar presses 0.4 mm farther out on the lip than the even pressure of `body_down` (333 MPa) assumed, so the contact solve governs. The key's held front end takes 0.6 N m, about 2 % of the lip's force.
With the full force and a finer mesh one more spot showed: the second bar's flat top pressed on its own rear end, 409 MPa in the bones and 437 in the key (u 0.95) and still rising with the mesh. Three steps, all in `fe.json`: a dome along the key of R60 (397, still rising), of R120 (260 / 289 / 308, still rising 7 %, bones 12 %), then R120 with a gentle round sideways too, R30 (final). Why the sideways round: the key bends a little and a top that is level sideways leans on the line where the slot's R1 edge round starts. A half-space contact sum (hand calc., load 856 N and tilt fitted to the solve) puts about 510 MPa there, 0.05 mm deep, which no mesh of ours would have shown; with the R30 it is about 260 MPa, 0.35 mm deep, and the same for half or 1.7 times the tilt. Old runs stay in `fe.json` under their own names. Option 6's `tongue_down` had the same wrong support: not valid either.
If the round is milled flatter than drawn, the push goes back towards that line: expect a skin about 0.1 mm deep to bed in once (judgement, not solved), which is what the earlier shapes would have done.

**Not scaled:** with the final key the lip gets 852 N of the statics' 863 per half (1 %, the held front end of the key takes the rest): the tongue at the full force is about 367 MPa, u 0.80.

**Stiffness** (simulated, pins held rigid): the grip end moves 0.49 (left) and 0.47 (right); grip A before it was raised 0.39, option 6 0.31 mm under the knock. Half a millimetre at 400 N, in a load that comes once: the thinner bone doesn't matter. In cocking (120 N) it is about 0.15 mm.

**Front corner of the bow body.** The halves were solved with the corner as first drawn; it was then rounded off (0.6 cm3 less). The metal taken away carried 1 to 8 MPa and the metal behind it at most 17 MPa (read from the same solves), against 69 at the worst spot: not solved again.

**Sideways** the middle of the grip moves 1.1 mm down and 1.6 folded (option 6: 1.0 and 1.4; one side alone, touching faces left out, so high).

**Screw heads.** Option 6 tied each head to its seat by the mean of the mesh nodes, which presses harder where the mesh is finer: the same bow piece gave 226 to 425 MPa. Here the mean is over the area (`tools/fe`, `tie(by_area=True)`).

**The folded lock, solved again.** Earlier solves gave the key 338 to 527 MPa and moved with every mesh. The cause was the support, not the shape: the loads balance to a few N, the whole folded handle was free to turn about the bow's pin, and only the held front face of the key stopped it. It turned 2 to 3 degrees and bent the key's rod. Now the free turn is stopped at one node of the butt (10 to 12 N there) and the springs hold the key at one node: that stop takes a little off the lock: the key passes 464 to 491 N per side to the bone, where the statics (`loads.py`) give 545, so the peaks are scaled by 1.17. The handle turns under 0.1 degree and both meshes agree on how far it moves (0.35 and 0.34 mm). Old runs are kept in `fe.json` as `..._free_to_turn`, marked not valid. Option 6's own `lock_folded` (u 0.47) had the same support, so that number is not valid either. Without friction the wedge pushes the key out with about 100 N, more than the 17 N of springs: friction holds it (part 4).

**Balance warnings** in `fe.json` for bow piece and tongue: nodes on the mirror plane also report the force of the tie or load they belong to, as in option 6. Not proven again here.

## 2. What this task changed on the raised handle
All inside, none of it shows.

| Part | Change | Why |
|---|---|---|
| Bones, outer woods, middle wood | the pocket's front corner is cut past the side plates' sharp corner (R1.5 cutter) | plate and bone touched at the end stop (0.0 mm); now 0.5 |
| Bones | R0.75 along the floor of the side plates' pocket | sharp, it reached 448 MPa (u 0.97) in the knock at one point: where the pocket's lower wall meets the front end of the second bar's slot |
| Key | R0.75 where the rear face of its first bar stands on the rod, both sides | a sharp inside corner; 161 MPa there now. Same cutter as the bones' pocket |
| Key | top of the second bar slightly domed: along the key R120, highest 24.0 mm from pin B; sideways R30, highest 5.9 mm from the middle on each side (0.05 mm lower beside the bones' inner face); its corners R1.5 instead of R2.2 | a flat top pressed on its end and on the start of the slot's round: key 437, bones 409 MPa (u 0.95 and 0.89) and more with a finer mesh |
| Bones | the two rear corners of the second bar's slot R1.5 instead of R2.0 | room for the bar's new corner, with the 0.5 mm the wedge may take up |
| Right bone | hole of the lever pin moved to the pin's new place | it had stayed at the old one: 93 mm3 of pin in solid metal |
| Bow piece | seat block 8.0 wide instead of 8.4 | it rubbed on both bones, and ended in a feather edge (u 0.64 there, now 0.45) |
| Bow piece | R0.5 at the floor of the three M6 head bores | it was drawn sharp: a stressed inside corner gets a round |

The slot's new corners are in the knock (tongue) and sideways solves, not in the others: there the metal beside them carries at most 151 MPa (read from the same solves). New meshes of these parts: `mockup/final/` in `handle.json`'s format. Bow body halves: from `hinge_up/1/result_clean/`, unchanged.

## 3. Fold and gaps
47 positions, exact meshes, key in and out, plus the lever's stroke in five steps down and folded (simulated, `check.json`): only pins in their own holes and screws in their threads overlap.

| Gap | mm |
|---|---|
| Bones to the side plates, only at the down stop | 0.4 (at the round of the pocket's floor), 0.5 elsewhere |
| Woods, key to the side plates, same place | 0.5 |
| Long links to the side plates | 0.8 |
| Folded grip to the cocking arm's sweep, side view | 20 (2 needed) |
| Folded, large hand to the links / to the arm's sweep | 1.1 / 62 |

**Does his milling eat the 0.4?** No. Two milled faces (0.05 each), four pin holes (0.02 each) and the seat filed to fit add up to about 0.25 in the worst case (hand calc., tolerances assumed). The handle was also moved 0.25 and 0.45 mm in every direction: nothing touched.

**Hand** (`ergo/model/judge.py`, model hand, assumed): left 0 of 9 checks failed. **Right: 1 of 9 failed on the standard run, the finger pushes 30.2 degrees sideways against 30.** The same check started from the pose found for the unchanged shape gives 27.3 and 0 failed (`judge_check.json`), and the shape near the finger is the same, so this is the search, not the shape. It does mean there is no margin there: first thing to feel on the mock-up.

## 4. The lever, now lifted to open
Springs 17 N and skin friction 0.6 are assumed; hand calc., `sums.json`.

| Push on the pad | Opens? |
|---|---|
| Down, however hard, even with friction | never |
| Lifting, the way to open | 11 N; hinge_up's sum with its own friction says 13 to 15 |
| Backwards on its front end | only with friction, from 22 N |
| Forwards on its rear end | from 16 N, 10 with friction: needs a nail behind the pad |
| Squeezed sideways while the skin slides up | from 13 N, and the skin must travel 9 to 10 mm with it |
| 400 N knock, handle alone / whole bow | no: 12 / 2 N against 17 N of springs |

The key itself carries nothing in cocking or when jammed down; the seat does. The wedge stays shut by itself above friction 0.07.
**The weak direction:** a hand sliding up towards the hinge now pushes the pad open; on option 5 it pushed it shut. If the mock-up shows the thumb does that, take springs half as strong again (lifting then costs about 17 N).

## 5. Making it
| Part | Stock (7075-T6 unless said) | Finished, mm | Set-ups |
|---|---|---|---|
| Bones, left and right | 20 mm plate, 110 x 150 each | 18.1 / 18.5 thick, 103 x 143 | 3 each: inside face; outside on a plate located by the screw holes; again with the walnut glued in |
| HandleMiddle | **7075-T6**, 20 mm plate, 75 x 45 | 14.9 x 66.5 x 38.2 | 2, and the riser threads on edge |
| HandleLeft, HandleRight | 20 mm plate, 100 x 32 each | 13.0 x 92.6 x 26.0 | 2 each, and the riser threads on edge |
| Bow piece | block 50 x 45 x 35 | 46.6 x 41.2 x 32.3 | 3 |
| Key | 20 mm plate | 28.8 x 39.0 x 17.0 | 2 |
| Links | 20 mm plate, sawn, or 6 and 10 mm | 5.0 (two, cut clamped as a pair) and 8.0 thick | 1 each |
| Lever | the same | 32 x 17 x 4.8 | 2 |
| Woods, cheeks | walnut | fields 7 and 1.5 deep | with the bones |

**Cutters:** flat 10, 6, 3 mm; ball 10 or 8 for the outside; **ball 2 mm for the knurl** (passes at 45 degrees, 4.4 apart, 0.8 deep; border pass last); 3 mm end mill for the rear corners (R1.5) of the second bar's slot; end mill with an R0.5 corner for the M6 bores, the same ball 2 mm, or a 6 mm one, in fine steps for the round top of the key's second bar, half from each side in its two set-ups; **one with R0.75 for the side plates' pocket in the bones and the foot of the key's first bar**. If the slot is cut first, the pocket's round runs out cleanly into it. No T-cutter. Inside corners R1.1 or more in the outlines.

**M6 heads:** the bores are 11 mm, the floor flat to 10. Take the sharp lower edge off the heads with a file (0.3 mm), so they sit flat and not on the round.

| Mass (volumes, simulated) | Option 6 | Grip A before raising | Now |
|---|---|---|---|
| New parts without the bow body | 380 g | 396 g | 375 g |
| All | 621 g | 651 g | **511 g** |

## 6. For the CAD task: what goes, changes, stays
Feature names from the sketch scan of 12-23 and the change logs, not from the open CAD: **read the trees back first.** Rule: old shapes are removed, never erased with a cut. HandleStock is hidden, but HandleLeft, HandleRight, HandleMiddle (and HandleSwivel) take its sketches in context: never suppress it before the three are free of it.

| Part | Goes | Is edited | Stays |
|---|---|---|---|
| HandleStock | nothing at first; its grip sketches once nothing refers to them | Sketch1: the body now ends 21 mm higher, at z 0 (left and right halves at z -3) | Sketch2, the lever's pocket (D2 45 degrees, flips below 42) |
| HandleLeft | the old grip's screw seats and rounds in Sketch2 to 5; **the holes of the three cross M4 that go** | outline ends at z -3; a loft for the sides, the front corner one ellipse 13 x 15, a pocket for the cheek | CrankRelief140 set, `Cut_TensionerCornerRelief`, his Cut-Extrude2, upright M4 |
| HandleRight | the same in Sketch12, 13, 15 to 21, 24, **and the seats of the three M4** | the same, mirrored | CrankRelief140 set, `Cut_TensionerCornerRelief`, upright M4 |
| HandleMiddle | the old grip's features in Sketch1 to 4, 6, 7; **the clear holes of the three M4** | outline ends at z 0 with the tongue in the same sketch; **material 6061-T6 to 7075-T6** | upright M4 holes, lever's room, cross M4 #2 at (-279.29, 12.95) and #4 at (-272.63, 4.45); #6 in front |
| Whole parts | HandleSwivel, TopHandle with their M6x16; M4x30 #1, #3, #5 at (-304.9, -0.2), (-290.3, -13.3), (-304.7, -36.9) with their nuts | | |
| New | | | bow piece, two bones, short link, two long links, key, lever, three woods, two cheeks, spacers |

- **No leftover holes:** the three cross M4 go from all three body parts, hole, seat and nut room.
- **Two cross M4 are enough:** u 0.11 with the side plates resting on the riser, 0.5 on the screws alone (hinge_up's hand calc.). The upright M4 were solved alone, without that help.
- **Recommended:** rebuild the three body parts as clean new trees on copies, same outside references, and compare with the export. Most of each old tree describes the grip that goes away.
- **The bow body halves and cheeks exist only as meshes** (`result_clean`): their loft has to be drawn in the CAD. Check it against the mesh within 0.05 mm at the joint and 0.2 elsewhere.
- **Bones:** `up.py bone_left|bone_right` writes a clean solid (`scratch/handle_grip/solids/`), without knurl and thin line.
- Orders after the go: M4x30 falls from 6 to 3; plate for the parts above (P44 in `docs/procurement/shopping_list.csv`).

## Still open
- 400 N and 150 N are assumed. Springs are not chosen. Wear, a bouncing swing and a drop on a hard floor (2 to 4 kN) are not covered: after a drop look at key and tongue.
- The option 6 worries table still holds; only the lever's direction, the spacing of the screws and the walnut are new.
- Bars' slots in the bones are open to dirt; thin edges at the lever pocket's lip and thumb hollow (0.4 to 0.7 mm) need breaking by hand.
