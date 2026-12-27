# LEVER-RING: the mid arm's screw clear of the trigger pocket, the crank pin better held

## Why
Milling review of 12-27 (`C:/PX2work/scratch/mill_all/plates/DESIGN.md` parts 1 to 3, `lever.png`, `midarm.png`, `changes.json`), after Gabriel's "very clever part that do their jobs excellently and are as easy to machine as they could be".
- **Fault:** on the right mid arm the rear M3 tie screw's head recess breaks into the trigger pocket: a slit of about 0.5 x 2 mm with a knife edge, the head 0.17 mm inside the pocket.
- **Gain:** the crank pin bends across an empty 1.05 mm gap on each side of the mid arm (hand calculation 581 MPa at 645 N). A 7 mm ring, 0.95 high, round the hole on each cocking arm's inner face guides the mid arm sideways and brings the pin to about 465 MPa. Closing the hole on the outside keeps the pin from walking out; the recess for a pin head that no longer exists goes.

## Inputs to use, not re-derive
- That folder (read only); `git grep -n -i "PlateMidarm\|PlateArm\|crank pin" -- docs/established docs/handoffs`; the lever's loads in `px2_twin/effort/rows.json`

## Lock lines
`run2/lock/6_solidworks.md`: the feature that makes the shape is corrected, named round dimensions, copies first, backup. Geometry that buys margin and is not much harder to cut is done without asking, shown after.

## Files
- Change in his CAD: `PlateMidarmV2`, `PlateMidarmV2_M` (one screw's place), `PlateArm`, `PlateArm_ M` (ring, closed hole, old recess), the crank pin's length; `SliderBody_OutPlateV2` pair: the old sear stop's 3 mm hole, only if nothing uses it; shopping list and screw lists if a length changes; change record with its line in `classification.json`
- Must not change: **the outer step at the hinge stays** (the review's flat outer face leaves a 1.9 mm hinge end with twice the pressure: refused by the coordinator); every other file (hashes); lever kinematics; the twin's numbers

## Steps
1. CAD read-back of each claim. If one is wrong, say so and drop it.
2. Solve on Winder: arms, ring and pin, old against new, at the worst cocking load, side load on the grip, and the lever snapping back (`run2/lock/7_order_and_later.md`, 12-16). Pin material and limit from its row. u 0.85.
3. Clearances through the whole lever swing, with the carriage moving, trigger, nut, inner plates, folded and open.
4. Can the pin still be put in and taken out with the hole closed on the outside? Order of assembly in two lines.
5. Apply, check fits, 0 errors. One picture old against new, no codes.

## Done when
The screw's recess has at least 1.5 mm of metal round it, the pin's stress is lower than today, nothing touches through the swing, 0 rebuild errors.

## Size and budget
- Size: 3 agent-hours. Test budget: 10 min. Memory class: medium. needs_sw: edit. Audit tier hint: full

## Swarm
Yes, until 1 January (`run2/lock/2_build.md`). One heavy calculation on this PC at a time, the rest on Winder.

## Out of scope; stop and park if
A visible outline would change beyond one screw head's place.

## Work done ahead
A subagent works ahead on this task since 12-27 18:45: `C:/PX2work/scratch/ahead/LEVER-RING/` (`AHEAD.md`, read only for you). If the page is there, start from it: check its shape against the live CAD and its loads and solves against their sources, then apply; don't solve again what holds. If it isn't there yet, begin with the CAD read-back and look again. Its numbers count only once you have checked them.

## Split, 12-27 19:00 (wins over the lines above)
SolidWorks was reserved 70 % of its time by tasks that were calculating. So this task doesn't open SolidWorks: it ends with the exact shape, margins old against new, clearances, and one edit script per change in `docs/cad/LEVER-RING/` (reads the live geometry back first and stops if it isn't what the design assumed; corrects the feature that makes the shape, named round dimensions; reads the result back). `SMALL-EDITS-CAD` runs the scripts. The CAD read-back steps above become checks inside the script; geometry here comes from the newest export and records.

## With the other changes (12-27, `C:/PX2work/scratch/ahead/TOGETHER/AHEAD.md`)
- With 0.1 mm of side gap instead of 1.05 a side push on the grip can reach the carriage. Give that side force; GUIDE-PAD halved the front pad's rim on 12-27 and checked it at an assumed 50 N. If the force is higher, solve the rim.
- PlateArm: LEVER-MAGNET may move the hand bar's screw in it. One shape, one swing check for both.

## Bench walk of the body (12-27, `C:/PX2work/scratch/ahead/BENCH-BODY/AHEAD.md`; check it)
- The closed holes are the only thing that keeps the crank pin in: give each closed end a small punch hole (about 1.5 mm), or the pin can never be driven out. The lever's pivot pin has no keeper either: the same closed holes in the two arms, if it works (BODY-PINS looks at all four pins; agree with it).
- The lever's hubs cover the trigger stop bolt and the bushes at every angle: a scallop of about R2.35 in each hub would uncover the bolt with the lever fully open only. Include it if hub strength allows.

## The work ahead is complete (12-27, `C:/PX2work/scratch/ahead/LEVER-RING/AHEAD.md`; check it, newer than the lines above)
- Its shape: ring R3.5 up to 6.55 from the middle with one flat at 2.84 for the stow step's wall, hole closed outside with a 1.5 punch hole, pin 24 long, mid arm's screw moved 5.7 to part (-16.5, 17.5).
- **Snapping back, the crank hole's edge is still over yield: 511 MPa of 460 (926 today), one mesh.** Do the finer mesh there through the shared Winder queue. If it stays over 0.85, geometry first (edge round or relief at the hole's mouth, longer ring), before calling it an accepted dent.
- **Side push:** with the ring a push on the grip reaches the carriage more (100 N: 60 N, 31 today); GUIDE-PAD's 50 N covers about 50 N on the grip. At 150 N the mid arm's rear eye reaches about 540 MPa (hand calculation). Say which side push cocking really gives (hand force limit 120 N along the pull), and give the rear eye more metal if it falls short.
- The ring gives the pin almost nothing (4 %); the gain is the arm's hole. Don't sell it as a stronger pin.
- Hub scallop and closed pivot holes: not here (BODY-PINS).
