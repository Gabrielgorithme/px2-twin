# DRYFIRE-PARTS: the new cable mount fits, but is still too weak in three spots

## Result (session 2, 2026-12-24)
Status: continue. **The acceptance is not met**: slot edge u 0.89, knob 1.03, rear corner 1.47 at 5050 N. `Simulated` on `assumed` loads, one density; no second mesh, no 5350 N, no wrapped-rope case (Winder crashed at 16:01 and its queue took the rest).
- **The shape clears its neighbours** at rest and over the cycle: SafetyBolt 0.5 mm (pocket 0.6 deep), OutPlateV2 0.27, MidPlate2 0.3, handle 0.08.
- **Screw passes:** shoulder Ø8 x 16, M6, 12.9: u 0.49 shoulder, 0.53 thread. Its head clears the cable by 1.56 mm (today 1.55).
- **A weak spot nobody had seen, cured:** the inside round between wing and plate top reads 477 MPa in his CAD (u 1.04, linear, fine mesh there). R4 instead of R1.5 cures it.
- **Rear corner, 674 MPa** at one spot where the model's edge round stops short. Probably the model, not shown; the next spot is 395.
- Clamp cap: leave it, 0.1 % not reachable the easy ways (session 1). Cable option, break test, one way to lower the load: README 5 and 6.
- **For Gabriel later:** it shows at arm's length, needs two bought screws, and leaves less room for the finger on the safety button.

Check first: `docs/dryfire/parts/README.md` 2, the `pick` row.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Slot edge, `pick` | 411 MPa at 5050 N | 391 (0.85), 460 yield | 0.89 | simulated, one density | `docs/dryfire/parts/tens.json` |
| Knob, upper bore edge / groove bottom | 474 / 472 MPa | 391 | 1.03 | simulated, one density, cosine load | same |
| Rear corner, worst / next spot | 674 / 395 MPa | 391 | 1.47 / 0.86 | simulated, one density | same |
| Wing root, y 18-24 | 295 MPa | 391 | 0.64 | simulated, one density | same |
| Wing root's top round, CAD | 477 MPa | 391 | 1.04 | simulated, linear | `root.json` cad:t |
| Screw 12.9, shoulder / thread core | 529 / 577 MPa | 1080 | 0.49 / 0.53 | simulated, one density | `tens.json` |
| Pick at 5350 N, second mesh, wrapped rope | - | 1.0 / 0.85 | **not solved** | - | - |
| Clamp cap mouth, now / R1 / R2 | 0.289 / 0.203 / 0.149 % | 0.1 % | not reached | simulated, one density (now: two) | `clamp.json` |
| Cable eye, 14 / 18 / 20 strands | u 1.06 / 0.91 / 0.85 | 0.85 | speed cost up to 0.25 m/s | simulated load, assumed strength | `strands.json` |
| Knob that gives at 4000 N | cable peak 4030 N | - | eye 0.84 | simulated | `slip.json` |
| Bolt energy, 190 gr, old and new | 14.4 J, unchanged | 11 J, a target | - | simulated | `strands.json` |
| Closest moving part, cables / 5x33 dowel | 1.8 / 3.1 mm | touch | - | simulated, mesh distance | `clear_nose.json` |

CAD: the hashes of Tensioner b1686a72, CableKnob 46afc14e and LimbClamp d8b72cd8 matched `docs/cad/DRYFIRE-GAINS/readback.json` in session 1.

## Decisions
- 2026-12-24 Decided: shoulder screw Ø8 / M6 and a plain knob; alternatives M8 countersunk, knob with a spigot, Ø6.5 / M5; why: stock part, nearly five times the bending section, the thin lip disappears.
- 2026-12-24 Decided: knob 5 mm high and shoulder 16; alternatives 4 and 12; why: knob stress 566 to 474 MPa, and the head clears the cable as today.
- 2026-12-24 Decided: wing 4 mm deeper with a pocket over the SafetyBolt; alternative 3.4 mm everywhere; why: the slot edge is already over target and needs the depth.
- 2026-12-24 Decided: R4 at the wing's top round; why: u 1.04 there in his CAD.
- 2026-12-24 Decided: clamp cap unchanged; alternatives mouth round R1 or R2, longer cap; why: 0.1 % not reached, the slot face gets worse, no room beside the cam.

## Next steps
1. **Build the wing in SolidWorks on a copy** (README 3), not in `geom.py`: gmsh's kernel failed or crashed on most corner variants, and SolidWorks should run the lower-edge round on into the block. Export STEP and give it to `tens.py` in place of `G.wing`.
2. Slot edge, 5 % over: a round R1 at the slot's top instead of 0.5 x 45 deg. Nose 14.5 only with a smooth front (R6 to R8 fail in gmsh).
3. Knob: solve `pick_wrap` first, the real rope case. Still over: Ø16 with a 0.5 mm thicker wall under the groove (check the cable eye and the head's 1.56 mm), or steel.
4. Then `pick`, `pick_fine` (163 000 nodes) and `pick_5350`; `pick` took 12-23 min on Winder plus the queue.
5. `export`, `clear`, `python -m docs.dryfire.parts.picture old.stl new.stl`, then the question. Drafts of the STEP and picture are not committed, because the shape does not pass.

## Open for Gabriel
Nothing yet. Once a shape passes: "Are you okay for changing the cable mount (thicker arm, a thicker screw whose head stands 5.5 mm above the knob, two screws to buy, less finger room at the safety button), for the purpose of it not bending in a dry fire?"
