# DRYFIRE-PARTS-SLIM: the cable mount is 14.0 mm tall, fits 15 mm stock and holds the dry fire

## Result (session 1, 2026-12-25)
Status: ready. Shape `w13`, whole part with contact and rope load (`simulated` on `assumed` loads):
- **Whole height 14.0 mm** (limit 14.5; today 12.6, `s9` 16.6). Arm 10.0 mm thick (7.6, 11.6), mount 74.7 g (59.9, 87.4).
- **5050 N: worst spot u 0.79 on both meshes** (slot edge 362 / 361 MPa of 460). **5350 N: 0.84** (386 MPa), one mesh. Target 0.85, limit 1.
- **Safety button to the arm: 2.5 mm** (today 3.9, `s9` 0.5), the same at Safe, Fire and over-push.
- How: the arm's top goes up 1 mm as well as its underside down 1.4, with the cable at the height `s9` gave it. The knob is smaller, Ø18 x 5, without the thin lip under the cable. The screw head stands 2 mm lower above the arm than in `s9`.
- Two spots, not refined in the second mesh, agree less well between the solves: rear corner 347 / 312 MPa (11 %), middle pocket 359 / 335 (7 %). The higher one is used.
- Parts to buy differ from `s9`: shoulder screw 12 long instead of 16, and a large hard washer. Nothing in his CAD was touched.

Check first: README 8; `tens.json` rows `w13`, `w13_fine`, `w13_5350`; `rope()` and `band()` in `tens.py` (the load on the uneven groove).

## Numbers
| Quantity | Value | Limit / target | u | Label | Source file |
|---|---|---|---|---|---|
| Whole height | 14.0 mm | 14.5 | - | read off the STEP | `docs/dryfire/parts/Tensioner_slim.step` |
| Slot edge, 5050 N | 362 / 361 MPa | 391 (0.85), 460 yield | 0.79 | simulated, two densities | `docs/dryfire/parts/tens.json` w13, w13_fine |
| Middle pocket's corner | 359 / 335 | 391 | 0.78 | simulated, two solves, same local mesh, 7 % apart | same |
| Rear corner | 347 / 312 | 391 | 0.75 | simulated, two solves, same local mesh, 11 % apart | same |
| Arm's front edge at the root | 323 / 316 | 391 | 0.70 | simulated, two densities | same |
| Knob, foot's edge, squeezed | 327 / 363 | 391 | 0.79 | simulated, one node, still climbing | same |
| Knob, groove / bore | 275 / 283 | 391 | 0.60 / 0.62 | simulated, higher of two densities | same |
| Screw 12.9, thread core | 396 / 387 | 1080 | 0.37 | simulated, two densities | same |
| Worst spot at 5350 N, slot edge | 386 | 460 | 0.84 | simulated, one density | `tens.json` w13_5350 |
| Large washer at the nut's edge | 453 | 300 HV washer | - | simulated, one density, nut drawn narrow | README 8 |
| Button to arm | 2.5 mm | aim 2 | - | simulated (mesh distance) | `overlap.py`, README 8 |
| Closest over the cycle: sear / moving cable | 1.27 / 0.79 mm | no contact | - | simulated | `clear_nose_slim.json` |
| Mass, mount / knob | 74.7 / 1.8 g | - | - | simulated | `export_slim.json` |
| Each cable longer than today | 2.4 mm (`s9` 3.9) | - | - | hand geometry | README 8 |

Bolt energy 14.4 J, unchanged (cable stiffness and limbs not touched). Shapes: `Tensioner_slim.step`, `CableKnob_slim.step`; named dimensions, today / `s9` / slim, in README 8.
Geometry basis: `docs/cad/DRYFIRE-GAINS/Tensioner_c325.step`, whose CAD hash DRYFIRE-PARTS matched; not read back again here.

## Decisions
- 2026-12-25 Decided: arm raised 1 mm, underside 1.4 mm down; alternatives underside only (too weak by hand), arm up 2 mm (rear corner 431 to 539 MPa), knob sunk in the arm; why: metal on top also shortens the cable's lever.
- 2026-12-25 Decided: knob cut back to Ø16 below the groove; alternative the 0.5 mm lip, 520 MPa; why: the lip opens and holds nothing, the arm is 0.5 mm under the cable.
- 2026-12-25 Decided: rope load on an equal height above and below its middle; alternative the whole uneven groove; why: that one lifts the knob with 3250 N, which a rope cannot do.
- 2026-12-25 Decided: M8 large washer Ø24 x 2, 300 HV; alternative Ø16; why: it takes the slot's lower rim out of the highest spots.
- 2026-12-25 Decided: shoulder 12 and knob 5 high; alternative 16 and 6 or 7; why: screw head lower.
- 2026-12-25 Decided: 14.0 mm, nose R14, knob Ø18 (`w13`) instead of stopping at 14.5, R15, Ø20 (`w12`, u 0.77); why: he asked for slimmer, and it still holds the target.
- 2026-12-25 Decided: no pocket over the safety bolt; why: the flat underside already clears it by 2.5 mm.

## Limits of this
- Only today's place in the take-up slot is solved; the screw's undercuts and hand-broken edges are not in the model.
- The arm is still 2.4 mm thicker than today and the screw head's top is 12 mm above it (4.5 today): slimmer than the first idea, not as slim as today's.
- The Ø10 x 12, M8, 12.9 screw is a catalogue size at RS, stock not shown. If only 16 long can be had, the knob must be at least 6.1 high: solve again.
- For the CAD task: the 1.6 mm hole question from `s9` still stands (it is left out here too); break the knob's foot edge 0.3; mesh finer at the rear corner and the pocket when the drawn part is solved.

## Open for Gabriel
Picture: `docs/cards/DRYFIRE-PARTS-SLIM_look.png`.
"Are you okay for changing the cable mount to this slimmer shape, for the purpose of it not bending in a dry fire? It is 14 mm tall, so it fits your 15 mm stock. The arm is 2.4 mm thicker than today, a thicker screw stands up above the cable, and there is 2.5 mm above the safety button (3.9 mm today)."
