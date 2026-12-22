# TENSIONER-SLOT-CONTACT: the slot-edge peak is real; at the specified knob torque it passes yield in every dry fire, as a local spot

## Result (session 2, 2026-12-22)
Status: ready.
Decided: judged at the low end of the knob's specified clamp, 4.17 kN (BOW-PAPER: 5.0-5.6 N·m = 4.17-5.83 kN), the worst for
this edge. Session 1's 6.5 kN was out of spec; it stays as a sensitivity.
- **166 MPa/kN is confirmed in the dry fire, not an artefact of the load model:** contact at the low clamp gives 164 (3005 N)
  and 166 (3245 N) at the same place, B(-187.7, 36.4, 17). At the shot the clamp carries part of the load: 130.
- **Shot, 1349 N: 175 MPa, u 0.52 on 338** (high clamp 0.44, loose screw 0.75).
- **Dry fire, elastic, on 460: 3005 N (EA 222.5) 493 MPa, u 1.07; 3245 N (EA 272) 538 MPa, u 1.17**, converged (-0.1 %).
  High clamp: u 1.00 and 1.10. Yield starts near 2840 N (low) and 3010 N (high), interpolated / extrapolated.
- **Dry fire 3481 N (EA 313), elastic-plastic:** 2.1 mm3 yields, 0.5 mm deep in a 4.4 mm wall, 0.21 % plastic strain. A local
  spot, so the spec's stop line is not met.
- **The slot edge governs the Tensioner's dry fire**, ahead of the rear corner (u 0.81 at 3245 N). It breaks "no yield"
  (ledger #28, real limit; its load case waits for Gabriel, G3) at all three loads; only 3005 N at the high clamp sits on the
  limit. No CAD change (spec).
- The masked wing value (109-110 MPa/kN) is replaced: it was read on the rim of this same hot spot.
- Auditor, check first: the clamp read with no cable (`preload_low`, `preload_high`) and the `low_*` rows.

## Numbers
Simulated (CalculiX) on assumed friction and supports; clamp from BOW-PAPER (K 0.16-0.20 assumed); cable loads from
DRYFIRE-EA-LOAD (E 37). All in `docs/tens_resolve/slot_contact/results.json` (`low_*`, `high_*`, `loose_*`; `tight_*` = 6.5 kN).
"Old model" = cosine bearing, 164.3 MPa/kN here. Slot edge, von Mises, MPa:

| Load | Low clamp, 4.17 kN (judged) | u | High clamp, 5.83 kN | u | Loose screw | 6.5 kN, out of spec | Old model |
|---|---|---|---|---|---|---|---|
| Shot, 1349 N (on 338) | **175** | **0.52** | 148 | 0.44 | 253, u 0.75 | 139 | 222 |
| 2700 N (no real case; brackets the yield) | 434 | 0.94 | - | - | yields, 0.4 mm3 | - | 444 |
| Dry EA 222.5, 3005 N (on 460) | **493** | **1.07** | 459 | 1.00 | - | - | 494 |
| Dry EA 272, 3245 N (on 460) | **539 / 538** (h 0.4 / 0.15) | **1.17** | 506 | 1.10 | - | 493 / 492 | 533 |
| Dry EA 313, 3481 N, elastic-plastic: volume | **2.1 mm3** | > 1 | 1.3 mm3 | > 1 | 4.5 mm3 | 1.0 mm3 | 572 elastic |
| same: depth, plastic strain | 0.5 mm, 0.21 % | | 0.36 mm, 0.15 % | | 0.9 mm, 0.5 % | 0.36 mm, 0.12 % | |

Mesh: one density (h 0.4; the 6.5 kN shot h 0.25) except the 3245 N cells with two values. The low-clamp peak sits on the same
spot from 2700 to 3245 N, so the 3245 N check (-0.1 %) also covers 3005 N at the same h.

| Quantity | Value | Note |
|---|---|---|
| Spec's own true peak, 3117 N (superseded by 3245) | about 514 MPa, u 1.12 | interpolated, low clamp; the old model's 517 |
| Loose screw, start of yield | near 2450 N | from 188 MPa/kN at the shot |
| Peak contact pressure, shank on wall, low clamp | 1080 (shot), 1740 (3245 N) MPa | at the wall's top edge: a sharp edge, not converged |
| Average bearing, 1.5 Ts / (6 x 6.6) | 132 MPa at 3481 N | AS-SIZE's hand check on today's wall; guideline 250 (#9) |
| Clamped rim, knob on the wing's top edges, at the shot | 240 (low), 310 (high clamp) MPa | von Mises, compression at a sharp edge; 173 / 240 with no cable (coarser mesh), so mostly steady. Not judged |

**Model.** The +y half of his 2026-12-22 part, cut at its mirror plane; handle clamp as before. The STEP was exported from
`Tensioner.SLDPRT` b286aa92291e, still the file's hash today. Knob bonded to the screw head; screw, nut and washer one steel
body, smooth d 6.0 shank, drawn as M6x20. Three contacts: knob on wing, shank on slot wall, washer under wing. Friction 0.2
clamped, 0 loose. 38 000 to 63 000 nodes in the loaded solves. Forces balance in every solve. The old load model gives
164.3 MPa/kN here against 167.5 on the full part.

**Limits of the model.** Friction is assumed; the loose, frictionless row is the bound for less of it. The plastic curve above
460 MPa (530 at 8 % strain) is assumed. The knob is 6061 here (E 68.9 GPa; `looks.js` has it as 7075, E 71.7): only its
stiffness enters. The knob sits at the slot's end, touching, 0.5 mm forward of (b).

## Decisions
- 2026-12-22 Decided: clamp 4.17-5.83 kN from `docs/established/BOW-PAPER.md`, solved at both ends and judged at the low one;
  replaces session 1's assumed 6.5 kN, which is also above BOW-PAPER's caps (6.20 kN knob lip, 6.34 kN screw).
- 2026-12-22 Decided: 3005, 3245 and 3481 N instead of `loads.json`'s 3117 N; DRYFIRE-EA-LOAD replaced that load.
- 2026-12-22 Decided: knob at the slot's forward end; alternative (b). A joint that slips ends there, and the shank rests on the
  same end arc the old model loaded.
- 2026-12-22 Decided: clamp made by an overlap at the washer (0.026 / 0.036 mm), read in the solved screw with no cable:
  4214 / 5827 N. The low one is 1 % high, worth about 1 MPa.
- 2026-12-22 Decided: contact stiffness 3 x E, contact only on the loaded side of the wall. Stiffer contact on the whole wall
  took minutes per iteration; those trials were stopped and give no result.
- 2026-12-22 Decided: the wall's top edge and the clamped rims are reported as contact edges, not judged: sharp in CAD,
  compressed, and the peak there depends on the mesh.
- 2026-12-22 Decided: `ready`, not parked: both of the spec's stop lines are clear (shot u under 0.85, yield local).

## Next steps
None for this task. For the coordinator:
- DRYFIRE-REJUDGE takes the slot edge as the Tensioner's governing spot: yield from about 2840 N of cable at 4.17 kN of clamp,
  3010 N at 5.83 kN, 2450 N loose.
- Geometry first (lock): more metal round the slot's end (nose R7.45, wall 4.4 mm). To reach u 0.85 (391 MPa) at the low clamp
  the edge stress must drop about 21 % at 3005 N and 27 % at 3245 N. Check it in this model (`low_3245`), and check cable
  clearance over the wider nose.
- The knob's 5.0-5.6 N·m, already in the shopping list's assembly notes, matters here too: loose, the shot goes from u 0.52 to 0.75.
- BOW-PAPER's hand rule for a seated knob head (clamp above 4/π x cable load) asks 4.13 kN at 3245 N and 4.43 kN at 3481 N. The
  band's low end, 4.17 kN, meets the first, not the second; the band was set for 3195 N.
