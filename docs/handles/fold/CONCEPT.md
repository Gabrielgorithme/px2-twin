# The folding rear handle: how it works and how thick each part must be

One handle, two jobs. **Down** it is the pistol grip. **Folded back and up** (150° about one pin) it is what the holding hand pulls against while cocking. It replaces `HandleSwivel`, `TopHandle` and the part of the cheeks below z -24.

Three complete mechanisms are worked out to the same depth on one shared interface. They are block models: mechanics only, no styling, not CAD.

| | 1 Button (`pin`) | 2 Hook (`rocker`) | 3 Pull and turn (`key`) |
|---|---|---|---|
| Release | press an 8 mm steel button with the thumb | lift a thumb tab | pull the grip 8 mm along its slot, turn, let go |
| Metal in the grip | one 12 mm bone | two 5 mm side plates | two 5 mm side plates |
| What locks | a tapered steel pin, 30 mm from the folding pin | a hooked bar, 15 mm from it | a tapered key in a slot, 16.7 mm from it |

**Favourite: 1, the button** (reasons in section 6). Picture: `docs/cards/HANDLE-CONCEPT_three.png`.

Labels: `simulated` comes from the twin's linkage or a finite-element solve, `assumed` is my estimate. Nothing here is measured. Geometry: CAD export `px2_2026-12-22`. Frame B, mm.

## 1. What it must do

| Job today | Done by | Number | In the new handle |
|---|---|---|---|
| Pistol grip | HandleSwivel, lower cheeks | today 97.7 mm clear for the hand, 10° rake, 47 mm wide at the cheeks | 115 mm grip, 102 mm (hook: 101.5) usable, 18° rake, 42 × 32 mm oval; the hand breadth is 96 mm (95th percentile, sourced) |
| Hold the grip in place | nothing: HandleSwivel is a free hinge | - | locked in both positions |
| Cocking handle | TopHandle's loop, 90 mm wide | - | the whole grip, 102 mm, folded |
| Stop for the grip swinging back | TopHandle | - | shoulder on the metal core (1, 2); two-sided key (3) |
| Clamp the rear end together | TopHandle's three M6×16 into HandleLeft, Middle, Right | 3 screws | same three holes, 9 mm base plate, M6×20 |
| Cover the rear end | TopHandle | - | base plate; how much it hides is a design choice |
| Clamp the plate stack low down | cheeks, M4×30 at z -13 | - | screw stays: the cheeks are cut only below z -24 |
| "Slider guide" (SAFE-NEW) | nobody | - | **no job to keep**: it belongs to option C of SAFE-NEW, which was not recommended and never built |

The arm clashes with HandleSwivel today by 58 mm³ at its rear stop (geometry). That clash disappears.

**Room, folded** (geometry, `interface.json`):

| Distance | mm |
|---|---|
| Grip to the arm's whole sweep (rule: 2) | 30.1 |
| Closest fixed part to the sweep: button / hook / key | 3.2 / 23.1 / 21.1 |
| Large hand to the sweep | 63.0 |
| Large hand to the bow | 25.3 |
| Hand to the limb holders, each side | 11.6 |
| Finger room in front of the grip | 53.8 |
| Holding hand to pulling hand, closest | 70.2 |
| Closest the moving handle comes to the bow (at the down stop) | 0.27 |

The folded grip leans 12° back from vertical. It reaches x -446.5 (TopHandle: x -378), so **the bow is 68 mm longer at the rear while cocking**. Under the neck, the web of the hand sits about 13 mm lower than at the very top of the grip.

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

Target u ≤ 0.85. Metal is 7075 (yield 460 MPa, fatigue 338 MPa); pins are stock hardened dowels, the lock pin C45. "Needed" is the size that gives u = 0.85. Margin = 1/u. The knock governs, except where cocking is named. Two of the necks were solved in finite elements; the rest are hand calculations.

### 1 Button
| Part | What loads it | Load | Needed | Chosen | u | Margin | Label |
|---|---|---|---|---|---|---|---|
| neck of the bone | bends between pivot and grip | 55 N m once, 21.5 N m cocking | 7.2 | **12** mm thick | 0.51 | 2 | hand calc. |
| folded stop (shoulder on the bone) | over-folding knock, pressed on the base | 2577 N | 6.2 | **12** mm thick | 0.44 | 2.3 | hand calc. |
| down stop (flat top of the bone) | grip pushed forward or bow resting on it, against HandleMiddle (6061) | 1731 N | 0.5 | **12** mm thick | 0.04 | 26.8 | hand calc. |
| folding pin | lock reaction plus the hand | 2247 N | 3.7 | **8** mm diameter | 0.09 | 11.8 | hand calc. |
| three M6x20 8.8 into today's TopHandle holes | tip the base plate off the rear face | 4360 N each | 3.8 | **6** mm screw | 0.34 | 3 | hand calc. |
| base plate | carries ears or hub to the screws (bent over 15 mm between them) | 2336 N | 1.2 | **9** mm thick | 0.12 | 8.5 | hand calc. |
| neck at the lock-pin hole | same bending, 8 mm hole in 14 mm depth | 55 N m | 10.4 | **12** mm thick | 0.74 | 1.35 | simulated, converged |
| tapered lock pin (C45) | all the turning force, bone to left ear | 1847 N, 717 N cocking | 5.6 | **8** mm diameter | 0.29 | 3.4 | hand calc. |
| left ear at the lock hole | bearing of the lock pin | 1847 N | 1.8 | **7** mm thick | 0.21 | 4.7 | hand calc. |
| left ear beside the folding pin | bent by the lock pin, alone | 55 N m | 2.3 | **7** mm thick | 0.28 | 3.6 | hand calc. |
| ears, sideways | 150 N sideways on the grip | 701 N per ear | 3.6 | **7** mm thick | 0.22 | 4.5 | hand calc. |
| wooden grip at its two M5 sleeves | knock at the grip end, crushing across the grain | 690 N | 8 | **10** mm sleeve diameter | 0.68 | 1.5 | hand calc. |

### 2 Hook (cocking governs the rocker pin)
| Part | What loads it | Load | Needed | Chosen | u | Margin | Label |
|---|---|---|---|---|---|---|---|
| neck of the bone | bends between pivot and grip | 55 N m once, 21.5 N m cocking | 6.6 | **10** mm thick | 0.56 | 1.78 | simulated, converged |
| folded stop (shoulder on the bone) | over-folding knock, pressed on the base | 2577 N | 6.2 | **10** mm thick | 0.53 | 1.9 | hand calc. |
| down stop (flat top of the bone) | grip pushed forward or bow resting on it, against HandleMiddle (6061) | 1731 N | 0.5 | **10** mm thick | 0.04 | 22.3 | hand calc. |
| folding pin | lock reaction plus the hand | 4093 N | 4.6 | **8** mm diameter | 0.16 | 6.1 | hand calc. |
| three M6x20 8.8 into today's TopHandle holes | tip the base plate off the rear face | 4360 N each | 3.8 | **6** mm screw | 0.34 | 3 | hand calc. |
| base plate | carries ears or hub to the screws (bent over 15 mm between them) | 2336 N | 1.2 | **9** mm thick | 0.12 | 8.5 | hand calc. |
| tooth of the rocker | shear and bending, 6 mm long root | 3693 N, 1433 N cocking | 7 | **14.4** mm thick | 0.42 | 2.4 | hand calc. |
| hub at the tooth | bearing on 4.5 mm of flank | 3693 N | 4 | **15** mm thick | 0.23 | 4.4 | hand calc. |
| bar of the rocker | pulled or pushed along, 4 mm off its line | 3693 N | 8.5 | **14.4** mm thick | 0.50 | 2 | hand calc. |
| rocker pin | lock force into the plates | 3693 N | 4.4 | **6** mm diameter | 0.34 | 2.9 | hand calc. |
| side plates at the rocker pin | bearing, two plates | 3693 N | 3.7 | **10** mm thick | 0.31 | 3.2 | hand calc. |
| side plates, sideways | 150 N sideways on the grip | 667 N per plate | 2.4 | **5** mm thick | 0.20 | 5 | hand calc. |
| wooden grip at its two M5 sleeves | knock at the grip end, crushing across the grain | 690 N | 7.7 | **10** mm sleeve diameter | 0.65 | 1.5 | hand calc. |

### 3 Pull and turn (cocking governs the dowels)
| Part | What loads it | Load | Needed | Chosen | u | Margin | Label |
|---|---|---|---|---|---|---|---|
| neck of the bone | bends between pivot and grip | 55 N m once, 21.5 N m cocking | 7.2 | **10** mm thick | 0.61 | 1.6 | hand calc. |
| down stop (flat top of the bone) | grip pushed forward or bow resting on it, against HandleMiddle (6061) | 1731 N | 0.5 | **10** mm thick | 0.04 | 22.3 | hand calc. |
| folding pin | lock reaction plus the hand | 3717 N | 4.5 | **8** mm diameter | 0.15 | 6.8 | hand calc. |
| three M6x20 8.8 into today's TopHandle holes | tip the base plate off the rear face | 4360 N each | 3.8 | **6** mm screw | 0.34 | 3 | hand calc. |
| base plate | carries ears or hub to the screws (bent over 15 mm between them) | 2336 N | 1.2 | **9** mm thick | 0.12 | 8.5 | hand calc. |
| key (tooth between the plates) | bearing on 6 mm of flank | 3317 N, 1287 N cocking | 2.6 | **14.4** mm thick | 0.15 | 6.5 | hand calc. |
| key root | shear and bending, 10 mm wide | 3317 N | 3.4 | **14.4** mm thick | 0.20 | 5 | hand calc. |
| two 5 mm dowels, key to plates | lock force, half each | 1659 N | 3.4 | **5** mm diameter | 0.26 | 3.8 | hand calc. |
| side plates at the pivot slot | bearing on the folding pin | 3717 N | 2.8 | **10** mm thick | 0.24 | 4.2 | hand calc. |
| catch behind the folding pin | keeps the key in when the handle is pulled straight down | 400 N | 0.4 | **5** mm thick | 0.06 | 16.7 | hand calc. |
| side plates, sideways | 150 N sideways on the grip | 667 N per plate | 2.4 | **5** mm thick | 0.20 | 5 | hand calc. |
| wooden grip at its two M5 sleeves | knock at the grip end, crushing across the grain | 690 N | 7.7 | **10** mm sleeve diameter | 0.65 | 1.5 | hand calc. |

- **Finite elements** (CalculiX, two meshes, change 2.8 % and 2.7 %): the peak in both is the notch at the front of the core's flat top, near (-308.7, -23.9). **A rounder notch there is free margin; designers should take it.** Only the knock with the grip down was solved. Folded, the load is on the other edge and is not solved; scaled from the solved case, cocking gives about 132 MPa (u 0.39).
- The key's neck keeps its hand value, 0.61. Its outline is the hook's, which solved at 0.56.
- **Stiffness:** at 100 N the grip end moves 0.22 mm (button) or 0.27 mm (hook, key) by bending of the neck (hand calc.).

**What the hand touches:**
- *Wood with a metal core* (modelled): maple at least 3 mm over the metal, on two M5 screws in Ø10 sleeves. The metal carries everything; the wood sees only 3.5 MPa.
- *All 7075:* the same core, with 7075 scales on the same two screws. Strength is not the limit there. The maple is about 74 to 79 g in these models; solid 7075 of the same shape would be about four times that, so scales must be hollowed.

## 4. How it snaps shut and stays snug

**Same idea in all three:** one solid stop, and one shallow wedge (4° per side) that pushes the handle against it. All gaps are pressed to the same side, so nothing is left to rattle. When something wears, the spring pushes the wedge a little deeper. At 4° the wedge cannot be pushed back out by the load, even greasy (friction 0.08, assumed).

| | Stop when down | Stop when folded | Wedge |
|---|---|---|---|
| 1 Button | flat top of the core on HandleMiddle's cut face, z -24 | shoulder on the outer face of the base plate | tapered nose of the pin |
| 2 Hook | same | same | tooth of the hook in its notch |
| 3 Pull and turn | same flat; the key also locks both ways | the key's own two faces | the key in its slot |

Side play: the folding pin is set to zero play with 0.2 mm bronze or PTFE washers.

| (hand calc. unless noted) | Button | Hook | Pull and turn |
|---|---|---|---|
| Spring | 15 N | 12 N | 40 N, 64 N at full pull |
| Wedge pushes the handle onto its stop with | 68 N | 55 N | 91 N |
| Force at the grip end before anything moves | **14.8 N** | 5.9 N | 11.0 N |
| Release force | about 20 N | about 34 N | about 55 N, 64 N at the end of the pull |
| Wear or garage error the wedge takes up | 0.17 mm | 0.14 mm | 0.14 mm |
| How far it sinks for 0.1 mm | 1.43 mm | 1.43 mm | 0.72 mm |
| Play at the grip end per 0.1 mm, if there were no wedge | 0.46 mm | 0.92 mm | 0.83 mm |
| Play left at the grip end | none | none | 0.15 to 0.4 mm along the slot |
| Wear in 5 000 cycles (assumed wear rate) | 0.003 mm | 0.002 mm | 0.004 mm |

**Six locking principles compared**

| | Tapered pin or button | Back-lock hook | Pull and turn key | Over-centre toggle | Spring ball + wedge | Toothed clamp + lever |
|---|---|---|---|---|---|---|
| Closes one-handed, without looking | yes, clicks on a ramp | yes, clicks | nearly: pull, turn, let go | no, a second lever to close | yes | no, tighten a lever |
| Thumb release without letting go | yes | yes, best place | no button; the hand pulls | awkward | just push | no |
| Stays shut under every load of section 2 | yes, pin in shear | yes, bar in tension | yes; cocking seats it (at most 15.5 N outwards, spring 40 N) | only while the lever stays shut | **no: opens at a set force** | only if tightened |
| Play | none | none | a little along the slot | none, needs adjusting | none until it slips | none |
| Bought parts | dowel, spring | dowel, spring | dowels, 2 springs | catch | ball plunger | clamp lever |
| If the spring breaks | down: weight keeps the grip on its stop. Folded: it can unfold | same | same | lever flaps open | opens | not applicable |
| Verdict | **mechanism 1** | **mechanism 2** | **mechanism 3** | out: slow, bulky | out: not a lock | out: two hands |

The same lock works folded, in a second hole, notch or slot. **Safety habit for all three: hear the click and tug the folded handle before pulling the lever.** An unlatched handle would swing down with the string loaded.

**Bought parts** (all stock; prices not listed as quoted are assumed at a few euros):

| Part | Source | Price |
|---|---|---|
| Ø8×40 dowel, ISO 8734 (cut to length in the garage) | RS France 0270681 | €0.885 each, quoted |
| Spring assortment, 200 pieces | KS Tools 970.0010 (hellopro.fr), or Bricomarché | from €12.27 before tax, quoted |
| Ø5 and Ø6 dowels, M6×20 8.8, M5 screws, washers | Amazon.fr | assumed |
| Ready-made tapered plunger, instead of making the pin | norelem 03089, Kipp K0359 | size and price could not be read; a similar norelem 03096-J is €15.14 before tax |

The button's tapered nose is the one awkward part: there is no turning in his shop and the dowel is hard. Either grind 4° on a C45 pin in a drill, about ±0.1 mm, which the wedge absorbs, or buy the plunger.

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
| New: button / hook / key (block models, core not lightened) | **299 / 297 / 299** |

## 6. Good, bad, favourite

| | Good at | Bad at |
|---|---|---|
| **1 Button** | largest locking radius, so the smallest force (1847 N in a knock, against 3693 and 3317); firmest hold; easy to machine: plates and round holes; simplest to understand | an ear with the second hole sticks out 38 mm behind when down; only 3.2 mm to the arm's sweep (rule 2); button on the left only; the ear's end just enters the folded hand's space (34 mm² seen from the side) |
| **2 Hook** | thumb falls on the tab; most compact; easiest to hide | notches must be precise; small locking radius; the bar drops about 4 mm into the web of the hand |
| **3 Pull and turn** | no button at all; your pull drives the key deeper; no separate stops | two motions and up to 64 N; a little play along the slot; needs a small catch, or a straight 98 N pull opens it |

**Favourite: 1.** It holds hardest with the least force, and its critical features are round holes. **Runner-up: 2**, better in the hand, but it relies on precise notches at half the radius. 3 is kept for its clean look. None is dropped, and since all share the interface, the lock of one can go with the shape of another.

**Assumed, to keep in mind:** the knock (400 N), sideways (150 N), aiming (100 N) and yank (300 N) loads; friction 0.08 to 0.15; wear rate; stress factor 1.5 in hand calculations; finger thickness 28 mm. The knock sets nearly every thickness: at 460 N the button's neck reaches u 0.85.

**What a cardboard, wood or printed mock-up would settle:**
1. Is the folded grip comfortable to pull against, and does the wrist hold?
2. Do 18° of rake and a 42 × 32 mm oval suit his hand?
3. Does his thumb reach the button or the tab without letting go?
4. Does the button's ear bother him, at rest or folded?

## For the design tasks

Keep: the folding pin at (-334, -16), 150°, the three M6 holes, the z -24 cut, 2 mm to the sweep, and the thicknesses above. Free: every outline, the grip's shape, windows, wood or metal.

- `interface.py` / `interface.json`: the shared interface, loads and room checks (`clear_of_bow`, `sweep`, `hand_zone`).
- `mechanisms.py`: the three block models and their clash checks (down, folded, every 5° between). Result: no clash; the hook shows 0.91 mm² of nominal wedge contact.
- `model/`: STEP in both positions, GLB, and the design JSON for the renderer. The STEP has a square block for the wood; the GLB has the oval.
- `sizing.py`, `fe_check.py`: the numbers. `picture.py`: his picture.
- `render.py design.json out_dir`: eight stills and a fold animation, same cameras and light for everyone; the format is in its docstring. `--today` draws the present rear end.

Run each with `C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/<script>`, in that order.
