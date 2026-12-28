# RETAINER-FLAT: yes to a flat foot, two 5 mm pins and a thicker back; one pin no

## Result (session 3, 2026-12-28)
Status: ready.
- **Yes: flat underside, 6 mm riser hole, two 5 x 13 steel pins per side in blind holes, back of the post 3 mm thicker, flat edge.** Per bow: 6 M3, their nuts and washers go; 18 holes become 12.
- **New this session: the snug pin hole goes on the side of the limb's tip, and that pin has no taper at its ends.** The tip-side pin takes nearly all the push (1489 N in the worst dry fire), the other at most about 440 N (hand calculation). A loose hole on the tip side goes over the 0.85 target: u 0.86 at 5.07, u 0.90 at 5.05 with the shop pin's 0.8 mm taper (simulated, one density).
- **Snug hole (5.03 on the thinnest pin), plain pin end, worst dry fire (1540 N, cushion guessed at its hardest), no friction, simulated:** 214 MPa on the mouth's chamfer edge, u 0.78, **one density**. The same spot with a tapered pin reads 228 then 227 MPa on two meshes, so the mouth is trusted. The pin's far end reads 176 MPa on a coarse mesh; the tapered pin's rose 24 % there when refined, which would make it about 218, u 0.79 (estimate). The fine solve ran out of its hour, and its lighter version was still queued on Winder.
- Post foot 205 MPa, u 0.74 (one density; 199 to 214 with the pins in their first place, u 0.78). Riser web at the pin 309 MPa on the chamfer's edge, u 0.67, not converged; 185 MPa 0.5 mm away, u 0.40, converged.
- **Today's part is over yield at the foot in an ordinary shot:** 415 MPa of 276 (simulated, two densities). In compression, so it dents rather than snaps (reasoned).
- **One pin: no** (u 1.58 in a shot, 2.47 in a dry fire, hand calculation). **Flat edge: yes** (4.5 to 7.35 mm of metal under the front holder's screw).
- The failed merge test was main's: `data/validation.json` lacked a merge number, filled in on main by `5854526c`. Nothing here touches it.
- Nothing is in the CAD. Picture: `docs/retainer_flat/old_new.png`.

## What to draw (for BOW-EDITS-CAD)
Post axis = origin, s along the limb, n towards the limb. Symmetric in s: one top and one bottom outline still serve both sides; only the two pin holes' sizes swap. +s is towards the limb's tip. mm.

| Part | Today | New |
|---|---|---|
| Retainer stock, `Sketch2` D5 (step) | 1.25 | gone: flat at the flange face |
| Retainer stock, `Sketch3` (M3 holes, notches) | 3 x 3.1 with 7.1 notches | gone; the 2.6 foot round runs all round |
| Post outline, `Sketch4`: back round | R4.85 on the axis, back at n -4.85 | **R4.85 centred at n -3.00, back at n -7.85**; straight sides stay tangent to the crown's R0.6 and this round: from (±11.71, 3.27) to (±3.69, -6.14), 80.83 degrees included (was 101.89) |
| Crown (R10, R300, R15, R0.6), post height, flange 24.7 x 4, M5 hole, head seat, thread | - | unchanged |
| Pin holes in the flange, from below | - | **s ±7.50, n +2.00, 4.3 deep, flat bottom (5 mm flat end mill, no drill point), 0.3 x 45 at the mouth.** **Limb-tip side: 5.02 to 5.03. Other side: 5.05 to 5.07.** So each post is a left or a right one by this hole only: mark it |
| Flange edge | round | flat at n +9.50, corners R3 |
| Riser web | 10 mm hole, three 3.1 | **6H7** on the axis; **two 5H7** at s ±7.50, n +2.00, 0.3 x 45 both sides |
| Riser pocket, both faces | round 25.0 | flat at n +9.65, corners R2.1 to R3, same depth |
| Pins | - | 5 m6 x 13 hardened, 2 per side: 5 in the web, 4.0 in each post, 0.3 free at each end; cut from the 5 x 36 already on the list (pack of 100): **cut off both tapered ends**, two pins per piece, edges only just broken (0.2 at most) |
| M5 x 50 12.9 | - | same screw, **4.5 N.m, dry or with threadlocker, never oiled**: 4.5 to 6 kN (assumed factor 0.15 to 0.20) |

- **Order of cuts:** in the flat underside first: M5 hole and the two pin holes. Then turn over once onto those holes and mill everything else from above with the 4 mm cutters. The step's lathe-like round is gone; no notch, no square corner.
- **Pins:** they can't walk out, each end is shut in by a post. No glue. Apart: M5 out, lift the posts, pull the pins with pliers (4 mm stand out) or push them through the open riser hole.
- **Mates (read 12-01):** the posts hang on `Concentric24` to `27`, all on the riser's M3 holes. They must move to the pin holes before the M3 holes go. No mate uses the step or the 10 mm hole; the frame plan's turn-over pin becomes 6 mm.

**Metal left round each pin hole** (mm, drawn sizes; post measured on the solved shape with `docs/retainer_flat/walls.py`, riser computed)

| From the hole to | Post | Riser |
|---|---|---|
| Centre hole (M5 hole 5.1; riser hole 6) | 2.71 | 2.26 |
| Round rim (flange R12.35; pocket wall R12.5) | 2.09 | 2.24 |
| Flat edge (flange n 9.5; pocket n 9.65) | 5.00 | 5.15 |
| Post's flank, slanting, at the hole's closed end | **0.78** (0.82 with the first shape) | - |
| Post's face towards the limb, slanting, same height | 0.87 | - |

The 0.78 mm spot reads 65 and 77 MPa, u 0.28 (simulated, 1.0 to 1.2 mm elements: the fine mesh does not cover it). The pin stops 0.3 mm short of it. A drill point there would eat the wall: flat bottom only. A full 1 mm deeper leaves 0.06 mm, so 4.3 is the most.
- The spare `TopCylLimbRetainer-2` (sits inside `BottomCylLimbRetainer-1`) can go in the same edit.

## Numbers
Push per limb: 1015 N shot, 1250 N dry fire (medium cushion, 50 MPa); 1308 and 1540 N if the cushion is 100 MPa (straight-line guess). Simulated on an assumed cushion, from the work ahead, with the lighter limb tips. Peaks are elastic, clamp included, pins without friction; limits 276 (6061), 460 (7075), 264 MPa for 25 000 cycles (6061, assumed).

| Quantity | Today | New | u, new | Label | Case key |
|---|---|---|---|---|---|
| Foot of the post, worst dry fire | 499 MPa | 199 / 214 MPa; with 4 mm pins 202 / 208 | 0.78 | simulated, pins in their first place; new two densities each, today one. Final place: 205 MPa, one density, 2e849622 | today 264e2265; new 29170c1f, 23fe3483; a3f3cffd, 2fd7b3e2 |
| Foot of the post, shot 1015 N | 397 / 415 MPa | 149 MPa | 0.57 on 264 | simulated; today two densities, new one | b4435270, 4eef9bdd; 1e4671d9 (4 mm pins) |
| Loaded pin hole in the flange, on its chamfer edge, worst dry fire | - | 212 / 223 MPa (0.29 / 0.17 mm elements at the peak) | 0.81 | simulated, two densities, **not converged** (+5.3 %) | 2e849622, 390a6218 |
| Same, 0.15 mm / 0.5 mm from the pin's edges | - | about 205, 206 / 178, 178 MPa (the auditor's reading at equal distances; the first 198, 196 sat 0.19 and 0.25 mm away) | 0.75 / 0.65 | simulated, two densities, converged | same |
| Same, largest tension | - | 190 / 186 MPa | 0.69 | simulated, two densities, converged | same |
| Same, snug hole at its largest (5.03 on a 5.004 pin), plain end: mouth / pin's far end | - | 214 / 176 MPa (0.31 / about 0.4 mm elements) | 0.78 / 0.64 | simulated, one density | b8d9f21d |
| Same hole, pin with the shop's 0.8 mm taper: mouth | - | 228 / 227 MPa (0.28 / 0.15 mm elements) | 0.82 | simulated, two densities, converged | 510ba23e, dee1c576 |
| Same, where the taper starts | - | 196 / 243 MPa (0.42 / 0.19 mm) | 0.88 | simulated, two densities, **not converged**: taper refused | same |
| Loose hole on the tip side (wrong way round), 5.07 plain / 5.05 tapered | - | 238 / 248 MPa | 0.86 / 0.90 | simulated, one density | e97c2e78, 8e6428b2 |
| Push on the pin away from the tip, any instant | - | 367 N (50 MPa cushion), about 440 N (100, straight line) | - | hand calculation on the work ahead's `crown.json` | - |
| Closed end of the pin hole | - | 65 / 77 MPa | 0.28 | simulated, coarse (1.0 and 1.2 mm elements) | 2e849622, 390a6218 |
| Riser web on the pin's chamfer edge | 247 MPa (10 mm hole, one mesh) | 287 / 309 MPa (0.37 / 0.20 mm elements there), pin loose in the riser | 0.67 | simulated, two densities, **not converged** (+7 %) | 2c6a0191, aa6bae5e |
| Riser web, 0.5 mm from that edge | - | 184 / 185 MPa | 0.40 | simulated, two densities, converged | same |
| Mean pressure on flange / web; shear in the pin | - | 81 / 135; 76 MPa | 0.29 / 0.29; 0.10 of 800 | hand calculation | - |
| Post's head seat (M5 head), 6 kN | 0.72 | 0.72 | 0.72 | hand calculation | - |
| M5 thread, lower post, 15.9 mm | 17.15 mm | about 24 kN to strip | 0.25 at 6 kN | hand calculation | - |
| Foot lifts at the limb's side, worst dry fire, 5 kN | - | 0.02 mm, 45 % still presses | tipping 0.55 | simulated; hand | `seat.py` |
| Slip on friction 0.10, shot / dry fire, medium cushion | 1.27 / 1.69 | pins carry it | - | hand calculation, two separate scripts agree | `slip.json` |
| Slip, flat foot with today's three M3 | | 1.29 / 1.71 | over 1 | hand calculation | `slip.json` |

- Pins in their first place (n 1.2, 3.8 deep), now meshed at the peak: 220 MPa (0b5d19c2, 0.33 mm elements). Holes 4.8 deep: 212 MPa (dcef59f2), no better and too thin at the flank.
- 3 mm pins behind the post (the work ahead's pick) fail at the hole: 566 MPa on the coarse mesh, because a thin pin bends. 4 mm: 307. 5 mm: 231 (all three coarse at the peak, for comparison only). Back 2 mm thicker instead of 3: foot 260 MPa, u 0.94.
- Mass: +5.7 g per post (computed); about +22 g on the bow with pins in and screws out (screws and nuts estimated).
- Riser front seat: same answer with RISER-FLAT's seat or today's; the pin holes stay 5.15 mm from the pocket's flat.

**What today's 415 MPa assumes:** M5 at 6.7 kN and each M3 at 2 kN (assumed, never measured); 1015 N per limb (simulated with a 50 MPa cushion, assumed), 7.2 mm beside the axis; no friction, the foot held sideways
at its M3 holes; elastic material, so above 276 it says "yields", not a real stress. Without any cushion force (709 N) about 340 MPa (straight line through the two solved loads, estimate): still over.
It sits on the side away from the limb, where a screw notch cuts the foot's round.

## Decisions
- 2026-12-28 Decided: geometry first; back 3 mm thicker (room checked in the 25 December export: nothing within 8 mm behind the posts, cocked pose) instead of 7075.
- 2026-12-28 Decided: 5 mm pins under the post in blind holes, not 3 mm behind it; stiffer, shut in, no glue, stock already bought.
- 2026-12-28 Decided (session 2): pins at n 2.0 and 4.3 deep instead of 1.2 and 3.8, for more metal towards the M5 and a longer grip; 4.8 deep dropped (0.06 mm of flank left).
- 2026-12-28 Decided (session 3): snug hole on the limb-tip side, loose one on the other; tapered pin ends cut off. Same tools, no cost; the alternative, two snug holes, leaves no room for a hole-spacing error. Assembled the wrong way round it reads u 0.86, still under yield.
- 2026-12-28 Decided: M5 at 4.5 N.m: enough against tipping with the pins carrying the push; 9 kN would crush the seat under its head (u 1.1).
- 2026-12-28 Decided: pins judged without friction; the clamp's friction (0.10) would take about a third.
- 2026-12-28 Geometry: both retainer files have the hash of the 12-25 read, RiserLeft and RiserRight that of HOLDER-PINHOLE (only the rear holes changed since the export used here).

**How the two pin holes are judged.** The chamfer's edge presses on the pin, so the elastic stress there climbs slowly with finer elements while the metal beside it does not move. The judged number is the converged stress just inside
(hole about 206 MPa at 0.15 mm, u 0.75; web 185 MPa at 0.5 mm, u 0.40, because 0.15 mm from the web's edge still moves, 241 to 263 MPa). The edge value at the finest mesh is given beside it and is also under 0.85; at the same rate the hole's edge would read 235 MPa (u 0.85) near 0.1 mm elements (extrapolated).
A deburred edge is not that sharp. In the models of the post's hole the pin is glued to the web, and the web's edge there reads 339 to 426 MPa, rising with refinement: that sharp glued corner is not in the real joint, so the web is judged on the loose-pin solves.

## Not covered
- The loose hole on the side away from the tip is not solved: at most about 440 N against 1489, so well under the loaded one (reasoned).
- **One solve left, for FEWER-SCREWS' first step** (its spec asks for the loose loaded hole: answered here, that hole is no longer loaded): the snug hole with a plain pin end on a finer mesh, 60 000 nodes, about 25 min on Winder, not started (90ec232e):
  `python -m docs.retainer_flat.run_post "new:1540:7:5000:1.0:db=3,px=7.5,py=2.0,pr=2.5,cham=0.3,dep=4.3,pe=6.5,slack=0.0135,h=1.2,ring=0.3,spots=0.17,few=1"`. Over 235 MPa (u 0.85): round the pin's end edge or the hole's mouth, same tools.
- The cushion's stiffness was never measured; it moves the push by half. A press test of the printed cushion settles it.
- Limb clear of the thicker back was checked in the cocked pose only; it lies on the limb's far side, so the limb can't reach it.
- The pin hole and the web at the pin are not solved at the ordinary shot; the worst dry fire bounds them (largest tension 190 MPa in the hole, u 0.72 on 264 MPa even if every shot were that hard).
- Not modelled: rounded flat-edge corners (sharp in the model), the lower post (more metal: no head pocket), the riser beyond 16 mm.
