# PLATE-CORNER-FILLET: r 1.2 brings the corner to u 0.845, but the screw recess beside it is worse and needs a round too

## Result (session 1, 2026-12-21)
Status: needs_human (new CAD change).
- **Lane-to-head corner, right plate:** r 1.2 is the smallest radius tried that meets the target: 285.7 MPa, u 0.845 on
  338 MPa (E37, simulated, two densities +0.7 %). The curve is flat from 1.2 to 1.3 and rises after that, so no radius does
  better than about 0.844.
- **Room:** the tight place is the folded (stowed) position, not the cocking travel. The largest round that touches nothing
  is 0.79 mm at the window edge (0.92 and 2.99 on the other two edges); the plastic liner IgliCoating stops it. r 1.2 fits
  if the inner liner's pocket edge is cut back about 0.7 mm locally (1.4 mm2, gives 0.3 clearance). To the metal
  (MidPlateV2) r 1.2 keeps 0.21 mm, against the 0.2 mm guideline (ledger #19).
- **New finding, governs the right plate:** the floor corner of the M2.5 screw counterbore, 0.40 mm from the window and
  sharp in the CAD, reads 333 MPa, **u 0.984**, today even with a 0.2 mm cutter corner. The lane fillet alone leaves it at
  0.960, over the 0.85 target (a design target miss, under the u 1 fail line). A 0.35 mm round there gives 0.802.
- **Left plate:** u 0.687 with r 0.75, solved (was a 0.62 estimate). It has no counterbore. No change needed.
- No CAD touched. Both SLDPRT SHA-256 still equal PLATE-R075-CHECK's.
- Auditor first: `docs/fe/plate_corner_fillet/results.json`, `room2d.json`, and the counterbore case in `solve.py`.

## Numbers
All stresses: cocking to the rear stop, E37 = E40 solve x 37/40, simulated, two densities within 5 %. Fatigue 338 MPa,
yield 460 (ledger #24), target u 0.85 (ledger #23). Source `docs/fe/plate_corner_fillet/results.json`.

| Right plate, lane-to-head corner | Peak MPa | u fatigue | u yield | In-plane gap folded, liner as is / MidPlateV2 (mm) |
|---|---|---|---|---|
| r 0.75 (today; PLATE-FIX's 321.6 reproduced) | 321.6 | 0.951 | 0.699 | 0.03 / 0.32 |
| r 1.0 | 294.4 | 0.871 | 0.640 | -0.14 / 0.27 |
| **r 1.2** | **285.7** | **0.845** | 0.621 | -0.28 / **0.21** |
| r 1.25 | 285.4 | 0.844 | 0.620 | -0.31 / 0.20 |
| r 1.3 | 287.0 | 0.849 | 0.624 | -0.35 / 0.18 |
| r 1.5 | 312.6 | 0.925 | 0.680 | -0.51 / 0.09 |
| r 2.0 | 316.5 | 0.936 | 0.688 | -0.91 / -0.15 |

| Right plate, counterbore floor corner | Lane fillet | Peak MPa | u fatigue |
|---|---|---|---|
| 0.2 mm round | 0.75 | 332.7 | **0.984** |
| 0.2 mm round | 1.25 | 324.6 | 0.960 |
| same, screw held on radius 1.9 instead of 2.2 (sensitivity) | 1.25 | 310.7 | 0.919 |
| 0.35 mm round | 1.25 | 271.2 | 0.802 |
| 0.5 mm round | 1.25 | 243.0 | 0.719 |

| Left plate | Peak MPa | u fatigue | Label |
|---|---|---|---|
| r 0.75 | 232.1 | 0.687 | simulated, converged |
| r 1.25 | 231.8 | 0.686 | simulated, converged |

| Room, both plates (mirror images) | Window edge | Kink edge | R3 end | Label |
|---|---|---|---|---|
| Largest r touching nothing (liner) | 0.79 | 0.92 | 2.99 | swept on CAD outlines, `room2d.json` |
| Largest r keeping 0.2 to MidPlateV2 | 1.23 | 1.45 | 1.43 | same |

Cocking travel: upright, the corner's lowest point is at z 27.2, 1.8 mm above the body's highest point (25.4) all the way. The cord passes 1.19 mm from the round's
end face at the rear stop (computed from CAR-W's seat geometry). FrontSpacer clears by over 1 mm.

**For the CAD worker** (`docs/fe/plate_corner_fillet/fillet_sketch.png`): one R1.2 fillet on the three edges of
PlateSliderV3_M. It ends flush with the window wall. Over the last 2.3 mm of the R3 arc the floor is narrower than 1.2, so
the outline face trims it ("Keep surface"); it fades to zero width where the head wall becomes the outline: no wedge, no
free step.

## Decisions
- 2026-12-21 Decided: name r 1.2, not 1.25; same stress within 0.1 %, and it keeps 0.21 mm to the metal.
- 2026-12-21 Decided: recommend the right plate only; the left is at 0.687 and would need its liner cut for nothing.
- 2026-12-21 Decided: solve the counterbore corner too; the r 1.25 solve showed its mesh reading over the lane corner, so
  rating the lane alone would have been misleading.
- 2026-12-21 Decided: include IgliCoating-5 (left inner liner): it is hidden in the CAD, so the twin's mesh set lacks it.
- 2026-12-21 Decided: the fillet stops at -6 deg on the R3 arc in the FE model only, 4 mm from the peak (PLATE-FIX's way).

Limits of this work: the rise at r 1.5 and 2.0 sits where the round's foot passes the end of the 1.25 mm straight window
edge; whether the model's edge there exaggerates it was not isolated. The counterbore rows use r 1.25 at the lane, not 1.2
(the lane stress differs by 0.1 %). Screw preload is not in the load case (as in PLATE-FIX).

## Next steps
After a yes, one CAD task: R1.2 on the right plate, 0.35 mm round on the counterbore floor, the inner right liner's pocket
edge (outline in `room2d.json`, `trim.r1.2`), then the stow sweep in SolidWorks. It must also settle the screw seat: the flat
drops from the Ø4.18 bearing ring to Ø4.1, so head bearing goes from 249 to about 270 MPa (estimate) against CAR-W's 250
(an allowable taken from TRIG-FIX; yield is 460). Rerun: `python docs/fe/plate_corner_fillet/solve.py R:1.2` (cached).

## Open for Gabriel
Are you okay for adding a 1.2 mm round at the plate-to-head corner and a 0.35 mm round at the bottom of the screw recess, on
the right carriage plate, for purpose of longer fatigue life? Picture: `docs/cards/PLATE-CORNER-FILLET_corner.png`.
