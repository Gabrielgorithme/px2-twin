# DRYFIRE-PARTS: the cable mount is still too weak in three spots; each cause is now known

## Result (session 3, 2026-12-24)
Status: continue. **The acceptance is not met.** At 5050 N with the real rope load, shape `fit`: slot edge u 0.99, rear corner 1.13, knob 1.27 (`simulated` on `assumed` loads, one density, load 2 % high). No second mesh and no 5350 N result: there is no passing shape to run them on.
- **The knob is worse than reported** (1.03 was the kinder cosine load). It fails at the thin 0.5 mm lip under the groove, which opens when the knob's foot lifts. With 1.5 mm there (Ø18 x 7, knob alone) the groove reads 0.85 and the bore's edge 0.98.
- **The rear corner is a real weak spot, not a fault of the model.** The best round that fits (R8, 1 mm into the block) reads u 0.98. R12 with 1.5 mm reads 0.73, but runs 0.65 mm into the **handle's nose**.
- **The R1 round at the slot's top did not help** (411 to 455 MPa; the knob and the load changed in the same solve, so its own share is not known): go back to 0.5 x 45 deg.
- **Good news:** the screw passes (0.57 shoulder, 0.52 thread) and so does the wing root (0.58). The shape builds cleanly in gmsh, with no sharp inside corner and clear of its neighbours. The corner can be tried in 25 s on this PC.
- **A wider knob needs cables about 2.4 mm longer** (Ø18, by hand).
- Clamp cap, cable option, break test, a knob that gives at 4000 N: done in session 1, README 4 to 6.

Check first: README 2, "Session 3", and the corner table.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Slot edge, `fit` / `pick` | 455 / 411 MPa at 5050 N | 391 (0.85), 460 yield | 0.99 / 0.89 | simulated, one density | `docs/dryfire/parts/tens.json` |
| Rear corner, `fit` | 521 MPa | 391 | 1.13 | simulated, one density; 502 by the post model | same, `root.json` w6 |
| Rear corner, R8 / 1.0, fits | 435 MPa | 391 | 0.98 with x 1.04 | simulated, linear, one density | `root.json` w8d1 |
| Rear corner, R12 / 1.5, hits the handle | 325 MPa | 391 | 0.73 with x 1.04 | simulated, linear, one density | `root.json` w12d15 |
| Knob Ø18 x 6, under the groove | 586 MPa | 391 | 1.27 | simulated, one density, rope load | `tens.json` fit |
| Knob Ø18 x 7, groove 1 mm higher, knob alone | 398 MPa | 391 | 0.87 | simulated, one density, load 2 % high | `ring.json` f21 |
| Wing root, y 18-24 | 267 MPa | 391 | 0.58 | simulated, one density | `tens.json` fit |
| Screw 12.9, shoulder / thread core | 618 / 566 MPa | 1080 | 0.57 / 0.52 | simulated, one density | same |
| Screw head to cable, Ø18 x 6 knob | 2.55 mm | today 1.55 | - | simulated, mesh distance | `clear.json` |
| Second mesh, 5350 N | - | 0.85 / 1.0 | **not solved** | - | - |
| Clamp cap mouth, now / R1 / R2 | 0.289 / 0.203 / 0.149 % | 0.1 % | not reached | simulated, one density (now: two) | `clamp.json` |
| Cable eye, 14 / 18 / 20 strands | u 1.06 / 0.91 / 0.85 | 0.85 | speed cost up to 0.25 m/s | simulated load, assumed strength | `strands.json` |
| Knob that gives at 4000 N | cable peak 4030 N | - | eye 0.84 | simulated | `slip.json` |

CAD: the hashes of Tensioner b1686a72, CableKnob 46afc14e and LimbClamp d8b72cd8 matched `docs/cad/DRYFIRE-GAINS/readback.json` in session 1.

## Decisions
- 2026-12-24 Decided: shoulder screw Ø8 / M6 and a plain knob; alternatives M8 countersunk, knob with a spigot, Ø6.5 / M5; why: stock part, nearly five times the bending section, the thin lip disappears.
- 2026-12-24 (superseded in session 3: 18 x 6 or higher) Decided: knob 5 mm high and shoulder 16; alternatives 4 and 12; why: knob stress 566 to 474 MPa, and the head clears the cable as today.
- 2026-12-24 Decided: wing 4 mm deeper with a pocket over the SafetyBolt; alternative 3.4 mm everywhere; why: the slot edge is already over target and needs the depth.
- 2026-12-24 Decided: R4 at the wing's top round; why: u 1.04 there in his CAD by the old linear model, not confirmed since; kept because it costs nothing.
- 2026-12-24 Decided: clamp cap unchanged; alternatives mouth round R1 or R2, longer cap; why: 0.1 % not reached, the slot face gets worse, no room beside the cam.
- 2026-12-24 Decided: judge the knob on the rope load, not the cosine one; why: the spec asks for the real rope, and it is the harder case (571 against 513 MPa on the same knob).
- 2026-12-24 Decided: the corner is ranked with the post model (`root.py`, rows `w..`), older linear rows dropped for it; why: 502 against the contact solve's 521, where the old one read 344.
- 2026-12-24 Decided: sharp lower edge at the rear corner in the model, broken by hand on the part; why: the kernel cannot round it, and the peak is now smooth and repeatable.
- 2026-12-24 Decided: SolidWorks not used; alternative the wing drawn there as the last session advised; why: this task holds no SolidWorks lane (`needs_sw: none`), and gmsh builds the shape cleanly in another order.


## Next steps
1. **Choose how the corner gets its room (coordinator).** (a) R12 / 1.5 and about 1 mm off the handle's nose near (-222, 10.5 to 11.5, 16 to 22), if the handles being redesigned in HANDLE-DESIGN can take it; or (b) lower the load: a knob that gives at 4000 N (README 6) would bring every spot down by about a fifth (linear estimate, not solved): slot 0.89 to 0.71, R8 corner 0.98 to 0.78, knob 1.27 to 1.0, cable eye 0.84. (b) helps the cable too, but the crushing piece is not designed.
2. **Knob:** start from `f21` (Ø18 x 7, 1.5 mm of metal under the groove). Its groove reads 0.85; the bore's lower edge 0.98 needs a finer mesh or a round instead of the 45 deg edge. The groove sits 1 mm higher: check the cable's line to the cam, or sink the knob's seat 1 mm into the wing. Shoulder 16 then ends at z 9; check it on the full solve. Rank only with the foot free (`F_`, 5-9 min a case here).
3. Slot edge: `rtop=0`, `cham=0.5` in `NEW["shape"]`; if still over 391, the nose or the thickness, checked on the full solve.
4. Then one full solve (32 min on Winder for 125 000 nodes), `fit_fine` and `fit_5350` for the shape that passes. `fit_fine` of today's failing shape is still finishing on Winder with nobody waiting for it; its result is not needed.
5. `export`, `clear`, `python -m docs.dryfire.parts.picture old.stl new.stl`, `tools.inside_corners --axis y`, then the question. No STEP or picture is committed, because the shape does not pass.

## Open for Gabriel
Nothing yet. Once a shape passes: "Are you okay for changing the cable mount (thicker arm, wider cable knob, a thicker screw whose head stands up, two screws to buy, cables 2.4 mm longer, less finger room at the safety button), for the purpose of it not bending in a dry fire?"
