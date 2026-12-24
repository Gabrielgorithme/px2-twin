# DRYFIRE-PARTS: notes behind the handoff

Per side, `simulated` on `assumed` loads unless said otherwise. Settled dry fire: cable 5050 N (band to 5350), axle 4750 N. 7075 yield 460 MPa, target u 0.85 = 391 MPa.

## 1. Knob joint: shoulder screw instead of the M6x20 countersunk
ISO 7379 screw, shoulder Ø8 x 12, thread M6 x 11, 12.9, head Ø13 x 5.5. The knob becomes a plain ring (Ø15 x 4, bore 8.1 with 0.5 x 45° at both ends, same cable groove): the thin lip is gone. Slot 8.1 wide, M6 washer and nut kept.

| Way | Verdict |
|---|---|
| Shoulder screw Ø8 / M6 | **chosen**: stock part, the shank takes the bending. Hand: 5350 N x 3.5 mm on Ø8 = 372 MPa, u 0.34 |
| M8 countersunk | its head, about 16 mm, does not fit in a 15 mm knob |
| Knob with its own spigot in the slot + M6 | an integral spigot to turn, and a wider slot too |
| Shoulder screw Ø6.5 / M5 | about 0.85 by hand, no margin |

The part exists as a stock size ([Fabory 8x12, M6, 12.9](https://www.fabory.com/en/hexagon-socket-head-shoulder-screw-h8-nf-e27-191-steel-12-9-%28m6%298x12/p/07121060012), [McMaster ISO 7379](https://www.mcmaster.com/products/shoulder-screws/specifications-met~iso-7379/)); no Amazon.fr listing or price found. The standard's undercuts under the head and at the thread are not in the model. Stack: knob 4.0 + wing 11.6 = 15.6 > 12, so the nut clamps the wing and the shoulder never bottoms (it ends 3.6 mm above the wing's underside).

**The normal shot, 1520 N (SHOT-CORD's set), does not govern.** By hand, all the pull on the screw: shoulder 1520 x 3.5 / 50.3 = 106 MPa, so ±53 MPa. On the rolled-thread limit used so far (±256 MPa, `assumed`) u 0.21, or 0.41 with a notch factor of 2 `assumed` at the undercut; today's M6x20 reads 0.97 the same way. Thread below the shoulder, if the whole bending moment of the contact solve there (2.96 N m at 5050 N, clamp included) swung with the pull: ±42 MPa, u 0.16. Aluminium, dry-fire peaks scaled to 1520 N and taken as the full maximum against 338 MPa: slot edge 0.36, rear corner 0.46, knob 0.64 (sharp bore edge, before its chamfer). The scaling leaves out the clamp's own standing stress. Clamp cap mouth 0.70 at 2020 N, unchanged part (SHOT-CORD).

## 2. Tensioner, one contact solve per shape at 5050 N (elastic, one density each; `tens.json`)
| Shape | Slot edge | Rear corner | Knob, worst / over the groove | Screw shoulder / thread core |
|---|---|---|---|---|
| CAD, DRYFIRE-SETTLE | 1.28 | 1.15 | lip 1.07-1.33 | 1.10 |
| nose 12, same thickness (`n12_k5`) | 558 MPa, 1.21 | 500, 1.09 | 732 / 422 | 490 / 590 |
| nose 13, 2 mm thicker (`n13_d2`) | 437, 0.95 | 491, 1.07 | 716 / 474 | 507 / 572 |
| nose 14, 3 mm thicker (`n14_d3`) | **408, 0.89** | 517, 1.12 | 717 / 480 | 502 / 528 |
| **draft pick**: nose 14, 4 mm thicker | **not solved, does not fit** | linear model 345, 0.75 | not solved | not solved |

**The drafted pick does not fit** (`overlap.py`, mesh distances, twin mesh set 12-21): 4 mm deeper cuts 0.1 mm into the SafetyBolt at (-209.5, 17.2, 6.5), and the metal under the rear corner cuts 0.53 mm into OutPlateV2 at (-213.8, 12.5, 17.6) and 0.3 mm into MidPlate2 at (-219.6, 10.5, 16.9). At 3 mm deeper with today's R1.5 under the corner nothing touches: SafetyBolt 0.9, both plates as today (0.3), handle 0.08 mm.


- `n14_d3` also reads 592 MPa where its front edge kinks into today's edge (y 21.6). The pick has a round of R8 there; not solved.
- The knob's 717 MPa sits on the sharp lower edge of its bore, where it bears on the wing and the shoulder. The pick has 0.5 x 45° there; not solved. If it stays over yield, a taller knob (5 mm) is the next step.
- Rear corner alone (`root.py`, linear, one density, joint replaced by a simple load): CAD 483, R6 with today's R1.5 under the plate 591, R6 with R4 under it 446, pick 345 MPa. What helped was metal under the corner, not only the radius. This model reads the CAD corner 9 % below DRYFIRE-SETTLE's 531 MPa, so expect about 0.82 in the contact solve.
- Sizes of the pick: 86.0 g against 59.9 g (both cable sides are on this one part).

## 3. Dimensions of the draft pick, NOT for the CAD: it does not fit
Where each change goes, for whoever finishes it. No STEP is kept; `export.py` writes them from the final shape.

| Where | Today | Draft |
|---|---|---|
| Slot half width (Sketch7 D1) | 3.05 | 4.05 |
| 45° edge at the slot's top | none | 0.5 |
| Nose radius about the slot's front centre (Sketch10 D2) | 10 | 14 |
| Round where the nose meets today's front edge | none | R8 |
| Wing underside, down by | 0 | 4.0 (thickness 7.6 to 11.6) |
| Rear inside corner (Sketch6 D12) | R3.25 | R6, cut 0.5 into the block's side |
| Round between plate and wing under that corner | R1.5 | R4 |
| Metal under that corner, lower than the block's underside by | 0 | 1.0 |
| Round on that corner's lower edge | R1.5 | R1.2 |
| Knob | countersunk, 4 high | plain, 4 high, bore 8.1, 0.5 x 45° both ends |

Tools: every inside corner is R4 or more except the two slot ends, R4.05 (Ø6 or Ø8 end mill). The nut stays reachable from below, the hex socket from above.

## 4. Clamp cap, mouth of the axle bore, 4750 N (elastic-plastic, one density unless noted; `clamp.json`)
| Cap | Worst strain in tension at the mouth | Metal over 1 % | Slot face, element / node | Crushed at the bore's blind end |
|---|---|---|---|---|
| now | 0.289 % (0.278 finer) | 2.57 mm³ | 0.059 / 0.144 % | about 2.5 mm³ |
| mouth rounded R1 | 0.203 % | 1.38 | 0.136 / 0.269 % | 2.9 |
| mouth rounded R2 | 0.149 % | 2.15 | 0.519 / 0.816 % | 6.7 |

A round halves the mark at best and never reaches 0.1 %. It shortens the bearing, so the load moves to the bore's blind end and to the slot face, which passes the 0.20 % he was told. A longer cap has no room: the cam is 0.32-0.40 mm away. A tighter bore (6.02) crushed a third less metal to the same depth. The slot 0.10 mm further out was tried too: its solve did not converge, so it has no number. The slot is on the other side of the axle from this mark, so little was expected from it here.
**Leave the cap as it is.** For him: "after a dry fire the axle leaves a mark at the mouth of its hole in the clamp cap: 0.3 % permanent stretch at worst, in metal down to 2.4 mm deep. By calculation nothing breaks; look at it before shooting again."

## 5. Option: more strands in the cable (`strands.json`)
His cable has **14** strands (the spec said 16). Strength is per strand, `assumed`.

| Strands | Dry-fire pull | Eye strength | u | Axle | Bolt, 190 gr |
|---|---|---|---|---|---|
| 14 | 5050 N | 4780 N | 1.06 | 4750 N | 14.4 J |
| 16 | 5330 | 5460 | 0.98 | 4860 | 14.3 |
| 18 | 5590 | 6140 | 0.91 | 4960 | 14.2 |
| 20 | 5800 | 6820 | 0.85 | 5210 | 14.2 |

Speed cost at most 0.25 m/s of 48.3. A stiffer cable also pulls harder on the metal: 18 and 20 strands go past the 5350 N these parts are checked to. 18 and 20 fit the 3.0 mm grooves (body 2.54 / 2.68 mm); at the knob use the .017 serving, not .030 (18 strands would be 3.17 mm). Not recommended before the break test.

### Break test on one finished cable
1. Hook one eye on a spare knob bolted to a steel plate, the other on a 6 mm hardened pin, with a 1-tonne crane scale in line.
2. Pull with a lever hoist, slowly, with the cable under a heavy blanket and nobody in line with it.
3. Stop for 10 s at 300 kg, then go on to 605 kg and hold 10 s.
4. **605 kg (5940 N) without a broken strand or a slipping eye: it holds**, with the 0.85 margin. 545 kg (5350 N) is the least that covers the worst dry fire.
5. Broken below 545 kg: note the reading and where it broke, and go to 18 strands. Never shoot the tested cable.

## 6. One cheap way to lower the load itself: a knob that gives (`slip.json`)
If the knob could move along the cable once the pull passes a set force, by crushing a small soft-metal piece, the peak would be cut at that force.

| Gives at | Cable peak | It moves | Axle |
|---|---|---|---|
| never (now) | 5050 N | 0 | 4750 N |
| 4000 N | 4030 | 0.63 mm | 4470 |
| 3500 N | 3530 | 1.0 mm | 4170 |
| 3000 N | 3040 | 1.5 mm | |
| 2500 N | 2530 | 2.1 mm | |

Bolt energy and speed cost: none, a normal shot (1520 N) never reaches it. Price: one small part to replace after a dry fire. At 4000 N the 14-strand eye drops from u 1.06 to 0.84. Not designed. Limb and string stops are not proposed: Gabriel refused them on 12-13.

## 7. Room
Screw head to cable 0.59 mm (was 1.55), nut 13.8, washer 12.2 mm at today's place; everything else 15 mm or more along the slot. The take-up slot keeps its length. The added metal keeps 1.8 mm to the moving cables and 3.1 mm to the closest carriage part (5x33 dowel) over the cycle. Against the parts at rest it overlaps three neighbours: section 2. Screw head stands 5.5 mm above the knob: **this and the deeper wing show at arm's length, so Gabriel sees them before they go in his CAD.**
