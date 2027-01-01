# Flush screw heads: what changes, and what it costs

Picture: `docs/cards/SCREW-HEADS_heads.png`. The part Gabriel means is `FrontLimbHolder`: it is the one that holds the TPU pads (`LimbCushion`).
**Gabriel, 1 January: yes to all three places.** The CAD task's sizes: `SIZES.md`. No CAD file is changed yet.

## 1. Front limb holder (first)
Two M3 x 10 countersunk screws in the places of the two M4, holder 1 mm thicker outwards (7 mm plate instead of 6), and the same countersink round the two
pad studs, whose noses are cut flush after they are pulled through. Four equal dots on a flat plate.

| Check | Result |
|---|---|
| Why not M4 countersunk | the two screws are 8.0 mm apart and an M4 head is 8.0 across: the heads would touch |
| Why not today's 6 mm plate | 431 MPa between the two holes, 462 if weakly tightened: u 0.94 and 1.00, over the 0.85 target (simulated, the second at two densities) |
| Overall height | plate 1.0 mm further out, heads 4.0 mm lower: the highest point comes in by **3.0 mm** |
| Metal left | 3.9 mm under the cone, 1.3 mm from countersink to plate edge, 1.6 mm between the two countersinks |
| Holder, hardest pad | **334 MPa, u 0.73** (330 on the coarser mesh); weakly tightened 343 MPa, u 0.75 (today 379 / 388, u 0.82 / 0.84) |
| 25 000 shots | u 0.72 (Goodman, hand, strength assumed) |
| Screw, 10.9, 1.5 N.m | worst 717 MPa with bending and twist, u 0.76; swing per shot +-15 MPa of 81; clamp left under the worst push 0.9 kN |
| Thread in the riser | M3, 4.0 mm of full thread, u 0.31; tip 4.7 deep in today's 6.0 hole |
| His cutters | countersink 90 degrees (T06, already on the tools list) on the drill, four equal depths; the milled side is unchanged. Flip the plate once for the countersinks |
| Key | 2 mm hex, straight from outside, nothing in the way |
| Pad | still held by its stud and replaceable: pull through, cut the nose flush. The printed pad doesn't change (`SIZES.md`, part 2) |

**Before the riser is tapped:** its two front holes per side become M3 (drill 2.5) instead of M4 (3.3). The cut list says the riser halves can be cut today: leave these four holes (`docs/mfg/CUT_GATE.md` says so since 1 January).
**Press test:** the stiffer holder takes 846 N from the hardest pad instead of 765. The test's go limit stays 765 N at 1.10 mm: the limb posts wait for the same test.

## 2. Rear limb holder
**Countersunk M4 fails here.** This joint slides a little on its 10 mm pin at every shot. Two cones stop that: they take 520 to 700 N sideways, the holder yields under the front head
(656 MPa, u 1.43) and half that screw's clamp is gone after one dry fire (simulated, one density). So the heads stay flat-bottomed and go lower:
M4 x 10 low heads (2.8 high), their two recesses 0.8 mm deeper and 7.7 wide, the holder's outer face 1.0 mm further out, the pin cut to 12.5 instead of 12. Heads and pin end flush.

| Check | Result |
|---|---|
| Overall height | face 1.0 mm further out, heads 3.0 lower: the highest point comes in by **2.0 mm**; about 6.5 g more per side |
| Metal under the heads | 2.7 mm, 3.5 today; 1.15 mm between rear recess and pin hole |
| Holder, ringing dry fire (today's load, 5378 N a side), pin hole's mouth | 327 and 332 MPa on two meshes, **u 0.72**; today's part 348 MPa, 0.76, on the second of them. A coarser mesh read 398 (0.87): not converged, don't use it |
| Holder, 25 000 design shots | u 0.67 at both mesh densities, behind the rear head, proposed shape itself (today 0.73) |
| Screw, 10.9 | u 0.63 at the hardest tightening, 2.4 N.m; head u 0.63 in the ringing dry fire (hand; low heads carry 80 %) |
| Thread | 7.3 mm into the riser's 8.1 mm hole: nothing to change on the riser. If one bottoms, take 0.5 mm off its tip |
| His cutters | same set-up, same recess, deeper. Part 11.35 tall, still out of the 12 mm plate (0.65 to spare) |
| Key | 2.5 mm hex, straight from outside |

## 3. Front end of the bow body
The M3 x 25 socket screw and its nut become one M3 x 25 countersunk screw, threaded into the right outer plate (2 mm, 7075). Both sides flat: the stack is 25.0 mm.

| Check (hand, friction assumed) | Result |
|---|---|
| Metal between countersink (6.2 across) and the plate's edge | 0.58 mm at the surface, 2.1 at the bottom; u 0.61 with a factor 3 for bending at the thin side (assumed) |
| Thread, 1.65 mm full in 7075 | u 0.49 at 1.0 N.m |
| Clamp | 1.0 to 1.8 kN, 1.7 today |
| Dry fire | carried by the 3 x 24 pin below it, as today |
| Care | countersink with the plates screwed together and only until the head is level; threadlocker, as the nut is gone; file the tip flush |

## Screws to buy (visseriefixations.fr, read 1 January 2027, VAT included; the site's stock line contradicts itself, so stock is not confirmed)
| Screw | For | Need | Price each |
|---|---|---|---|
| M3 x 10 countersunk DIN 7991, 10.9 black | front holders | 4 | 0.09 |
| M3 x 25 countersunk DIN 7991, 10.9 black | bow body, front | 1 | 0.13 |
| M4 x 10 low head DIN 7984, 10.9 black | rear holders | 4 | 0.29 |

Out: M4 x 10 socket x 4, M4 x 8 socket x 4, one M3 x 25 socket, the M3 nut.
Pages: `https://www.visseriefixations.fr/vis-a-six-pans-creux/tete-fraisee-hexagonale-creuse/acier-10-9-noir.html` and
`https://www.visseriefixations.fr/vis-a-six-pans-creux/tete-cylindrique-hexagonale-creuse-avec-tete-basse/vis-a-tete-cylindrique-hexagonale-creuse-tete-basse-acier-10-9-noir-filetage-total-din-7984.html`

## Left as they are
One line each in `LIST.md`.
