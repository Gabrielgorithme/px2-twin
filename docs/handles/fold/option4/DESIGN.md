# Option 4: Bolster

![down](pictures/rear34_down.png)

**The idea.** Built like a good knife. Two aluminium plates run in one piece from the folding pin to the end of the grip. Where the web of the hand sits they stay bare metal (the bolster); below a slanted line they thin to 3 mm and carry maple. The plate edges show as two silver stripes. No finger grooves.

**Why this one.** The metal that carries the load is also the shape you see, and the hand still holds wood. The other two: all milled metal (cold, looks like a rifle part) and one long wooden tool handle (its neck is thin wood, just where the lock needs room).

![today and the directions](pictures/directions.png)

## How it locks
![lock](pictures/cutaway.gif)

A flat bolt (yellow) slides between the plates into a notch in the fixed hub: one notch down, one folded. Push the pad on the left side 6 mm away from the hinge with the thumb, swing the handle, let go: two springs shut it. Taken from the catalogue's *Thumb bolt*, with four changes: bolt turned 4° further down, 5 mm longer fit in its grooves, grooves with a 1 mm corner radius, plates 7 mm instead of 6. As on its card, with 6 mm plates, the wall would yield (u 1.39, simulated).

- **Snug:** the 4° slopes take up the play. On the loaded side 0.05 mm is left at the end of the grip, and the bolt can sink 1.8 mm further as it wears (geometry).
- **Slip zone:** if you pull when the grip is still **2.5 to 3.65 mm short of home**, the bolt can hold on its edge and then let go (corners 0.2 mm; 2.55 to 3.4 with 0.1 mm). It can let go from 0.75 N·m, at the very start of the pull (simulated outline, friction assumed). Below 2.5 mm it slides home.
- **Home mark:** yellow behind the pad is covered only when the bolt is home. In the slip zone the bolt is still 4.5 mm out. See yellow: not locked.
- **A hand sliding to the hinge** (105 N) meets the shelf, and pushes the pad shut, not open (35 N, hand calc.).

## The hand
| | Value | Aim |
|---|---|---|
| Oval | 30 mm wide, about 41 deep, 112 to 121 mm round | 42 × 28, 95 to 117 |
| Room for four fingers | 99.5 mm | 96 (large hand) |
| Rake | 18° | 18° |
| Grip to trigger, clear | 16.9 mm | about 20 (assumed) |
| Shelf that stops the hand | stands out 8 mm | |
| Folded hand to the bow / to the arm's path | 25 / 73 mm | |

Geometry, on the drawn shapes. Nothing measured.

## Strength
400 N knock at the end of the grip (assumed). Yield 460 MPa, target u 0.85 or less.

| Part and load | Knock, MPa | u | u cocking 23.6 N·m | u lever stuck 33.1 | Label |
|---|---|---|---|---|---|
| Plate, grip down, knocked rearward, worst at the front of the bolt's groove | 328 | **0.71** | 0.42 | 0.43 | simulated, two meshes (+10.0 % between them) |
| Plate, folded, knocked open (cocking pulls this way), worst in the bolt's groove | 301 | **0.65** | 0.38 | 0.40 | simulated, two meshes (+0.1 % between them) |
| Plate, folded, knocked further (stop and neck at the bow's corner), worst at the stop's root | 216 | **0.47** | 0.28 | 0.28 | simulated, one density |
| Hub, down, worst foot of the notch | 199 | **0.43** | 0.25 | 0.26 | simulated, one density |
| Hub, folded, worst foot of the folded notch | 204 | **0.44** | 0.26 | 0.27 | simulated, one density |

The two plates share the load. If only one stop screw touches, that plate takes it all: 433 MPa, u 0.94 (hand calc. from the solve).

Hand calc.: bolt 0.60, groove walls in bearing 0.83 (against the 250 MPa guideline), all screws 0.32 or less, thumb force 29 to 35 N (`sums.json`).

## Room and making
- Nothing touches: locked in both positions, bolt opening, and every 5° of the swing. Smallest gap to the bow while swinging 0.29 mm. The arm's path stays 28 mm from the handle and 22 from the hub (rule: 2).
- Wood over or beside the bolt: 3.7 mm or more.
- 380 g, of which 272 g moves; today's parts weigh 343 g.
- About 11 set-ups on the 3-axis: mount 3, plates 4 (wood contoured with them), bolt 2, pad 1, core 1. Inside corners R1.5 or more in side view, except two small kinks on the plate's upper edge at the bow's lower corner (near x -320, z -14 and x -309, z -24): drawn sharper than the shop rule of R1.1, to be opened to R1.5 in the CAD; the groove's floor R1.
- Bought from stock: shoulder screw 8 × 25 (M6) and thin nut, dowels Ø5 and Ø6, two springs, three M6×20, two M5 through screws, two M5 grub screws, maple.
- The two folded-stop screws are set together, within 0.1 mm, then glued: one screw alone would take its plate to u 0.94.

## Good and bad
1. **Good:** few parts, metal at the hinge and wood in the hand, one thumb push, and a sliding hand shuts the lock.
2. **Bad:** the pad is on the left only (right-handed); folded, the other hand has to open it.
3. **Bad:** it must be checked by eye (yellow), and dirt can keep the bolt from closing by itself. A slip near home is possible.

**Not settled:** the trigger room and the shelf need a wooden mock-up in Gabriel's hand; spring force and friction are assumed.

Files: solids `model/bolster_down.step`, `bolster_folded.step`; dimensions `shapes.py`; checks `checks.json`, `slip_zone.json`, `fe_check.json`, `sums.json`; fold and arm `pictures/motion.gif`.
