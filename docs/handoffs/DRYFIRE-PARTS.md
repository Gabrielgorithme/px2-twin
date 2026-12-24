# DRYFIRE-PARTS: one shape now holds every spot but one on the first mesh; second mesh still to solve

## Result (session 4, 2026-12-24)
Status: continue. **The acceptance is not met yet:** one spot reads u 0.87, and the second mesh is not solved.
Shape `s5` at 5050 N, whole part with contact, real rope load (`simulated` on `assumed` loads, one density, load 2.3 % high):
- **Slot edge 0.79, rear corner 0.71, wing root 0.77, knob 0.75, screw 0.36.**
- **Left: 0.87 where the washer presses on the slot's sharp lower rim** (402 MPa at one node; about 0.85 at the exact load). `s6` puts a 0.5 x 45 deg edge there; it is not solved.
- **What cured the rear corner:** the cable sits 1 mm higher at the knob, so it needs only R8 / 1.0. **The handle stays as it is.** Two meshes of the linear model agree (312 MPa); two contact solves read 311 and 327.
- **What cured the slot edge:** the next stock screw, 10 mm shoulder with M8 thread. With M6 it read 1.07.
- The raised cable runs straighter to the cam, and no gap over the cycle shrinks by more than 0.03 mm.
- Each cable must be about 3.9 mm longer (hand geometry); none is made yet as far as the build sheet says.
- Clamp cap, cable option, break test, a knob that gives: done in session 1, README 4 to 6.

Check first: README 2 "Session 4" and `tens.json` rows `s4`, `s5`. Winder ran 2 to 7 times slower tonight (browser tests beside it), so the second mesh is missing.

## Numbers
| Quantity | Value | Limit / target | u | Label | Source file |
|---|---|---|---|---|---|
| Slot edge | 362 MPa at 5050 N | 391 (0.85), 460 yield | 0.79 | simulated, one density | `docs/dryfire/parts/tens.json` s5 |
| Slot's lower rim, under the washer | 402 MPa | 391 | **0.87** | simulated, one density | same |
| Rear corner | 327 MPa; linear 312 / 312 | 391 | 0.71 | simulated, contact one density, linear two | same, `root.json` x8d1, x8d1:f |
| Wing's front edge at the root | 354 MPa | 391 | 0.77 | simulated, one density | `tens.json` s5 |
| Knob Ø20 x 7, groove / bore | 347 / 215 MPa | 391 | 0.75 / 0.47 | simulated, one density | same |
| Screw 12.9, shoulder / thread core | 331 / 387 MPa | 1080 | 0.31 / 0.36 | simulated, one density | same |
| Same with M6 screw, slot edge | 490 MPa | 391 | 1.07 | simulated, one density | `tens.json` s4 |
| At 5350 N, worst / slot edge | - | 1.0 | 0.93 / 0.83 | scaled from s5, not solved | - |
| Mass, Tensioner / knob | 87.2 / 4.0 g | today 59.9 / 0.9 | - | simulated | `export.json` |
| Clamp cap mouth, now / R1 / R2 | 0.289 / 0.203 / 0.149 % | 0.1 % | not reached | simulated, one density (now: two) | `clamp.json` |
| Cable eye, 14 / 18 / 20 strands | u 1.06 / 0.91 / 0.85 | 0.85 | speed cost up to 0.25 m/s | simulated load, assumed strength | `strands.json` |
| Knob that gives at 4000 N | cable peak 4030 N | - | eye 0.84 | simulated | `slip.json` |

CAD: the hashes of Tensioner b1686a72, CableKnob 46afc14e and LimbClamp d8b72cd8 matched `docs/cad/DRYFIRE-GAINS/readback.json` in session 1.

## Decisions
- 2026-12-24 Decided: shoulder screw Ø8 / M6 and a plain knob; alternatives M8 countersunk, knob with a spigot, Ø6.5 / M5; why: stock part, nearly five times the bending section, the thin lip disappears.
- 2026-12-24 (superseded in session 4: 20 x 7) Decided: knob 5 mm high and shoulder 16; alternatives 4 and 12; why: knob stress 566 to 474 MPa, and the head clears the cable as today.
- 2026-12-24 Decided: wing 4 mm deeper with a pocket over the SafetyBolt; alternative 3.4 mm everywhere; why: the slot edge is already over target and needs the depth.
- 2026-12-24 Decided: R4 at the wing's top round; why: u 1.04 there in his CAD by the old linear model, not confirmed since; kept because it costs nothing.
- 2026-12-24 Decided: clamp cap unchanged; alternatives mouth round R1 or R2, longer cap; why: 0.1 % not reached, the slot face gets worse, no room beside the cam.
- 2026-12-24 Decided: judge the knob on the rope load, not the cosine one; why: the spec asks for the real rope, and it is the harder case (571 against 513 MPa on the same knob).
- 2026-12-24 Decided: the corner is ranked with the post model (`root.py`, rows `w..`), older linear rows dropped for it; why: 502 against the contact solve's 521, where the old one read 344.
- 2026-12-24 Decided: sharp lower edge at the rear corner in the model, broken by hand on the part; why: the kernel cannot round it, and the peak is now smooth and repeatable.
- 2026-12-24 Decided: SolidWorks not used; alternative the wing drawn there as the last session advised; why: this task holds no SolidWorks lane (`needs_sw: none`), and gmsh builds the shape cleanly in another order.
- 2026-12-24 Decided (session 4): the cable sits 1 mm higher at the knob (z 21); alternatives R12 at the corner with 1 mm off the handle's nose, a knob that gives at 4000 N; why: the knob needs the metal under the groove anyway, it cures the corner, and the cable runs straighter.
- 2026-12-24 Decided (session 4): rear corner R8 / 1.0 mm; alternative R12 / 1.5; why: it passes and the handle stays as it is.
- 2026-12-24 Decided (session 4): shoulder screw Ø10 / M8 in place of Ø8 / M6; alternative a thicker nose alone; why: the slot edge's worst spot is the shoulder pressing on the rim, and a wider shoulder spreads it.

## Next steps
1. `python -m docs.dryfire.parts.tens s6` (111 000 nodes, 6.7 GB, 35 min tonight on Winder). If the lower rim is not under 391: a larger or thicker M8 washer, or a wider edge.
2. Set `PICK` to the shape that passes. Second mesh in two solves, to stay under Winder's 12 GB: `s6_fine` (slot and lower rim, 119 000 nodes) and `s6_knob` (knob, 110 000 read on `s5`). The corner has its second mesh already (linear). Then `s6_5350`. One at a time.
3. Redo `export` (the STEP files and masses are `s5`'s now), `clear`, `tools.inside_corners --axis y`, and the picture: `python -m docs.dryfire.parts.geom <out.stl> '<shape as json>'` for old (`{"plain":true}`) and new, then `python -m docs.dryfire.parts.picture old.stl new.stl`.
4. Then the question below. SolidWorks is not needed.

## Open for Gabriel
Not to ask before step 2 passes. Picture ready: `docs/cards/DRYFIRE-PARTS_new.png` (shape `s5`).
"Are you okay for changing the cable mount (thicker arm, wider cable knob, a thicker screw whose head stands up, two screws to buy, cables 3.9 mm longer, less finger room at the safety button), for the purpose of it not bending in a dry fire?"
