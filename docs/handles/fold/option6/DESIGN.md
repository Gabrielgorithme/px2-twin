# Option 6: the same handle with a smaller linkage, and a bow body that flows into the grip

> **Draft, 2026-12-26.** `@NAMES@` are results still missing. The shape described here has not been rebuilt or checked since the notch fix.

Gabriel's picks stand: his wood on two metal bones, Swing links, ball-mill finish. Changed on 12-26: the linkage behind the grip, the part above the grip, and the worries. **Nothing is in the CAD, nothing is built.** To look at it: `C:/PX2work/scratch/handle_3d/page_v2/`. Sizes: `links.py` (`DIM`), `dims.json`. Results: `numbers.json`, `loads.json`, `fe.json`. The STEP pair (`bodies.py` writes it) is about 55 MB a file and stays in `scratch/handle_fold/opt6/`.

## 1. The linkage
**The idea:** grip down, the lock had to hold 74 N m on a cam behind the grip. That fixed the cam's size. Now a small tongue of the bow body reaches down between the two bones and a second bar of the key hooks under it, out of sight. The cam only holds the folded grip.

| What you see, grip down (geometry, side view) | Before | New |
|---|---|---|
| Everything behind bow and grip | 3159 mm2 | @AREA@ |
| One long link | 1590 mm2 | @LINK@ |
| Stands out behind the bow's face | 38.7 mm | @OUT@ |
| Cam across | 45.0 mm | @CAM@ |
| Cam inside a large hand's room | 112 mm2 | @HAND@ |

## 2. The part above the grip
**What it is:** three parts in his CAD, HandleLeft, HandleRight and HandleMiddle. Today they are the whole rear handle. What stays is their upper end, round the three black screws and the lever's pocket; the grip below goes away. Option 5 cut it flat, 47 mm wide over a 29 mm grip.

**New:** the grip's ovals run on upwards into the body, so the 47 mm narrows to the grip in one curve. Two maple cheeks lie in shallow pockets, their upper border one line that carries on the grip's. The page switches between wood and plain metal. **Recommended: with wood**, it reads as one handle; without it the same solids are simply not pocketed.

The front lower corner keeps today's outline (the earlier trial bit a notch out of it).

@CHECKS@

## 3. The worries
| # | Worry | What was done |
|---|---|---|
| 1 | Can't be opened again | Pins B, B0 are dowels with an M5 thread inside: glued with Loctite 641 and stopped by an M3 set screw; screw out, pull with an M5 screw and a tube |
| 2 | Pins walk out | All four are fixed in their link the same way: glue, and a set screw on a small flat (@SCREW@) |
| 3 | Bones screwed onto wood | Three aluminium spacers, 10 mm round, faced to 8.40 mm together; the wood core has room round them |
| 4 | Thumb pad sticks out | Pad at 14.3 mm from the middle, 0.1 mm under the long link's face, in a thumb hollow in the wood |
| 5 | Looks locked, isn't | Red paint on the left bone where only the lever at home covers it. The stretch where it can fool you: 1.0 to 3.25 mm short when down (was 3.0 to 6.0), 0.75 to 2.0 folded (was 1.0 to 2.25) (simulated, flat) |
| 6 | Cam digs into the hand | Cam @CAM@ across, edge on the hand's side rounded R2.0 |
| 7 | Key runs dry | Grease at assembly and every 500 shots; the key comes out through no. 1 |
| 8 | Key doesn't sit right first time | Short link's seat and the tongue's lip are milled 0.1 mm proud and filed until the key drops home: the wedge itself only takes up 0.035 mm |
| 9 | One side carries it all | Down: one tongue in the middle, so both bones share it by the bar. Folded: both long links' holes and cam notches are cut clamped as a pair, checked with marker ink |
| 10 | Small things shake loose | Loctite 641 on the crank pin, medium threadlocker on every screw, paint line on the heads |
| 11 | Outer wood lifts | Slightly flexible knife-handle epoxy on 120 grit, grain along the grip; the same for the two cheeks |

**Left for the wooden or printed mock-up:** thumb force with cold hands and gloves (@THUMB@); springs against dirt, nose up (@SPRINGS@); a hand sliding to the hinge (@HANDGAP@ mm left for a large one); skin in the last 20 degrees of closing down; finger near the trigger while swinging down; thin wood at edges and screw holes, now the cheeks too; rattle. In metal: rub two greased 7075 scraps before cutting the key.

## 4. Strength
Knock 400 N at the grip end (assumed, once), limit 460 MPa for 7075, target u 0.85. Sideways 150 N at mid-grip (assumed). Cocking 25 000 times, limit 338 MPa.

@STRENGTH@

@PLAY@

## 5. Making it
| | Before | New |
|---|---|---|
| New metal parts for the fold | 8 | 8, the same ones, smaller |
| Set-ups for them | about 18 | about 18, plus six tapped M3 holes from the links' edges (drill press) |
| Bow body (3 parts) | cut off flat | redrawn: tongue on HandleMiddle, narrowing sides and a cheek pocket on Left and Right (ball end mill, from the outside) |
| Wood | core, 2 outer | the same plus 2 cheeks |
| Bought | dowels 8x18 (2), 8x28 (2), 6x22, 4x16; M4; M6x20 (3), M5x20 (3); 2 springs | 8x28 with an M5 thread; three aluminium spacers 10 mm; six M3 set screws more |
| Mass of what is new, bow body left out | 406 g | @MASS@ |

Inside corners R1.1 or more in every metal outline (`check.py`): @CORNERS@.

## 6. For the CAD task: what goes, changes, stays
From the sketch scan of 12-23 and the change logs, not from the open CAD: **read the trees back first.** Rule: old shapes are removed, never erased with a cut.

**How the parts hang together:** HandleStock is hidden and out of the BOM, but HandleLeft, HandleRight, HandleMiddle (and HandleSwivel) take its sketches in context. Never suppress or delete it before the three are free of it.

| Part | Goes | Is edited | Stays |
|---|---|---|---|
| HandleStock | nothing at first; the sketches only the old grip uses, once nothing refers to them | Sketch1 (outline of body and grip): its grip half ends at the bow body | Sketch2: the lever's pocket. Its D2, 45 degrees, is the wall; it flips below 42 |
| HandleLeft | screw seats and rounds of the old grip among Sketch2 to 5 | outline by HandleStock Sketch1; one loft for the narrowing sides, one pocket for the cheek | CrankRelief140 set, `Cut_TensionerCornerRelief`, his Cut-Extrude2 |
| HandleRight | the same among Sketch12, 13, 15 to 21, 24 | the same, mirrored | CrankRelief140 set, `Cut_TensionerCornerRelief` |
| HandleMiddle | the old grip's features among Sketch1 to 4, 6, 7 | Sketch1: ends flat at z -21, the tongue drawn in the same outline | the M4 screw holes, the lever's room |
| Whole parts | HandleSwivel, TopHandle, screw M4x30#5, their M6x16 screws | | |
| New parts | | | bow piece, two bones, short link, two long links, key, lever, wood, cheeks, spacers |

**Recommended: rebuild HandleLeft, HandleRight and HandleMiddle as clean new trees on copies**, same outside references (lever pocket, crank reliefs, the tensioner's corner, screw holes), and compare with the export. Most of each old tree describes the grip that goes away, and all three take their first outline from one shared sketch; cutting it shorter feature by feature would leave the dead operations he doesn't want.

## Still open
- The 400 N knock and the 150 N sideways are assumed; springs are not chosen; wear is not simulated.
- A hard swing that bounces is not tested.
