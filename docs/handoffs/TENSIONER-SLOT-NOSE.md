# TENSIONER-SLOT-NOSE: nose round the knob slot R7.45 -> R10 in his CAD; dry fire u 1.07 -> 0.79 and 1.17 -> 0.84

## Result (session 1, 2026-12-22)
Status: ready.
Decided: one dimension of his own sketch, `Sketch10` D2 (outer radius round the slot's end), 7.45 -> 10.0 mm. The wall round the
slot goes from 4.4 to 6.95 mm. Same outside contour, same cutters and set-up; +4.3 g. Saved in `Tensioner.SLDPRT`
(b286aa92... -> 02bd291f...), 0 rebuild errors.
- **Dry fire 3005 N: 493 -> 362 MPa, u 1.07 -> 0.79. 3245 N: 539 -> 385 MPa, u 1.17 -> 0.84**; the finer mesh reads 373 (-3 %).
  Both are under the 0.85 target, so the edge no longer yields.
- **Shot: 175 -> 169 MPa, u 0.52 -> 0.50.**
- The peak did not move to a worse place: both sides of the slot's end now carry about the same (385 and 375 MPa).
- The rear corner (R3 + R1.5, untouched) reads the same as before on the same mesh (+0.2 %): u 0.81 at 3245 N, close behind the slot.
- R9.5 was not enough (u 0.86 at 3245 N); R10 is the smallest 0.5 mm step that passes.
- Room: nothing within 4.6 mm of the added metal except the knob's own parts and the cable, which passes 0.52 mm above it as before.
  Over the whole twin cycle, folded lever included, the closest moving part is the rear pin at 5.6 mm.
- Only that file changed out of 303. Backup path: `docs/cad/TENSIONER-SLOT-NOSE/CHANGE_LOG.md`.
- Auditor, check first: `results.json` (`r100:*`), `root.json`, `readings.json` in `docs/tens_resolve/slot_nose/`.

## Numbers
Slot edge, von Mises. Simulated (CalculiX) in TENSIONER-SLOT-CONTACT's contact model, unchanged: low clamp 4.17 kN, friction 0.2 and
supports `assumed`. One density (h 0.4) except where two values are given. Limits: ledger #24; target 0.85: #23.

| Load | Limit MPa | Old MPa | u | New MPa | u | Margin to the limit |
|---|---|---|---|---|---|---|
| Shot 190 gr, 1349 N | 338 fatigue | 175 | 0.52 | **169** | **0.50** | 2.0 |
| Dry fire EA 222.5, 3005 N | 460 yield | 493 | 1.07 | **362** | **0.79** | 1.27 |
| Dry fire EA 272, 3245 N | 460 yield | 539 / 538 | 1.17 | **385 / 373** (h 0.4 / 0.15) | **0.84** | 1.20 |
| Rear corner, 3245 N (ratio 1.002 to the old part, one density, on the converged 114.3 MPa/kN) | 460 yield | 371 | 0.81 | 372 | 0.81 | 1.24 |
| Dry fire EA 313, 3481 N (outside the spec) | 460 yield | yields, 2.1 mm3 | > 1 | about 413, scaled from 3245 N, not solved | 0.90 | 1.11 |

Shapes, at 3245 N, one density. Wing = highest value more than 8.5 mm from the slot end's centre:

| Shape | Slot edge MPa | u | Wing MPa | Added volume mm3 |
|---|---|---|---|---|
| Old, R7.45, wall 4.40 | 539 | 1.17 | 280 | - |
| R8.5, wall 5.45 | 452 | 0.98 | 228 | 581 |
| R9.5, wall 6.45 | 397 | 0.86 | 211 | 1205 |
| **R10, wall 6.95 (saved)** | **385** | **0.84** | 213 | 1544 |
| Leg moved 2 mm forward, R7.45 | 528 | 1.15 | 277 | 362 |

| Room for the new nose | mm | Label |
|---|---|---|
| Cable (0.2 guideline, #19), Load and Preload, before = after | 0.52 | measured in CAD |
| Cable through the twin's dry fire and ring-down | 1.8 | simulated |
| Carriage rear pin at the rear stop, closest moving part | 5.6 | simulated |
| Carriage plate, lever, sear, nut | 11 or more | simulated |
| Outer slider plate / nearest limb, at rest | 4.6 / 33.6 | mesh distance / measured in CAD |

Sources: `docs/tens_resolve/slot_nose/` (`clearance.json`, `readings.json`), `docs/cad/TENSIONER-SLOT-NOSE/readback.json`.
The knob slides in the slot, which is unchanged (18 wall faces identical); the handles are bolted and do not move.
The cable lies above the wing's top face at every knob position, so its gap does not depend on where the knob sits.
Picture: `docs/cards/TENSIONER-SLOT-NOSE_done.png`.

## Decisions
- 2026-12-22 Decided: R10; alternatives R8.5 and R9.5 miss the target at 3245 N. A larger radius has room but was not needed.
- 2026-12-22 Decided: no "rounded outer edge" shape. It takes metal off the outer edge (305 MPa) and gives none to the slot's edge (539).
- 2026-12-22 Decided: wider and longer are one shape here: D2 is concentric with the slot's end, so it grows both together.
- 2026-12-22 Decided: moving only the leg is no help; the wall round the slot's end stays 4.4 mm.
- 2026-12-22 Decided: judged on the higher of the two meshes (385), although the finer one reads 373.
- 2026-12-22 Decided: old STEP kept, new one is `docs/fe/inputs/Tensioner_2026-12-22_nose.step`, with its row in `derived.json`;
  no cad_sync accept.
- 2026-12-22 Accepted side effect: `Sketch6` is tied to the leg's front edge, so the plate's front edge between y 13.8 and 17
  moves back by at most 0.3 mm. The rear corner's check above covers it.

## Next steps
None for this task. The next CAD-RESYNC picks up the part (twin mesh, cad_sync reference, mass +4.3 g).
