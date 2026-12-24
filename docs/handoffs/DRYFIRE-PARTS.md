# DRYFIRE-PARTS: one shape holds every spot at the settled dry-fire load; ready for the CAD once Gabriel says yes to its look

## Result (session 5, 2026-12-25)
Status: ready. Shape `s8`, 5050 N in the cable, whole part with contact and real rope load (`simulated` on `assumed` loads):
- **Tensioner's worst spot u 0.84** (0.86 as solved, that load is 2.2 % high): the edge of a 1.6 mm hole in the plate's middle, already there today. **No spare margin there.** Next: slot edge 0.79, wing root 0.79.
- **Knob 0.78, screw 0.37.** The slot's lower rim, 0.87 last session, is 0.75.
- **At 5350 N: @@W@@.**
- Second meshes: slot, rim and knob with contact, within 4 %. Rear corner, root edge, middle pocket and hole in the linear model, within 1 %.
- The finer meshes found **two notches that would have failed**, both cured: the end of the 45 deg edge round the arm (430 MPa and climbing) and a sharp corner in the pocket under the plate's middle, which is in today's part (418 and climbing).
- The pocket over the safety bolt was 2.5 mm too short for an over-push; fixed. **Finger room above the button: 3.9 mm today, 0.5 mm after.**
- Clamp cap: the easy ways do not reach 0.1 % (0.289 % now, 0.149 % at best, and the slot face gets worse); left as it is. Cable option and break test: README 5.

Check first: README 2 "Session 5"; `tens.json` rows `s6`, `s7_fine`, `s8`, `s8_5350`; `root.json` rows `y5..`.

## Numbers
| Quantity | Value | Limit / target | u | Label | Source file |
|---|---|---|---|---|---|
| Hole's edge, plate's middle | 396 MPa as solved, 388 at 5050 N | 391 (0.85), 460 yield | **0.84** | simulated, contact one density, linear two (374 / 375) | `docs/dryfire/parts/tens.json` s8, `root.json` y5m |
| Slot edge | 359 / 364 MPa | 391 | 0.79 | simulated, two densities | `tens.json` s8, s7_fine |
| Slot's lower rim, under the washer | 341 / 346 | 391 | 0.75 | simulated, two densities | same |
| Wing's front edge at the root | 363; linear 269 / 270 | 391 | 0.79 | simulated, contact one density, linear three | s8, y5n |
| Rear corner | 315 / 337; linear 320 / 321 | 391 | 0.73 | simulated, two densities | s8, s7_fine, y5n |
| Middle pocket's corner, R0.75 | 337; linear 346 / 347 | 391 | 0.75 | simulated, contact one density, linear two | s8, y5m |
| Knob Ø20 x 7, groove / bore | 357 / 205; 342 / 213 | 391 | 0.78 / 0.46 | simulated, two densities | s8, s7_fine |
| Screw 12.9, shoulder / thread core | 343 / 379; 313 / 399 | 1080 | 0.32 / 0.37 | simulated, two densities | same |
| Worst spot at 5350 N | @@V@@ | 460 | @@U@@ | simulated, one density | `tens.json` s8_5350 |
| Mass, Tensioner / knob | 87.3 / 4.0 g | today 59.9 / 0.9 | - | simulated | `export.json` |
| Safety button to the wing above it | 0.5 mm | today 3.9 | - | simulated (mesh distance) | README 7 |
| Clamp cap mouth, now / R1 / R2 | 0.289 / 0.203 / 0.149 % | 0.1 % | not reached | simulated, one density (now: two) | `clamp.json` |
| Cable eye, 14 / 18 / 20 strands | u 1.06 / 0.91 / 0.85 | 0.85 | speed cost up to 0.25 m/s | simulated load, assumed strength | `strands.json` |
| Knob that gives at 4000 N | cable peak 4030 N | - | eye 0.84 | simulated | `slip.json` |

Clearances over the twin's cycle: 1.21 mm to the sear (at the new round in the middle pocket), 1.79 to the cables, 2.33 to the carriage; no overlap (`clear_nose.json`, `overlap.py`). Bolt energy unchanged, 14.4 J.
CAD: the hashes of Tensioner b1686a72, CableKnob 46afc14e and LimbClamp d8b72cd8 matched `docs/cad/DRYFIRE-GAINS/readback.json` in session 1; nothing in the CAD was edited.
Shapes: `Tensioner_dp.step`, `CableKnob_dp.step`; named dimensions in README 3.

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
- 2026-12-25 Decided (session 5): no 45 deg edge round the wing's top, broken by hand; alternatives a finer look at the old edge, a run-out; why: its end at the root is a step whose stress climbs with every finer mesh (430 MPa with contact), without it 270 and settled.
- 2026-12-25 Decided (session 5): R0.75 in the floor corner of the pocket under the plate's middle; alternative left sharp as in his CAD; why: the sharp corner climbs past 418 MPa, the round settles at 347. The mount's screws and seat are untouched.
- 2026-12-25 Decided (session 5): pocket over the safety bolt to y 21.0; alternative 18.5; why: an over-pushed bolt would have run into the wing.
- 2026-12-25 Decided (session 5): the 1.6 mm hole in the plate's middle stays; alternative left out; why: it holds the target, and nobody wrote down what it is for.

## Limits of this
- Only today's place in the take-up slot is solved. The screw's own undercuts and the hand-broken edges are not in the model.
- The cable itself stays over its assumed eye strength (u 1.06) whatever this part does: the break test in README 5 settles it.
- For the CAD task: ask what the 1.6 mm hole in the plate's middle is for. Left out, that spot drops from 374 to 335 MPa (simulated, linear, one density).

## Open for Gabriel
Picture: `docs/cards/DRYFIRE-PARTS_new.png`.
"Are you okay for changing the cable mount, for the purpose of it not bending in a dry fire? The arm gets 4 mm thicker and loses its bevelled top edge, the cable knob gets wider, a thicker screw stands up 7 mm above it (two to buy), and each cable is made 3.9 mm longer. The gap above the safety button goes from 3.9 mm to 0.5 mm, so your fingertip has to press it from a little lower."
