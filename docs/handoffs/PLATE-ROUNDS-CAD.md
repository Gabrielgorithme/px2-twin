# PLATE-ROUNDS-CAD: both rounds are in his CAD, the right plate's weakest corner drops from u 0.984 to 0.846

## Result (session 2, 2026-12-22)
Status: ready. Session 2 corrected the screw-seat instructions only; CAD and FE untouched.
- **Saved in his CAD, read back from disk:** `PlateSliderV3_M` has a 1.2 mm round at the lane-to-head corner and a **0.30 mm** round (not
  0.35) in the screw recess. `IgliCoating` has the matching relief slot, `M2.5x16` a broken under-head edge. 227 other CAD files are unchanged.
- **Stress, both rounds solved together on the CAD export:** lane corner 286 MPa, **u 0.846**; recess corner 283 MPa, **u 0.836**; everything
  else 0.711 or less. Converged. The lane has only 0.5 % to the 0.85 target, but 15 % to the real limit.
- **Screw seat: select the screw or break its edge.** The recess flat is D4.2; ISO 4762's D4.18 is a *minimum*, so a good screw can be too wide and
  ride on the round. Ring under the head must be D4.1 to D4.2 (a full D4.5 head needs a **0.15 mm** break), head centred, checked with ink:
  steps in `MACHINING_NOTES.md`. Pressure at D4.18 is 249 MPa against the 250 guideline (ledger #9). Torque unchanged.
- **Nothing touches** folded or cocking. Smallest gap at the round: 0.32 mm to the liner, 0.24 mm to MidPlateV2 in plane (0.19 mm corner to corner).
- **Tool:** D0.6 ball end mill (R0.3), long neck. In `docs/mfg/MACHINING_NOTES.md`.
- Backup: `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-22_PLATE-ROUNDS-CAD_run2.zip`. Picture: `docs/cards/PLATE-ROUNDS-CAD_done.png`.
- Auditor first: `docs/cad/PLATE-ROUNDS-CAD/CHANGE_LOG.md`, `fe_rounds.json` (row `saved`), `sweep.json`, `room_saved.json`.

## Numbers
Stress: cocking to the rear stop, E37 = E40 solve x 37/40, fatigue 338 MPa, target u 0.85 (ledger #23, #24). Files in `docs/cad/PLATE-ROUNDS-CAD/`.

| Quantity | Value | Limit / target | u or margin | Label | File |
|---|---|---|---|---|---|
| Lane corner, final shape | 285.8 MPa (before: 321.6) | 338 / 287.3 | u 0.846 | simulated, two densities +0.2 % | `fe_rounds.json` saved, saved_coarse |
| Recess corner, final shape | 282.5 MPa (before: 332.7) | 338 / 287.3 | u 0.836 | simulated, converged +0.4 % | same, saved |
| Same recess shape on the study's geometry | 286.0 MPa | same | u 0.846 | simulated, converged +1.2 % | same, 4.8:0.3 |
| Recess round 0.35 | 271.7 MPa | same | u 0.804 | simulated, converged | same, 4.8:0.35 |
| Recess widened to D5.0, round 0.35 | recess 309, lane 296 MPa | same | u 0.915, 0.876 | simulated, one density | same, q5.0:0.35 |
| Head pressure, 0.30 / 0.35 round | 249 / about 272 MPa | 250, a guideline; yield 460 | 0.54 / 0.59 on yield | assumed friction (CAR-W) | `spacer_joint_metrics.json`, audit |
| Head above the flat, D4.5 head, break 0.05 / 0.10 / 0.15 mm, centred | 0.017 / 0.004 / 0 mm | 0 | 0.15 needed | computed (R0.30 from r 2.10) | here |
| Same, ring D4.2 / D4.1 / D4.0, head 0.1 mm off centre (D2.7 hole) | 0.017 / 0.004 / 0 mm | 0 | centre the head | computed | here |
| Round to inner right liner, in plane, folded | 0.32 mm | 0.2, a guideline | ok | measured on CAD | `room_saved.json` |
| Round to MidPlateV2, in plane, folded | 0.24 mm at y 7.45, 0.21 at its face (study) | 0.2, a guideline | ok | measured on CAD | `room_saved.json`, `room2d.json` |
| Plate to MidPlateV2, shortest line, folded | 0.19 mm (0.30 before) | > 0 | clear | measured on CAD | `sweep.json` |
| Plate to inner right liner, shortest line | 0.088 mm (0.10 before) | > 0 | clear | measured on CAD | `sweep.json` |
| Cocking travel, smallest gap that belongs to the round | 1.19 mm, the cord | > 0 | clear | computed (PLATE-CORNER-FILLET) | `room2d.json` |

`sweep.json`: 30 folding poses and 10 cocking poses in SolidWorks, against every nearby fixed part. The only contact is the outer
liner (IgliCoating-6), which the plate's flat outer face slides on, before and after alike. The 0.10 mm to the inner liner is the drawn side
play between the flat faces; near the foot of the round it is 0.012 mm less, below his 0.05 mm precision.

## Decisions
- 2026-12-22 Decided: recess round 0.30 mm; alternatives 0.35, wider recess. Restated in session 2 with 4.18 as a minimum: 0.30 accepts a
  standard screw with a ring of D4.18 to D4.2 as bought and keeps 249 MPa; wider ones need up to 0.15 mm off the edge. 0.35 needs D4.1, below the standard's
  minimum, so every standard screw would be filed, at 272 MPa. Both are under u 0.85, and a D0.6 ball mill is a stock size.
- 2026-12-22 Decided: recess stays D4.8. Widening thins the 0.40 mm wall to the string window and raises both corners. D5.1 not solved: D5.0 already fails.
- 2026-12-22 Decided: no relief groove, no smaller-headed screw. A groove cut by a ball mill eats the bearing ring from D4.2 inwards; a smaller head has less
  bearing area than the 249 MPa ring needs. By geometry, not solved.
- 2026-12-22 Decided: draw M2.5x16 with a 0.16 x 45 deg under-edge, ring D4.18. The sharp D4.5 edge would have overlapped the round by 0.04 mm.
  It shows the screw as it must be fitted, not as every bag delivers it. dw min 4.18, dk max 4.5: a web search summary of an ISO 4762:2004 reprint and a
  Misumi table; the standard itself was not opened.
- 2026-12-22 Decided: liner relief as its own cut in IgliCoating, on all four liners. The pocket sketch is shared with MidPlateV2, and one part number is simpler.
- 2026-12-22 Decided: `cad_sync` guard run on the three changed parts (PASS), not the full command, which TRIG-STOP-TRIM's pending halves would stop.

## Next steps
None here. For CAD-RESYNC-NEXT: the twin's mesh still shows the old corners; `OneDrive/PX2/STEP/IgliCoating.step` (12-15) is older than the part
(new export: `docs/cad/PLATE-ROUNDS-CAD/IgliCoating_saved.step`); don't cut the liner from it.
