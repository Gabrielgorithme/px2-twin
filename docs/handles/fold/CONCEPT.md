# The folding rear handle: how it works and how thick each part must be

One handle, two jobs. **Down** it is the pistol grip. **Folded back and up** (150° about one pin) it is what the holding hand pulls against while cocking. It replaces `HandleSwivel`, `TopHandle` and the part of the cheeks below z -24.

Three complete mechanisms are worked out to the same depth on one shared interface. They are block models: mechanics only, no styling, not CAD.

| | 1 Button (`pin`) | 2 Hook (`rocker`) | 3 Pull and turn (`key`) |
|---|---|---|---|
| Release | press a button 3.6 mm with the thumb | lift a thumb tab 3.3 mm | press a thumb pad 3.5 mm, pull the grip 8 mm along its slot, turn, let go |
| Metal in the grip | one 12 mm bone | two 5 mm side plates | two side plates, 6.5 mm at the neck, 5 mm inside the wood |
| What locks | a tapered steel pin, 30 mm from the folding pin | a hooked bar, 14.5 mm from it | a tapered key in a slot, 16.7 mm from it |

**Favourite: 1, the button** (reasons in section 6). Picture: `docs/cards/HANDLE-CONCEPT_three.png`.

**Changed after the two audits (12-24).**
- First audit: none of the three locks seated as written, and the base plate was too short above its screws. All were redrawn.
- Second audit: the catch of 3 was fixed to a tilting strip and jammed in its hole; the wood of 1 left no room for the yoke; some solids in the STEP and GLB files had lost their holes; the plates of 3 were too thin; the inside corner on the bow was sharp. All are redrawn and checked again.
- **The checks are stricter now.** `mechanisms.py` moves the parts as 3D bodies, tilting ones and wood included, and refuses to write a solid whose volume is not the drawn one.

**The designs use Hook 3, not the hook drawn here** (section 4, "The hook for the designs").

Labels: `simulated` comes from the twin's linkage or a finite-element solve, `assumed` is my estimate. Nothing here is measured. Geometry: CAD export `px2_2026-12-22`. Frame B, mm.

## 1. What it must do

| Job today | Done by | Number | In the new handle |
|---|---|---|---|
| Pistol grip | HandleSwivel, lower cheeks | today 97.7 mm clear for the hand, 10° rake, 47 mm wide at the cheeks | 115 mm grip, 102 mm (hook: 99.5) usable, 18° rake, 42 × 32 mm oval; the hand breadth is 96 mm (95th percentile, sourced) |
| Hold the grip in place | nothing: HandleSwivel is a free hinge | - | locked in both positions |
| Cocking handle | TopHandle's loop, 90 mm wide | - | the whole grip, 102 mm (hook: 99.5), folded |
| Stop for the grip swinging back | TopHandle | - | shoulder on the metal core (1, 2); two-sided key (3) |
| Clamp the rear end together | TopHandle's three M6×16 into HandleLeft, Middle, Right | 3 screws | same three holes, base plate 9 mm thick, 12 mm across the screws, M6×20 |
| Cover the rear end | TopHandle | - | base plate; how much it hides is a design choice |
| Clamp the plate stack low down | cheeks, M4×30 at z -13 | - | screw stays: the cheeks are cut only below z -24 |
| New: a hand sliding along the folded grip must never push the release open | - | 25 to 34 N is enough on the hook (section 4) | button yes; pull and turn yes, as long as the pad is not pressed; **hook as drawn here no**, Hook 3 yes |
| "Slider guide" (SAFE-NEW) | nobody | - | **no job to keep**: it belongs to option C of SAFE-NEW, which was not recommended and never built |

The arm clashes with HandleSwivel today by 58 mm³ at its rear stop (geometry). That clash disappears.

**Room, folded** (geometry, `interface.json`):

| Distance | mm |
|---|---|
| Grip to the arm's whole sweep (rule: 2) | 30.1 |
| Closest fixed part to the sweep: button / hook / key | 3.2 / 24.6 / 21.1 |
| Large hand to the sweep | 63.0 |
| Large hand to the bow | 25.3 |
| Hand to the limb holders, each side | 11.6 |
| Finger room in front of the grip | 53.8 |
| Holding hand to pulling hand, closest | 70.2 |
| Closest the moving handle comes to the bow (at the down stop) | 0.27 |

The folded grip leans 12° back from vertical. It reaches x -446.5 (TopHandle: x -378), so **the bow is 68 mm longer at the rear while cocking**. Under the neck, the web of the hand sits about 13 mm lower than at the very top of the grip, and the metal behind it still reaches 3 mm (hook, key) to 7 mm (button) further down: the designs have to round that.

The bow's outline used for these checks is solid metal, cut at 13 heights. Until 12-24 it had lost the middle of wide parts. All checks use the solid outline. **A part near the middle of the bow (about 7 mm each side) finds the z -24 flat only from x -308 to -296**, where HandleMiddle is; the cheeks have it all along.

## 2. Loads

| Case | Turning load at the folding pin | Label |
|---|---|---|
| Cocking, peak (lever at 95°, 88.4 N on the lever at most) | 15.8 N·m | simulated |
| Same stroke scaled to his 120 N limit: **used for fatigue, 25 000 cycles** | **21.5 N·m** | simulated, scaled |
| Lever stuck, 120 N at the worst angle | 33.1 N·m | simulated geometry |
| Aiming, 100 N any direction | 9.1 N·m | assumed |
| Bow weight on the grip, 19.5 N | 0.91 N·m, onto the down stop | simulated mass |
| Shot's jerk (× 3) | 11.9 N·m | assumed |
| **Knock, 400 N at the grip end, once, no yield** | **55.4 N·m** | assumed |
| Sideways, 150 N at mid-grip | 13.6 N·m | assumed |
| Lever yanked with the grip still down, 300 N | 44.9 N·m (1701 N where the arm hits the grip) | assumed pull |

Two results shape everything:

1. **Cocking always tries to unfold the handle.** The spec asked for a solid stop, not the latch, to take the cocking load. A plain stop cannot: it only blocks the other direction. So the *locking part itself* is made solid (8 mm steel or 14 mm aluminium) and is loaded **across** its release direction. The spring only keeps it in place and never carries the pull.
2. **The lever yanked with the grip down does not open the lock.** The arm hits the top front corner of the grip and presses it onto its stop, with less than the knock load. Bare maple would dent there (about 15 MPa against 10), so the metal core must reach that corner, or the corner is trimmed.

**Wrist:** if the lever is pulled square, the holding wrist sees 19.1 N·m, against 17.0 at today's loop (simulated). That is too much to hold comfortably with the wrist alone (assumed), today as well. Pulling the hands towards each other brings the torque on the lock to 6.4 N·m or less, for up to 134 N of pull.

## 3. Parts and thicknesses

Target u ≤ 0.85. Metal is 7075 (yield 460 MPa, fatigue 338 MPa); folding pin, rocker pin and dowels are stock hardened dowels; the lock pin and the key's catch pin are C45, unhardened. "Needed" is the size that gives u = 0.85. Margin = 1/u. The knock governs, except where cocking is named. Necks, hubs and the button's left ear were solved in finite elements; the rest are hand calculations.

### 1 Button (the thumb governs the yoke)
| Part | What loads it | Load | Needed | Chosen | u | Margin | Label |
|---|---|---|---|---|---|---|---|
| neck of the bone | bends between pivot and grip | 55 N m once, 21.5 N m cocking | 7.2 | **12** mm thick | 0.51 | 2 | hand calc. |
| folded stop (shoulder on the bone) | over-folding knock, pressed on the base | 2577 N | 6.2 | **12** mm thick | 0.44 | 2.3 | hand calc. |
| down stop (flat top of the bone) | grip pushed forward or bow resting on it, against the cut face (6061) | 1497 N | 2.3 | **12** mm thick | 0.16 | 6.2 | hand calc. |
| folding pin | lock reaction plus the hand | 2247 N | 3.7 | **8** mm diameter | 0.09 | 11.8 | hand calc. |
| three M6x20 8.8 into today's TopHandle holes | lowered grip knocked rearward: the plate tips about its top edge, 6.4 mm from the screws | 3557 N each | 3.6 | **6** mm screw | 0.31 | 3.3 | hand calc. |
| threads in the bow's parts, 12 mm deep | the screw's tightening force (the knock adds less) | 9000 N each | 7.9 | **12** mm of thread | 0.56 | 1.8 | hand calc. |
| base plate across the screws | bent by the push at its top edge | 10341 N | 9.3 | **12** mm thick | 0.51 | 2 | hand calc. |
| neck at the lock-pin hole | same bending, 8 mm hole in 14 mm depth | 55 N m | 11.5 | **12** mm thick | 0.82 | 1.22 | simulated, converged |
| lock pin (C45, tapered) | all the turning force, bone to left ear, 3.1 mm lever | 1847 N, 717 N cocking | 5.7 | **8** mm diameter | 0.31 | 3.2 | hand calc. |
| bone at the lock pin | bearing, pressed hardest at its left face | 1847 N | 6.7 | **12** mm thick | 0.47 | 2.1 | hand calc. |
| left ear at the lock hole | bearing of the lock pin, 3 mm deep | 1847 N | 1.5 | **3** mm of pin in the ear | 0.41 | 2.4 | hand calc. |
| left ear beside the folding pin | bent by the lock pin, alone and 2 mm off its middle | 55 N m | 2.8 | **7** mm thick | 0.34 | 2.9 | hand calc. |
| left ear, lowered: inside corner on the bow, R4 | bent by the lock pin, which it carries alone | 1847 N | 6 | **7** mm thick | 0.73 | 1.38 | simulated, converged |
| left ear, folded | same load at the second hole | 1847 N | 7 | **7** mm thick | 0.84 | 1.18 | simulated, converged |
| ears, sideways | 150 N sideways on the grip | 701 N per ear | 3.6 | **7** mm thick | 0.22 | 4.5 | hand calc. |
| yoke | carries the thumb's push 36 mm across to the pin | 35 N | 2.4 | **3** mm thick | 0.53 | 1.9 | hand calc. |
| wooden grip at its two M5 sleeves | knock at the grip end, crushing across the grain | 690 N | 8 | **10** mm sleeve diameter | 0.68 | 1.5 | hand calc. |

### 2 Hook (cocking governs the rocker pin)
| Part | What loads it | Load | Needed | Chosen | u | Margin | Label |
|---|---|---|---|---|---|---|---|
| neck of the bone | bends between pivot and grip | 55 N m once, 21.5 N m cocking | 7.1 | **10** mm thick | 0.60 | 1.66 | simulated, converged |
| folded stop (shoulder on the bone) | over-folding knock, pressed on the base | 2577 N | 6.2 | **10** mm thick | 0.53 | 1.9 | hand calc. |
| down stop (flat top of the bone) | grip pushed forward or bow resting on it, against the cut face (6061) | 1497 N | 0.5 | **10** mm thick | 0.04 | 25.8 | hand calc. |
| folding pin | lock reaction plus the hand | 4210 N | 4.7 | **8** mm diameter | 0.17 | 6 | hand calc. |
| three M6x20 8.8 into today's TopHandle holes | lowered grip knocked rearward: the plate tips about its top edge, 6.4 mm from the screws | 3557 N each | 3.6 | **6** mm screw | 0.31 | 3.3 | hand calc. |
| threads in the bow's parts, 12 mm deep | the screw's tightening force (the knock adds less) | 9000 N each | 7.9 | **12** mm of thread | 0.56 | 1.8 | hand calc. |
| base plate across the screws | bent by the push at its top edge | 10341 N | 9.3 | **12** mm thick | 0.51 | 2 | hand calc. |
| tooth of the rocker | shear and bending, 6 mm wide root | 3810 N, 1479 N cocking | 7.3 | **14.4** mm thick | 0.43 | 2.3 | hand calc. |
| hub at the tooth | bearing on 4.2 mm of flank | 3810 N | 4.4 | **15** mm thick | 0.25 | 4 | hand calc. |
| hub at the foot of the folded notch | pulled between the notch and the folding pin's hole | 3810 N | 8.9 | **15** mm thick | 0.51 | 1.97 | simulated, converged |
| hub, lowered: inside corner on the bow, R4 | bent by the rearward knock | 3810 N | 9.2 | **15** mm thick | 0.52 | 1.91 | simulated, converged |
| bar of the rocker | pulled or pushed along, 7.3 mm off its line | 3810 N | 9.5 | **14.4** mm thick | 0.56 | 1.8 | hand calc. |
| rocker pin | lock force into the plates | 3810 N | 4.5 | **6** mm diameter | 0.35 | 2.8 | hand calc. |
| side plates at the rocker pin | bearing, two plates | 3810 N | 3.8 | **10** mm thick | 0.32 | 3.1 | hand calc. |
| side plates, sideways | 150 N sideways on the grip | 667 N per plate | 2.4 | **5** mm thick | 0.20 | 5 | hand calc. |
| wooden grip at its two M5 sleeves | knock at the grip end, crushing across the grain | 690 N | 7.7 | **10** mm sleeve diameter | 0.65 | 1.5 | hand calc. |

### 3 Pull and turn (cocking governs the dowels and the strip)
| Part | What loads it | Load | Needed | Chosen | u | Margin | Label |
|---|---|---|---|---|---|---|---|
| neck of the bone | bends between pivot and grip | 55 N m once, 21.5 N m cocking | 12.2 | **13** mm thick | 0.80 | 1.25 | simulated, converged |
| folding pin | lock reaction plus the hand | 3717 N | 4.6 | **8** mm diameter | 0.16 | 6.3 | hand calc. |
| three M6x20 8.8 into today's TopHandle holes | lowered grip knocked rearward: the plate tips about its top edge, 6.4 mm from the screws | 3557 N each | 3.6 | **6** mm screw | 0.31 | 3.3 | hand calc. |
| threads in the bow's parts, 12 mm deep | the screw's tightening force (the knock adds less) | 9000 N each | 7.9 | **12** mm of thread | 0.56 | 1.8 | hand calc. |
| base plate across the screws | bent by the push at its top edge | 10341 N | 9.3 | **12** mm thick | 0.51 | 2 | hand calc. |
| key (tooth between the plates) | bearing on 5 mm of flank | 3317 N, 1287 N cocking | 3.1 | **14.4** mm thick | 0.18 | 5.4 | hand calc. |
| key root | shear and bending, 10 mm wide | 3317 N | 3.4 | **14.4** mm thick | 0.20 | 5 | hand calc. |
| two 5 mm dowels, key to plates | lock force, half each | 1659 N | 3.5 | **5** mm diameter | 0.28 | 3.5 | hand calc. |
| side plates at the pivot slot | bearing on the folding pin | 3717 N | 2.8 | **13** mm thick | 0.18 | 5.5 | hand calc. |
| catch pin (C45), plate to hub | keeps the key in when the handle is pulled straight down, 2.7 mm lever | 400 N | 3.3 | **5** mm diameter | 0.24 | 4.2 | hand calc. |
| catch pin's hole in the hub | bearing, pin 2.5 mm deep in a 7.2 mm hole | 400 N | 0.5 | **2.5** mm of pin in the hub | 0.16 | 6.2 | hand calc. |
| hub's rim outside that hole | torn out by the catch pin, 2.5 mm of metal in the pull's direction | 400 N | 0.4 | **2.5** mm of pin in the hub | 0.12 | 8.4 | hand calc. |
| hub, lowered | the key presses one side of its slot | 3317 N | 7.4 | **15** mm thick | 0.42 | 2.38 | simulated, converged |
| hub, folded | the key presses one side of its slot | 3317 N | 7.3 | **15** mm thick | 0.42 | 2.4 | simulated, converged |
| catch strip (see-saw) | thumb's push, 25 mm each side of its middle | 25 N | 1.9 | **2** mm thick | 0.73 | 1.4 | hand calc. |
| side plates, sideways | 150 N sideways on the grip | 667 N per plate | 2.4 | **5** mm thick | 0.20 | 5 | hand calc. |
| wooden grip at its two M5 sleeves | knock at the grip end, crushing across the grain | 690 N | 7.7 | **10** mm sleeve diameter | 0.65 | 1.5 | hand calc. |

- **Base plate, shared by all three designs.** A lowered grip knocked rearward tips the plate about its **top** edge, so the distance from the screws to that edge carries everything. As first drawn it was only 1 to 2 mm: more than 10 kN per screw, against 11.7 kN that an M6 8.8 can hold. Two mistakes caused it. The riser's outline at |y| 24 had been cut out of the whole width, although the riser is only in the way outside |y| 20.5. And the screws were drawn 1.3 mm too high.
  - Now the plate reaches z 22.2 inside |y| 20.5, 7 mm above the screws, and is 12 mm thick there. Result: 3560 N per screw in the knock (tipping 68 N·m, the worst of both positions and directions). Cocking gives less than a third of that.
  - Tightened to about 9 kN each (assumed), the screws keep the plate closed up to 172 N·m. **8.8 screws are enough. Tighten them; do not shorten the plate's top edge.**
  - The holes in his parts are 5.2 mm and 20 mm deep in the CAD; the screws use 12 mm. The thread length itself is not in the CAD export (assumed).
- **Finite elements** (CalculiX, 400 N knock, two meshes each): button's neck 376 MPa, u 0.82 (+2.6 % between meshes); button's left ear, lowered 334 MPa, u 0.73 (+0.2 % between meshes), folded 388 MPa, u 0.84 (+2.4 % between meshes); hook's plates 278 MPa, u 0.60 (-0.4 % between meshes); hook's hub, lowered 241 MPa, u 0.52 (-1.3 % between meshes), folded 233 MPa, u 0.51 (+0.7 % between meshes); key's plates 368 MPa, u 0.80 (+1.7 % between meshes); key's hub, lowered 193 MPa, u 0.42 (+0.3 % between meshes), folded 192 MPa, u 0.42 (+0.4 % between meshes). The necks peak in the inside corner above the lock.
  - **The tightest spot of all is the button's left ear, folded:** u 0.84, at the inside corner where the ear meets its foot, above the folding pin (x -337, z -2, drawn R1.5). It meets the target with nothing to spare: design 1 should give that corner R4 or more, after checking the room to the folded grip and the arm.
  - **The key's side plates are now 6.5 mm at the neck** and pass: u 0.80 (at 5 mm: 1.04). From 44 mm off the folding pin outwards, inside the wood, they are milled down to 5 mm in one step. At the neck the metal is 28.4 mm wide.
  - **The corner on the bow (x -320, z -14) is now round:** an R4 relief, 8 mm end mill, in the hub of 2 and 3 and in both ears of 1. The left ear carries the lock pin alone and is the one solved. The right ear has the same relief but is **not solved**. The lock pin sits on the left only, so the twist it causes puts most of the folding pin's force on the left ear as well, against the lock's force; the right ear gets little (hand calc.). The solve leaves that force out, so the left ear's u is on the high side.
  - The slot of the key's hub has an R1.5 foot, and the key's tip is rounded to match: sharp, it did not converge.
  - Hub and ears are held where the base plate starts (above z -5, ahead of x -327). The screws' own give is not in it.
- **The button's pin is held by the left ear only**, so it presses its hole unevenly: about 5 times the average pressure at the left face, a little backwards at the right. That one-sided load is in the solve. The first version spread it evenly and read too low.
- What was done about it: the inside corner of the neck now has a 5 mm radius, 1.4 mm deep under the flat, and the button's neck is 2 mm deeper round the pin. **Keep both.** The radius takes the front of the flat, so the button's 12 mm core lands on only about 3 mm of HandleMiddle (x -298.5 to -295.6). That is enough (u 0.16).
- **Folded position: not solved on its own for the necks.** The parts are linear and the lock uses the same hole, so the same load turned round gives the same stresses. Cocking is 39 % of the knock. The folded stop's shoulder is a hand calculation.
- **Hand values use a stress factor of 1.5, which may be low at the shoulders.** The hook's and button's shoulders have at least 3 mm inside radius for that reason. With a tight corner (factor about 2.5) the hook's would reach u 0.88: keep the radius.
- **Stiffness:** at 100 N the grip end moves 0.22 mm (button), 0.27 mm (hook) or 0.21 mm (key) by bending of the neck (hand calc.).

**What the hand touches:**
- *Wood with a metal core* (modelled): maple on two M5 screws in Ø10 sleeves. The metal carries everything; the wood sees only 3.5 MPa.
  - **The oval does not cover the metal everywhere in these models.** The top corners of the metal stand up to 5 mm out of the oval over the first 30 mm of the grip, in all three. Below that, the button's bone has at least 5 mm of wood over it, but the edges of the side plates (hook, key) just reach the surface. The designs have to trim the metal there or let it show.
- *All 7075:* the same core, with 7075 scales on the same two screws. Strength is not the limit there. The maple is 72 / 58 / 75 g in these models (button / hook / key); solid 7075 of the same shape would be about four times that, so scales must be hollowed.

## 4. How it snaps shut and stays snug

**Same idea in all three:** a shallow wedge, 4° per side, that a spring pushes home. In 1 and 2 it presses the handle against one solid stop; in 3 the key's two sides press against each other. When something wears, the wedge sinks a little deeper. At 4° the load cannot push it back out, even greasy (friction 0.08 holds up to 4.6°, assumed).

| | Stop when down | Stop when folded | Wedge |
|---|---|---|---|
| 1 Button | flat top of the core on HandleMiddle's cut face, z -24 | shoulder on the outer face of the base plate | tapered nose of the pin, 3 mm into the left ear |
| 2 Hook | same (the plates also reach the cheeks) | same | one side of the tooth: the far side when down, the near side when folded |
| 3 Pull and turn | the key's own two sides (1 mm of air above the handle) | the key's own two sides | the key in its slot |

**How each one works**
- **1 Button.** The lock pin sits in the metal core and enters the left ear from inside. A yoke on the right side ties it to a push rod beside the neck. The rod's button stands 4.4 mm proud on the left. Pressing it 3.6 mm frees the pin and leaves the button 0.8 mm proud, so the thumb follows all the way. A 0.9 mm wire spring sits under the button (11 mm of room, 7.4 pressed, 5.8 when solid). The ear holes sit 0.1 mm past the stop position, so the taper always pushes towards the stop. **The yoke moves 3.6 mm to the right with the pin, so its pocket in the right wood half is open to the outside:** closed, only 1.5 mm of wood would be left. The yoke sits 5 mm below the surface when locked and 1.5 mm below when pressed, above the hand. A design may cover it with a thin plate.
- **2 Hook.** Each side of the tooth is an arc whose centre is 2.6 to 3 mm off the hook's pin. That keeps the wedge at 4° everywhere, although the tooth swings. The two notches are different: each touches one side only and leaves 0.45 mm on the other, with a 1.5 mm radius at the foot. Behind the tooth the bar stays 1.9 mm off the hub.
- **3 Pull and turn.** The slot in the plates is 1.1 mm longer than needed, so the key touches first. A 5 mm catch pin goes 2.5 mm into a 7.2 mm hole of the hub, which leaves 1.1 mm all round for the key to settle.
  - **The catch pin is loose in its strip.** The strip is a see-saw that tilts 7.9°; the pin stays square in its hole. The strip has a 4.4 mm hole round a 3 mm neck of the pin, with 0.8 mm of free height under a clip. When the thumb presses the pad 3.5 mm, the strip takes up that height, then lifts the pin 3.1 mm: 0.6 mm clear of the hub.
  - Two small pull springs sit outside the plates. A light spring under the pad (not drawn, size not chosen) pushes the pin back in.
  - **Nothing stops the swing** while the grip is still pulled: it is let go when the key finds its slot.
  - The catalogue's "Pull and turn 2" (thumb hook, walls that stop the swing, 6 mm of pull) is a second way to release the same lock. It was not taken over: its hook is at u 0.88, and freeing this catch was the smaller change.

**Checked on the drawn shapes** (`mechanisms.py`, `seat_check`, down and folded):

| | Button | Hook | Pull and turn |
|---|---|---|---|
| Touches first | the taper | the tooth's correct side | the key's sides |
| Wedge angle where it touches | 4.0° | 4.0° | 4.0° |
| Room to sink before anything else touches | 1.6 mm | 1.5 mm | 1.0 mm |
| Play left at the grip end | none | none (0.02 mm, the check's step) | 0.15 to 0.4 mm: the key rocks by the slot's clearance |

Side play: the folding pin is set to zero play with 0.2 mm bronze or PTFE washers.

| (hand calc.) | Button | Hook | Pull and turn |
|---|---|---|---|
| Spring | 22 N under the button; half reaches the pin, which rubs because the push is 36 mm beside it | 12 N at the tooth | 40 N, 62 N at full pull |
| Wedge pushes the handle onto its stop with | 53 N | 55 N | 91 N |
| Force at the grip end before anything moves | **11.5 N** | 5.7 N | 11.0 N |
| Release force | about 30 N | about 34 N | pad about 20 N, then pull up to 62 N |
| Wear or garage error the wedge takes up | 0.11 mm | 0.10 mm | 0.14 mm |
| How far it sinks for 0.1 mm | 1.43 mm | 1.43 mm | 0.72 mm |
| Play at the grip end per 0.1 mm, if there were no wedge | 0.46 mm | 0.95 mm | 0.83 mm |
| Wear in 5 000 cycles (assumed wear rate) | 0.002 mm | 0.002 mm | 0.004 mm |

**Overlap check** (`path_check`, 3D bodies, overlaps above 0.5 mm³ listed):

| Pose | Button | Hook | Pull and turn |
|---|---|---|---|
| Locked, down and folded | none | none | none |
| Latch opening in ten steps, down and folded | none | none | none |
| Pulling 8 mm in ten steps, down and folded | - | - | none |
| Swinging, latch open, every 5° | none | none | none |
| Parts that stay together | none | none | none |

- Against the bow, each posed part's side view is compared with the bow's outline over the same width (above 0.6 mm²).
- Not covered: the strip on its post (3), drawn flat on flat, must be rounded there; springs under the button, hook and pad are not drawn; between two steps nothing is checked; the button's pin climbing its ramp is not simulated.
- The check does find faults: with the yoke's pocket as before it reports 619 mm³ of yoke in the wood, and with the catch pin fixed to its strip 12 mm³ in the plate.

**The hook for the designs: Hook 3** (`cards/fix_hook3` in the handle catalogue, `C:/PX2work/scratch/handle_catalogue`). It is the independently checked version of mechanism 2; it is not redrawn here.
- **The pad opens away from the hinge**, through a small lever: a hand sliding towards the hinge pushes it shut. A thumb dragged towards the grip's end, with nothing pulling, still opens it with about 17 to 25 N (hand calc., catalogue).
- The tooth is a V in a V notch: both sides touch, no stops to set. Price: 0.2 to 0.6 mm of play at the grip end, as loose as its two pins are (hand calc., catalogue).
- Weakest spot: the disc at the foot of the folded notch, u 0.90 (simulated in 2D, catalogue), over the 0.85 target until the edge below is stopped short.
- **Left to do when it is drawn:** more than 0.4 mm of metal under the lever pin's hole; a clip on that pin; round the pad's front edge; stop the broken disc edge 2 mm above the notch foot (u back to about 0.84).
- The sums and pictures of mechanism 2 in this file are for the hook drawn here.

**Six locking principles compared**

| | Tapered pin with button | Back-lock hook | Pull and turn key | Over-centre toggle | Spring ball + wedge | Toothed clamp + lever |
|---|---|---|---|---|---|---|
| Closes one-handed, without looking | folding: clicks by itself on a ramp. Going down: keep the thumb on the button until it stops, then let go | **yes, clicks by itself both ways** (the tooth slides on the round hub) | yes: once turned a little, let go; the key slides on the hub and drops in | no, a second lever to close | yes | no, tighten a lever |
| Thumb release without letting go, grip down | yes | yes | yes, but the thumb presses while the hand pulls | awkward | just push | no |
| Same, folded | turn the hand thumb-down first | same | same | no | just push | no |
| Stays shut under every load of section 2 | yes, pin in shear | yes, bar pulled or pushed along | yes; the catch holds a straight pull of 400 N | only while the lever stays shut | **no: opens at a set force** | only if tightened |
| Play | none | none | a little | none, needs adjusting | none until it slips | none |
| Bought parts | dowel, C45 bar, spring | 2 dowels, spring | dowels, 3 springs | catch | ball plunger | clamp lever |
| If the spring breaks | down: weight keeps the grip on its stop. Folded: it can unfold | down: the tooth can drop out, weight keeps the grip on its stop. Folded: the hook lies on top of the hub and stays by its weight, but don't rely on it | can come out | lever flaps open | opens | not applicable |
| Verdict | **mechanism 1** | **mechanism 2** | **mechanism 3** | out: slow, bulky | out: not a lock | out: two hands |

**Folded, the holding hand has its thumb at the top**, away from the release. All three releases lie outside the 96 mm of a large hand. To fold the handle down, the same hand takes it again thumb-down at the neck, presses and swings, and ends up holding the pistol grip. The thumb has at least 50 mm of free room there, and 17 mm (button) or 14 mm (hook) from its middle to the cheek when the grip is down (geometry).

**Can a sliding hand open it?** The string is loaded while the handle is folded, so this matters most.
- Button: no. It is pressed sideways, square to the way a hand slides. The designs should still give it a low rim.
- Hook: **yes, as drawn here; Hook 3 cures it.** The tab opens towards the hinge, exactly where a hand slides, and stands 3 mm proud, 6 mm beyond the hand. 25 to 34 N opens it when nothing is pulling (hand calc.). At the end of the stroke, greasy, about 34 N would do, and the hand pushes that way with about 49 N (hand calc. on a similar hook in the catalogue study).
- Pull and turn: no, while the pad is not pressed. The catch blocks the pull.

**Safety habit for all three: hear the click and tug the folded handle before pulling the lever.** An unlatched handle would swing down with the string loaded.

**Bought parts** (all stock; prices not listed as quoted are assumed at a few euros):

| Part | Source | Price |
|---|---|---|
| Ø8×40 dowel, ISO 8734 (cut to length in the garage) | RS France 0270681 | €0.885 each, quoted |
| Spring assortment, 200 pieces | KS Tools 970.0010 (hellopro.fr), or Bricomarché | from €12.27 before tax, quoted |
| Ø5 and Ø6 dowels, C45 or silver steel bar Ø5, Ø6, Ø8, 2 and 3 mm steel strip, M6×20 8.8, M5 screws, washers | Amazon.fr | assumed |
| Ready-made tapered plunger, instead of making the pin | norelem 03089, Kipp K0359 | size and price could not be read; a similar norelem 03096-J is €15.14 before tax |

**Awkward to make.** Button: the pin's taper, because there is no turning in his shop; file 4° on a C45 pin held in a drill, about ±0.1 mm. The two tapered holes in the ear are milled. Hook: the arcs of the tooth and notches are plain outlines for the 3-axis mill, but both must match within about 0.1 mm, which is all the wedge absorbs.

## 5. What changes on his parts

| Part | Change |
|---|---|
| HandleSwivel, TopHandle, one M4×30 | gone |
| HandleLeft, HandleRight | cut flat at z -24; everything above unchanged |
| HandleMiddle | tip cut flat at z -24 (2 g). It stays aluminium: it is the down stop |
| Tensioner and its corner | unchanged |
| Screws | three M6×16 become M6×20 |

| Mass, g | |
|---|---|
| Goes away: swivel 95.7, TopHandle 81.7, cheeks 80.2 + 79.5, screw 4.0, tip 2.0 | **343** |
| New: button / hook / key (block models, core not lightened) | **314 / 286 / 312** |

## 6. Good, bad, favourite

| | Good at | Bad at |
|---|---|---|
| **1 Button** | largest locking radius, so half the force (1847 N in a knock, against 3810 and 3317); a sliding hand cannot open it; no play; firm hold | most small parts in the lock (pin, yoke, rod, button); the tightest margins: left ear when folded u 0.84, × 1.18, neck u 0.82, × 1.22; going down it does not click by itself; an ear sticks out 38 mm behind; only 3.2 mm to the arm's sweep (rule 2); the yoke shows on the right |
| **2 Hook** | one moving part; clicks by itself both ways; no play; nothing sticks out | **a sliding hand can open it when folded, as drawn here** (Hook 3 not); twice the force on a small radius; tooth and notches must match within 0.1 mm; lightest hold, 5.7 N at the grip end; the bar takes 2.5 mm of grip length |
| **3 Pull and turn** | your pull drives the key deeper; strongest spring | three actions (press, pull, turn) and up to 62 N; most parts, now with a small clip on the catch; a little play stays; nothing stops the swing; side plates u 0.80 |

**Favourite: 1, the button.** Folded, the string is loaded, and the button is the only one with no play that a sliding hand cannot open. It also works with half the force. The price is more small parts and a tail behind the pivot. **Runner-up: 2, the hook.** It shuts by itself both ways with one moving part. It would come first if the pad of Hook 3 proves safe and easy to reach on a mock-up. 3 is kept for its firm seat. None is dropped, and since all share the interface, the lock of one can go with the shape of another.

**Assumed, to keep in mind:** the knock (400 N), sideways (150 N), aiming (100 N) and yank (300 N) loads; friction 0.08 to 0.15; wear rate; stress factor 1.5 in hand calculations; finger thickness 28 mm. The knock sets nearly every thickness: at 403 N the button's ear reaches u 0.85, at 416 N its neck.

**What a cardboard, wood or printed mock-up would settle:**
1. Is the folded grip comfortable to pull against, and does the wrist hold?
2. Do 18° of rake and a 42 × 32 mm oval suit his hand?
3. Does his thumb reach the button or the tab without letting go, and is turning the hand over natural when folded?
4. Does the button's ear bother him, at rest or folded?

## For the design tasks

Keep: the shapes that make each lock seat (arcs, notches, clearances; run `mechanisms.py` again after a change), the 5 mm inside corner of the neck, the R4 relief at the bow's lower corner (hub and ears), the pockets in the wood, the base plate's top edge and 12 mm thickness, the folding pin at (-334, -16), 150°, the three M6 holes, the z -24 cut, 2 mm to the sweep, and the thicknesses above. Free: every outline, the grip's shape, windows, wood or metal.

- `interface.py` / `interface.json`: the shared interface, loads and room checks (`clear_of_bow`, `sweep`, `hand_zone`). `tests/test_handle_fold_interface.py` guards the solid outline.
- `mechanisms.py`: the three block models and their clash checks (down, folded, every 5° between). It also checks what each lock touches first, the wedge angle there and the play. Results: section 4.
- `model/`: STEP in both positions, GLB, and the design JSON for the renderer. Every STEP solid (both positions) and every GLB body is within 0.5 % (asserted; worst 0.04 %) of its drawn volume. Hub and ears are drawn up to the base plate: they are **one piece** with it. The STEP has a square block for the wood; the GLB has the oval.
- `sizing.py`, `fe_check.py`: the numbers. `picture.py`: his picture.
- `render.py design.json out_dir`: eight stills and a fold animation, same cameras and light for everyone; the format is in its docstring. `--today` draws the present rear end.

Run each with `C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/<script>`, in that order.
