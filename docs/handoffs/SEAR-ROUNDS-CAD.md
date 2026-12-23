# SEAR-ROUNDS-CAD: both rounds are in his sear; its two weak spots drop from u 0.90 and 0.86 to 0.76 and 0.79

## Result (session 1, 2026-12-23)
Status: ready. Saved in his CAD: `Components/Sear.SLDPRT` only, the other 210 files are byte-identical.
- **Nose-arm corner R0.75 -> R1.5: 305 -> 258 MPa, u 0.90 -> 0.76. Axle lugs R2.0 -> R2.2: axle bore 290 -> 266 MPa, u 0.86 -> 0.79**
  (simulated, 408 N, stiffest block, two densities within 2.1 %). Solved by SEAR-ROUNDS-DRAFT; the saved part's export is the same
  shape (0.000 mm between meshes), so nothing was solved again.
- **Smallest room of the added metal over the coupled swing: 0.40 mm** (lug to release block; guideline 0.2), simulated by the draft. Read in his
  assembly at the drawn pose: 0.44 mm there, 0.59 mm to both trigger halves, 1.52 mm to the block dowel.
- 0 rebuild errors, both edited sketches fully defined; nose, holes, pins and the spring's flank unchanged.
- Backup: `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-23_CAM-STRONGER-CAD_run2_round3.zip`.
- **`cad_sync` passes the Sear** (mass +0.71 %, under its 1 %), but refuses the read as a whole for LeftCam, MirrorLeftCam, TriggerLeft,
  SearNeedle and M4x14. This task touched none of them (Next steps). Until the resync the twin draws the old sear.

Picture, old against new: `docs/cards/SEAR-ROUNDS-CAD_done.png`.
Auditor first: `docs/cad/SEAR-ROUNDS-CAD/CHANGE_LOG.md`, `edit.replay.json`.

## Numbers
Limits: 338 MPa fatigue at 408 N, 460 MPa at 600 N (#24); target u 0.85 (#23); 0.2 mm between moving outlines (#19, guideline).
Stresses from `docs/fe/sear_stop/rounds.json`, swing room from `docs/cad/SEAR-ROUNDS-CAD/room.json`.

| Quantity | Old | New | u old -> new | Margin to target | Label |
|---|---|---|---|---|---|
| Nose-arm corner, 408 N, h 0.1 / 0.05 | 299 / 305 MPa | 256 / **258** | 0.902 -> 0.762 | +12 % | simulated |
| Roller-axle bore, 408 N, h 0.1 / 0.05 | 291 / 290 MPa | 265 / **266** | 0.858 -> 0.786 | +8 % | simulated |
| Nose-arm corner, 600 N, h 0.1 | 395 MPa | 335 | 0.858 -> 0.727 | +17 % | simulated, one density |
| Roller-axle bore, 600 N, h 0.1 | 382 MPa | 351 | 0.830 -> 0.763 | +11 % | simulated, one density |
| Added metal to TriggerReleaseBlock, swing | - | **0.40 mm** | | 0.20 mm | simulated, rigid |
| Added metal to TriggerLeft / TriggerRight, swing | - | 0.55 mm | | 0.35 mm | simulated, rigid |
| Added metal to NutStopSleeve (corner), swing | - | 0.69 mm | | 0.49 mm | simulated, rigid |
| Added metal to TriggerBlockDowel, swing | - | 1.47 mm | | 1.27 mm | simulated, rigid |
| Volume | 952.420 mm3 | 959.171 | | | read from his CAD |

The bore values leave out SEAR-7075B's 1.5 fretting factor (SEAR-EDGE: report it, don't apply it). With it the axle bore would be u 1.18
(was 1.29); it matters only if the axle is pressed in the cheeks.

`room.json` used the 12-22 meshes. Since then `cad_sync` finds one shape change in the trigger group: TriggerLeft's safety pocket, a cut away from the sear.

## Decisions
- 2026-12-23 Decided: use the draft's solves and room instead of repeating them; why: spec step 0, and the saved shape is the solved one.
- 2026-12-23 Decided: `Sketch3` of the Sear stays under-defined; why: it was so before, no feature uses it, and the spec allows no other change.
- 2026-12-23 Decided: the pull minimum is not judged again; why: the read finds no moved trigger rest or rest bush, and the edit moved no face the
  pull depends on. `CAD_BENCH_REST_DEG` is not on main (PULL-CHECK-ALIGN is unmerged), so there was nothing to set.
- 2026-12-23 Decided: leave the accepts to the coordinator, as SAFE-POCKET-CAD did.

## Next steps
Coordinator:
1. The refused read is `data/cad_sync/pending/2026-12-23_searrounds.pending.json`. TriggerLeft, SearNeedle and M4x14 are the findings SAFE-POCKET-CAD
   already listed. LeftCam and MirrorLeftCam (+1.14 % mass) were saved at 09:36 today by CAM-STRONGER-CAD (branch not merged here); validating and accepting them belongs to that task.
2. Take the Sear into CAD-RESYNC-LAST (mesh set, `docs/fe/inputs` STEP): `docs/cad/SEAR-ROUNDS-CAD/Sear_saved.step`.
