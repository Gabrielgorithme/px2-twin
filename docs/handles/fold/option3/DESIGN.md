# Option 3: the rear end redrawn around the handle

One handle with a metal spine, wood on both sides and a hidden lock under the thumb. Lowered it is the grip; folded it closes the back line of the bow.

| Down | Folded |
|---|---|
| ![](pictures/rear34_down.png) | ![](pictures/rear34_folded.png) |

Motion: `pictures/motion.gif`; the lock inside: `pictures/lock_motion.gif`; today's rear end: `../pictures/today/`. Real shapes: `model/*.step`, made by `build.py` from named round dimensions. No CAD was touched.

## The bow's language, in five lines
1. Long, shallow curves that end in a short straight; no circles for their own sake.
2. Edges broken small (1 to 2 mm) on metal, rolled over on wood where a hand lies.
3. Windows are three- or four-sided with large rounds, and follow the outline at an even rim.
4. Lines run down and back; the back face leans with TopHandle, the toe is cut in flat facets.
5. Black, bare aluminium and wood meet on one swept line; the scalloped loop stays in front, untouched.

## What was drawn
- **Spine:** two 7075 halves split down the middle, a metal line visible all round the grip. A flare at the top runs into the unchanged cheeks; folded, it is the shelf that stops the hand.
- **Grip:** a plain oval without finger grooves, because palm and fingers swap sides when it is folded.
- **Cover:** one 7075 part with the hinge's wheel; it replaces TopHandle and uses the same three M6 holes.
- **Cheeks above z -24: not slimmed.** The M4x30 cross bolts (|y| 15.6 to 18.4) and the riser's M4x18 (|y| 13.5) sit there. The slimming is all in the flare.

| Grip, 50 mm down (geometry) | Today | Option 3 | A hand likes |
|---|---|---|---|
| Width | 47.1 mm | **28.1 mm** | 25 to 40 |
| Depth | 37.8 mm | 39.2 mm | |
| Around | 151 mm | **111 mm** | 100 to 125 |

Between 30 and 90 mm down: 27.3 to 28.1 wide, 111 to 114 around. Room for the hand 102.5 mm (hand 96). Fold angle 150 degrees. Folded, the hand has 25.3 mm to the bow and 2.1 mm to the cover. Added parts 340 g, about the same as the 343 g removed (geometry).

## The lock: Thumb ledge
**Why this one and not Pull and turn:** one thumb, one move, few parts, and a hand sliding toward the hinge pushes it shut; Pull and turn needs two hands and has the most play. Squeeze bar opens under a palm at about 50 N.
- A 6 mm steel bar crosses both halves and drops into a notch of the wheel, one notch per position. Its 6 degree wedge takes up 0.23 mm of play (geometry).
- **New here:** the arm runs hidden between the halves, so there is no side cover and the pull is central.
- Slide the ledge 6.5 mm forward, about 30 to 32 N (hand calc., greased). 105 N of hand toward the hinge pushes it shut with 36 N (geometry). A shot throws it with 6 N against 10 N of spring (hand calc.).
- A red mark under the ledge is covered only when the bar is home.
- **Half-locked zone** (catalogue's engine, simulated): 2.5 to 3.7 mm short at the grip's end, both positions, edges 0.2 mm, friction 0.08 to 0.15. There it can hold and then slip, from 0.65 N m. At friction 0.3 up to 12 mm short, but it holds no more than 2.3 N m. The spring finishes the last part by itself (0.34 N m at friction 0.15 against 0.31 of weight): **a small margin, grease it and look for the red.**

## Strength
7075, yield 460 MPa, target u 0.85. Load: 400 N knock at the grip's end, 55.4 N m (assumed). Cocking is 23.6 N m with the bow's weight, a jammed lever 35.2 (33.1 + 2.1); both are the same picture x 0.43 and x 0.64.

| Part, case | Peak | u | Label |
|---|---|---|---|
| Handle half, folded, knocked further | 229 MPa | **0.50** | simulated, +2.9 % between meshes, before the pocket's floor round (215 after it, one mesh) |
| Handle half, folded, pulled open (cocking's way) | 219 MPa | **0.48** | simulated, one density |
| Handle half, lowered, knocked rearward | 233 MPa | **0.51** | simulated, +0.4 % between meshes |
| Neck under the bow's lower corner: lowered / folded, knocked further / folded, pulled open | 210 / 132 / 136 MPa | **0.46** / 0.29 / 0.30 | simulated, +2.0 / +1.6 / +0.9 % between meshes |
| Cover, down / folded, back face held | 186 / 182 MPa | **0.40 / 0.40** | simulated, not converged (+16 / +18 %), wheel edge then R0.8, now R2 |
| Cover held only by its screws (worst case, screws loose) | 394 MPa in one sharp spot, 285 at 1 mm | **0.86**, 0.62 | simulated, not converged (+28 %), wheel edge then R0.8 |
| Steel lock bar, bending | 281 MPa of 370 | **0.76** | hand calc. |

- **Cover:** tightened screws keep it closed up to 172 N m (concept, hand calc.), so the held case is the normal one. The sharp spot is where the R3 foot beside the middle screw stops square: **blend it in the CAD and solve again.** Without the foot it was 497 MPa.
- **Bow's lower corner** (the catalogue's weak spot, 575 MPa on two 4 mm plates): 210 MPa here at worst. The walls are 6.6 mm, the corner has R5 and the pocket for the wheel has an R3 floor round (6 mm ball end mill). **Keep that round:** with a sharp floor the same spot passed yield (469 MPa, still rising). The halves' highest stress is now inside, at the window under the wood; the tails see about 107 MPa (one density).
- Both tails must touch the cover together within 0.1 mm: finish them in one clamping. One half alone would see twice the stress: 458 MPa folded and 467 lowered (scaled), at yield (460). So the bar has to bear on both halves too.
- Thinnest metal: neck walls 6.6 mm (concept 6.5), cover 12 mm across the screws (concept 12); lightly loaded skins 1.3 to 1.5 mm. Wood 3.5 mm or more (geometry).

## Clearances (geometry, 58 poses against 71 bow parts)
Arm's sweep to the folded handle 28.6 mm, to the cover 20.2 mm (limit 2). Folded handle to the bow 1.6 mm in side view. No overlap over 0.5 mm³ in any pose.

## Making it
3-axis only, about 16 to 18 set-ups (estimate): halves 2 + 2, cover 4, bar 2, arm 2, ledge 1 to 2, wood 2 + 2. Nine made parts. Bar from 6 x 6 key steel, garage work.

## Good and bad
- **Good:** the slimmest grip that still covers the metal; nothing sticks out at the side; the halves stay at u 0.51 or less in both positions when they share the load.
- **Good:** one-thumb release that a sliding or pressing hand shuts, never opens.
- **Bad:** right thumb only, and folded the ledge sits at the little finger's end: turn the hand round, or use the other one, to lower the grip; the wedge must be fitted by hand and can stick after a hard slam; the halves have curved outsides, the longest milling of this kind.

## Still open
- Thumb reach is assumed: try a wooden mock-up. Sideways play 0.25 to 0.5 mm at the grip's end (hand calc., catalogue).
- Not drawn: the two springs (4.5 mm outside, 0.55 wire, about 12 coils, 945 MPa, hand calc.), the screw from arm to bar, two dowels between the halves.
- A stuck wedge frees when the grip is nudged against its stop.
