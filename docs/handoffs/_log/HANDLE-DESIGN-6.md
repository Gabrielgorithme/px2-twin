# HANDLE-DESIGN-6, session 1 (2026-12-26)

## Option 5's bow piece solves
Its three bow cases rest the plate on the bow on the side chosen by hand. Its own foot moments (loads.py) are -62.1 N m at 185 degrees, -41.6 at 35, +44.8 at 240. By the sign rule used here, all three rest on the wrong end. In option 6 the wrong end gave a support that pulls (2.06 kN towards the bow, 240 degrees), and the right end one that pushes. Option 5's bow piece values (u 0.24, 0.55, 0.67) were not solved again, so don't compare with them.

## Bow piece, 240 degrees, in order (simulated, one density)
| Shape and support | u |
|---|---|
| first shape, wrong end | 1.205 |
| ears higher, outside round still short, wrong end | 1.035 |
| ear's top round and outside round complete, wrong end | 0.485 |
| same shape, right end | 0.363 |

Shape and support were changed separately: 1.205 to 0.485 is the shape, 0.485 to 0.363 the support.

## Dead ends
- `links.ear_full()` opened the outline by 1.5 mm and so removed the thin round at the ears' top; the ear is now added back after it.
- OpenCASCADE refuses to round the ear's foot (tiny edge at the top): it is drawn as a loft (`foot_bead`), 2 mm into the ear, its top 0.4 mm below the ear's.
- The mesher stops with "ScaledJac" at full high-order optimisation: `HOO = 1` in fe.py.
- Side push: ties must not share nodes with each other or with the mirror plane ("ERROR in cascade").

## For the CAD list (today's parts, read from the sketch scan)
- `HandleStock` is hidden, out of the BOM, and must not be suppressed: HandleLeft, HandleRight and HandleMiddle hang on its sketches in context.
- Own features: Left has Sketch2 to 5, the CrankRelief140 set, Sk_TensionerCornerRelief, his Cut-Extrude2; Right Sketch12, 13, 15 to 21, 24 and its CrankRelief140 set; Middle Sketch1 to 4, 6, 7.
- Go away: screw M4x30#5, HandleSwivel, TopHandle, the M6x16 screws. The lever pocket's wall is HandleStock Sketch2 D2, 45 degrees; it flips below 42.

## Worries, planned answers (1 to 11)
1 threaded dowels and set screws; 2 same for all four pins; 3 aluminium spacers, drawn; 4 pad at 14.3 mm in a thumb hollow, drawn; 5 red paint; 6 cam 27 mm across, R2.0 on the hand's side, drawn; 7 grease rule; 8 seat filed at assembly; 9 one central tongue, long links cut as a pair; 10 glue on the crank pin, threadlocker; 11 flexible epoxy, cheeks too.

# Session 4 (2026-12-26)
- The solids of session 3 passed `check.py` with the back of the middle wood missing: the check looks for overlaps, not for missing material. The cut `box(-420, -200, -303, 60)` in `links.core()` was meant for the lock's room and now ends at z -60. Look at the page from behind after any change of `core()`.
- Where the balance warnings come from: bow cases, the residual minus the overlap of FIX0 and FIX3 is always 5.35 % of FIX1 (the middle screw's tie). FIX1 + FIX2 + FIX3 equal the load within 2 N in all five. Tongue: FIX0 + FIX1 + FIX7 + FIX8 equal it.
- Folded solves: rigid turn 0.6 to 3.8 degrees, elastic part 0.26 mm at most. The short link is a force there, so nothing stops the turn before the key does.
- `check.corners`: the 2.03 mm2 "tongue" item is a hole between two test outlines; the solid is full at (-312, 0, -20). The key's rod had a real sharp corner at (-300, -32.5), now R1.2 with 0.33 mm2 of metal added.
- Page test: `scratch/logs6/view.py` (Playwright on the installed Chrome): before / new, wood switch, sizes and fold all change; the only browser error is the missing tab icon (favicon.ico).
