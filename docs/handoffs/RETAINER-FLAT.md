# RETAINER-FLAT: yes to a flat foot, two 5 mm pins and a thicker back; one pin no

## Result (session 1, 2026-12-28)
Status: ready.
- **Yes: flat underside, 6 mm riser hole, two 5 x 12 steel pins per side in blind holes, back of the post 3 mm thicker, flat edge.** Per bow: 6 M3, their nuts and washers go; 18 holes become 12.
- **Today's part is over yield at the foot in an ordinary shot:** 415 MPa of 276 (simulated, two meshes, +4.5 %), 499 in the worst dry fire (one mesh). Small and in compression, so it dents rather than snaps
  (reasoned, not solved). Earlier studies left out the screws' clamp. What 415 assumes is under Numbers.
- **New part, worst dry fire (1540 N, cushion guessed at its hardest), no help from friction:** post foot 214 MPa, u 0.78 (three meshes, 199 to 214); loaded pin hole 231 MPa, u 0.84 (second mesh 227); riser web at the pin 292 MPa, u 0.63. Ordinary shot: foot 149 MPa, u 0.57.
  The post's top moves 0.07 mm instead of 0.26.
- **One pin: no.** The limb pushes 7 to 9 mm beside the post's axis; friction alone would have to stop the turning: u 1.58 in a shot, 2.47 in a dry fire (friction 0.10, 6.5 kN); still 1.02 and 1.53 at 9 kN.
- **Flat edge: yes.** The metal under the front holder's screw grows from 4.5 to 7.35 mm and the solves above have it.
- 7075 isn't needed. Nothing to buy: the pins are cut from the 5 x 36 already on the list.
- Nothing is in the CAD. Picture: `docs/retainer_flat/old_new.png`.

## What to draw (for BOW-EDITS-CAD)
Post axis = origin, s along the limb, n towards the limb. Symmetric in s: one top and one bottom part still serve both sides. mm.

| Part | Today | New |
|---|---|---|
| Retainer stock, `Sketch2` D5 (step) | 1.25 | gone: flat at the flange face |
| Retainer stock, `Sketch3` (M3 holes, notches) | 3 x 3.1 with 7.1 notches | gone; the 2.6 foot round runs all round |
| Post outline, `Sketch4`: back round | R4.85 on the axis, back at n -4.85 | **R4.85 centred at n -3.00, back at n -7.85**; straight sides stay tangent to the crown's R0.6 and this round: from (±11.71, 3.27) to (±3.69, -6.14), 80.83 degrees included (was 101.89) |
| Crown (R10, R300, R15, R0.6), post height, flange 24.7 x 4, M5 hole, head seat, thread | - | unchanged |
| Pin holes in the flange, from below | - | **s ±7.50, n +1.20, 3.8 deep, flat bottom, 0.3 x 45 at the mouth.** One 5.02 to 5.03, the other 5.05 to 5.07 (either side) |
| Flange edge | round | flat at n +9.50, corners R3 |
| Riser web | 10 mm hole, three 3.1 | **6H7** on the axis; **two 5H7** at s ±7.50, n +1.20, 0.3 x 45 both sides |
| Riser pocket, both faces | round 25.0 | flat at n +9.65, corners R2.1 to R3, same depth |
| Pins | - | 5 m6 x 12 hardened, 2 per side: 5 in the web, 3.5 in each post, 0.3 free at each end |
| M5 x 50 12.9 | - | same screw, **4.5 N.m, dry or with threadlocker, never oiled**: 4.5 to 6 kN (assumed factor 0.15 to 0.20) |

- **Order of cuts:** in the flat underside first: M5 hole and the two pin holes. Then turn over once onto those holes and mill everything else from above with the 4 mm cutters. The step's lathe-like round is gone; no notch, no square corner.
- **Pins:** they can't walk out, each end is shut in by a post. No glue. Apart: M5 out, lift the posts, pull the pins with pliers (3.5 mm stand out) or push them through the open riser hole.
- **Mates (read 12-01):** the posts hang on `Concentric24` to `27`, all on the riser's M3 holes. They must move to the pin holes before the M3 holes go. No mate uses the step or the 10 mm hole; the frame plan's turn-over pin becomes 6 mm.
- The spare `TopCylLimbRetainer-2` (sits inside `BottomCylLimbRetainer-1`) can go in the same edit.

## Numbers
Push per limb: 1015 N shot, 1250 N dry fire (medium cushion, 50 MPa); 1308 and 1540 N if the cushion is 100 MPa (straight-line guess). Simulated on an assumed cushion, from the work ahead, with the lighter limb tips. Peaks are elastic, clamp included, pins without friction; limits 276 (6061), 460 (7075), 264 MPa for 25 000 cycles (6061, assumed).

| Quantity | Today | New | u, new | Label | Case key |
|---|---|---|---|---|---|
| Foot of the post, worst dry fire | 499 MPa | 199 / 214 MPa; with 4 mm pins 202 / 208 | 0.78 | simulated; new two densities each, today one | today 264e2265; new 29170c1f, 23fe3483; a3f3cffd, 2fd7b3e2 |
| Foot of the post, shot 1015 N | 397 / 415 MPa | 149 MPa | 0.57 on 264 | simulated; today two densities, new one | b4435270, 4eef9bdd; 1e4671d9 (4 mm pins) |
| Loaded pin hole in the flange, worst dry fire | - | 231 / 227 MPa (0.3 / 0.2 mm mesh) | 0.84 | simulated, two densities | 29170c1f, 23fe3483 |
| Same, looser hole (0.06 on the diameter) | - | 210 MPa | 0.76 | simulated, one density | 81600709 |
| Riser web, worst place (new: at the pin) | 247 MPa (10 mm hole) | 292 MPa, pin loose in the riser | 0.63 | simulated, one density; with the pin glued in the model its sharp edge reads 328 to 368 | c92a0d84 |
| Mean pressure on flange / web; shear in the pin | - | 93 / 135; 76 MPa | 0.34 / 0.29; 0.10 of 800 | hand calculation | - |
| Post's head seat (M5 head), 6 kN | 0.72 | 0.72 | 0.72 | hand calculation | - |
| M5 thread, lower post, 15.9 mm | 17.15 mm | about 24 kN to strip | 0.25 at 6 kN | hand calculation | - |
| Foot lifts at the limb's side, worst dry fire, 5 kN | - | 0.02 mm, 45 % still presses | tipping 0.55 | simulated; hand | `seat.py` |
| Slip on friction 0.10, shot / dry fire, medium cushion | 1.27 / 1.69 | pins carry it | - | hand calculation, two separate scripts agree | `slip.json` |
| Slip, flat foot with today's three M3 | | 1.29 / 1.71 | over 1 | hand calculation | `slip.json` |

- 3 mm pins behind the post (the work ahead's pick) fail at the hole: 566 MPa on the coarse mesh, because a thin pin bends. 4 mm: 307. 5 mm: 231. Back 2 mm thicker instead of 3: foot 260 MPa, u 0.94.
- Mass: +5.7 g per post (computed); about +22 g on the bow with pins in and screws out (screws and nuts estimated).
- Riser front seat: same answer with RISER-FLAT's seat or today's; the pin holes stay 6 mm from the pocket's flat.

**What today's 415 MPa assumes:** M5 at 6.7 kN and each M3 at 2 kN (assumed, never measured); 1015 N per limb (simulated with a 50 MPa cushion, assumed), 7.2 mm beside the axis; no friction, the foot held sideways
at its M3 holes; elastic material, so above 276 it says "yields", not a real stress. Without any cushion force (709 N) about 340 MPa (straight line through the two solved loads, estimate): still over.
It sits on the side away from the limb, where a screw notch cuts the foot's round.

## Decisions
- 2026-12-28 Decided: geometry first; back 3 mm thicker (room checked in the 25 December export: nothing within 8 mm behind the posts, cocked pose) instead of 7075.
- 2026-12-28 Decided: 5 mm pins under the post in blind holes, not 3 mm behind it; stiffer, shut in, no glue, stock already bought.
- 2026-12-28 Decided: M5 at 4.5 N.m: enough against tipping with the pins carrying the push; 9 kN would crush the seat under its head (u 1.1).
- 2026-12-28 Decided: pins judged without friction; the clamp's friction (0.10) would take about a third.
- 2026-12-28 Geometry: both retainer files have the hash of the 12-25 read, RiserLeft and RiserRight that of HOLDER-PINHOLE (only the rear holes changed since the export used here).

## Not covered
- The cushion's stiffness was never measured; it moves the push by half. A press test of the printed cushion settles it.
- Limb clear of the thicker back was checked in the cocked pose only; it lies on the limb's far side, so the limb can't reach it.
- Not modelled: rounded flat-edge corners (sharp in the model), the lower post (more metal: no head pocket), the riser beyond 16 mm.
