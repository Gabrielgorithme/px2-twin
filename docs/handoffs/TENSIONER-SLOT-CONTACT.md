# TENSIONER-SLOT-CONTACT: the slot-edge peak is real, not a load-model artefact; it yields locally from about 3070 N of cable

## Result (session 1, 2026-12-22)
Status: ready.
Decided: the knob joint is solved twice, tightened (6.5 kN of screw tension) and finger-loose, because the answer depends on it.
- **166 MPa/kN is not an artefact of the load model.** The peak is the tension at the side of the slot's forward end,
  B(-187.7, 36.4, 17), where nothing touches the wall. In contact it stays there: 103 MPa/kN (shot) and 152 (3245 N) with a
  tight screw, 188 with a loose one. Tight, it does not scale with load: use the values below, not a per-kN number.
- **Shot, 1349 N: 139 MPa tight, u 0.41 on 338; 253 MPa loose, u 0.75.** Both under 0.85.
- **Dry fire 3245 N (EA 272), tight: 492 MPa elastic, converged (-0.1 %), u 1.07 on 460.** The edge starts to yield near
  3070 N; at 3005 N it is at about 447 MPa, u 0.97 (both interpolated).
- **Dry fire 3481 N (EA 313), elastic-plastic:** tight, 1.0 mm3 yields, 0.36 mm deep in a 4.4 mm wall, 0.12 % plastic strain.
  Loose, 4.5 mm3, 0.9 mm deep, 0.5 %. A local spot, so the spec's stop line is not met.
- **So the slot edge governs the Tensioner's dry fire, ahead of the rear corner** (u 0.81 at 3245 N). It breaks "no yield"
  (ledger #28, real limit; its load case waits for Gabriel, G3) at 3245 and 3481 N, not at 3005 N with a tight screw. No CAD
  change made (spec).
- The masked wing value (109-110 MPa/kN) is replaced: it was read on the rim of this same hot spot.
- Auditor, check first: the preload and its measurement, the loose case's meaning, the interpolated 3005 / 3070 N figures.

## Numbers
Simulated (CalculiX) on assumed preload, friction and supports; loads from DRYFIRE-EA-LOAD (E 37). All in
`docs/tens_resolve/slot_contact/results.json`. "Old model" = cosine bearing, 164.3 MPa/kN on this mesh.

| Load | Screw | Slot edge, von Mises | Allowable | u | Old model | Mesh |
|---|---|---|---|---|---|---|
| Shot, 1349 N | tight | 139 MPa | 338 | 0.41 | 222 | one density, h 0.25 |
| Shot, 1349 N | loose | 253 MPa | 338 | 0.75 | 222 | one density, h 0.4 |
| Dry EA 222.5, 3005 N | tight | about 447 MPa | 460 | 0.97 | 494 | interpolated, not solved |
| Dry EA 272, 3245 N | tight | 493 / 492 MPa | 460 | **1.07** | 533 | two densities, h 0.4 / 0.15: converged |
| Dry EA 313, 3481 N | tight | yields: strain 0.12 %, 1.0 mm3 | 460 | > 1 | 572 | one density, h 0.4 |
| Dry EA 313, 3481 N | loose | yields: strain 0.5 %, 4.5 mm3 | 460 | > 1 | 572 | one density, h 0.4 |

| Quantity | Value | Note |
|---|---|---|
| Spec's own true peak, 3117 N (superseded by 3245) | about 468 MPa, u 1.02 | interpolated; the old model's 517 |
| Loose, 2697 N | 0.4 mm3 yielded | yield starts near 2450 N (188 MPa/kN) |
| Peak contact pressure, shank on wall | 272 (shot, tight), 1530 (3245, tight), 2170 (3481, loose) MPa | at the wall's top edge, z 17: a sharp edge, not converged |
| Average bearing, 1.5 Ts / (6 x 6.6) | 132 MPa at 3481 N | AS-SIZE's hand check on today's wall; guideline 250 (#9) |
| Clamped rim, knob on the wing's top edges | 333 MPa von Mises at the shot, tight | compression at a sharp edge; 268 with no cable (coarser mesh), so mostly steady clamp load |

**Model.** The +y half of his 2026-12-22 part, cut at its mirror plane; handle clamp as before. The STEP was exported from
`Tensioner.SLDPRT` b286aa92291e, which is still the file's hash today. Knob (6061) bonded to the screw head; screw, nut and
washer one steel body, smooth d 6.0 shank, drawn as M6x20. Three contacts: knob on wing, shank on slot wall, washer under wing.
Friction 0.2 tight, 0 loose. The loaded solves have 38 000 to 63 000 nodes, meshed under the 2.8 GB guard; the largest took
4.2 GB, on Winder. Forces balance in every solve. The old load model gives 164.3 MPa/kN here against 167.5 on the full part.

**Limits of the model.** The preload is an assumption between two bounds; nothing says how tight he will turn the screw. The
plastic curve above 460 MPa (530 at 8 % strain) is assumed. The knob sits at the slot's end, touching, 0.5 mm forward of (b).

## Decisions
- 2026-12-22 Decided: 3245 and 3481 N instead of `loads.json`'s 3117 N; DRYFIRE-EA-LOAD replaced that load. 3117 is interpolated.
- 2026-12-22 Decided: knob at the slot's forward end; alternative (b). A joint that slips ends there, and the shank rests on the
  same end arc the old model loaded.
- 2026-12-22 Decided: preload made by an overlap of 0.04 mm at the washer; read in the solved screw as 6.5 kN with no cable.
- 2026-12-22 Decided: contact stiffness 3 x E, contact only on the loaded side of the wall. Stiffer contact on the whole wall
  took minutes per iteration; those trials were stopped and give no result.
- 2026-12-22 Decided: the wall's top edge and the clamped rims are reported as contact edges, not judged: sharp in CAD,
  compressed, and the peak there depends on the mesh.
- 2026-12-22 Decided: `ready`, not parked: both of the spec's stop lines are clear (shot u under 0.85, yield local).

## Next steps
None for this task. For the coordinator:
- DRYFIRE-REJUDGE takes the slot edge as the Tensioner's governing spot: yield from about 3070 N tight, 2450 N loose.
- Geometry first (lock): more metal round the slot's end (nose R7.45, wall 4.4 mm). To reach u 0.85 at 3245 N the edge stress
  must drop about 21 %. Check it in this model, and check cable clearance over the wider nose.
- The tight screw matters: loose, the shot goes from u 0.41 to 0.75. A torque value belongs on the assembly sheet.
