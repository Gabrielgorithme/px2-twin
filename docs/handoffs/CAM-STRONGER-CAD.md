# CAM-STRONGER-CAD: both cams in his CAD carry the stronger shape; fatigue u 1.02 -> 0.76, margin 1.32

## Result (session 2, 2026-12-23)
Status: ready. Decided: shape s13 plus one small round (R0.2) that s13 needed; both cams saved, 0 rebuild errors.

- **190 gr shot, Ts 1415.7 N, limb E 37, cord 222.5 kN (simulated, linear):** highest stress 255 / 253 MPa at h 0.06 / 0.04 mm on the
  real SolidWorks export, limit 338: **u 0.76, margin 1.32** (1.3 asked; 0.85 target met). At his stiffest cord (EA 313, Ts 1471 N) **1.27**,
  under 1.3: reported beside, not the judged case.
- **s13's "converged" run-out was wrong.** The pad's run-out meets the hub foot in a truly sharp inside corner: 234-272 MPa at h 0.04-0.025,
  then 410 at h 0.016, so no converged value. `Fillet_RunoutCrease_R02` brings it to 129 / 129 MPa.
- **A second sharp corner stays in the CAD:** the cable groove's end corner (1.59, 11.02, -0.6), there before this edit, now carries load. With the
  corner modelled at R0.1 it is 152 / 151 MPa, u 0.45. It holds only if his cutter leaves a radius there; 0.1 mm is assumed.
- **Dry fire at 3481 N: u 1.42** (one density, scaled from 3005 N; 1.89 before). The cams still take a small permanent mark (accepted, #28).
- CAD: only `LeftCam` and `MirrorLeftCam` changed of 241 files. Restore from `PX2_backup_2026-12-23_CAM-STRONGER-CAD_run2.zip`;
  the `_round2` zip already holds the edited LeftCam.
- **For the coordinator:** the fatigue test now accepts the twin's rows on the old cam until CAD-RESYNC-LAST (Decisions, last line).
- Auditor, check first: the two sharp corners (`run_fe_bal.py`, cases `cad_*tip*`, `cad_r02g_*`) and that test change.

## Numbers
All simulated, linear, on the export of the saved cam (`cad_r02`) unless said. u = MPa x 1.0084 / 338. File: `docs/cam_stronger/fe_balanced.json`.

| Spot | Before, h 0.04 | Now, h 0.06 / 0.04 | u now | Margin |
|---|---|---|---|---|
| Raised floor end | 305 MPa | 255 / 250 MPa | 0.76 | 1.32 |
| Hub step | 327 | 253 / 253 | 0.76 | 1.32 |
| String-post foot | 317 | 250 / 251 | 0.75 | 1.34 |
| Cable grooves | 220 | 232 / 233 | 0.70 | 1.44 |
| Window edge, floor round | 342, 333 | 221 / 221, 225 / 225 (export without the round) | 0.67 | 1.49 |
| Run-out corner, R0.2, h 0.025 / 0.016 | - | 129 / 129 | 0.39 | 2.6 |
| Groove end corner, R0.1 on a study copy, h 0.025 / 0.016 | - | 152 / 151 | 0.45 | 2.2 |

| Other | Before | Now | Limit | Label, file |
|---|---|---|---|---|
| Dry fire 3005 N, one density | 1.64 | 1.23 (564 MPa on 460) | - | simulated |
| Dry fire 3481 N (x 1.158) | 1.89 | 1.42 | mark accepted | simulated, scaled |
| Shot Ts at EA 313, limb E 37 | - | 1471 N, margin 1.27 | 1.3 at the design case | simulated, `docs/cam_stronger/shot_ea313.json` |
| Volume, mass | 6240.45 mm3, 17.54 g | 6311.71 mm3, 17.74 g | - | CAD read-back, `data/cad_snapshots/2026-12-23_CAM-STRONGER-CAD.json` |
| Fillet4 edges; sketches not fully defined | 14; - | 14; 0 | - | CAD read-back |
| Cam to limb clamps, both sides | - | 0.4 mm, 0 interferences | 0.2 | CAD, `A. Cam`, `MirrorA. Cam` |
| Free cable to the new metal, shot and dry fire | - | 0.92 mm | 0.2 | simulated poses, `clear_cad_r02.json` |
| Outline, bore, tracks: section area, old cam to new, 10 heights | - | same outside the pad and pocket zone (z -0.6..0.6), but for the lobe round: +0.41 mm2 at z 1.5, +0.01 at z 2.0 | no change | geometry from the STEPs |
| Export against s13 | - | 0.09 mm at the R0.2 round, 0.14 at a run-out end | - | `docs/cad/CAM-STRONGER-CAD/compare_s13.json` |

**Test pins** (`test_bolt190_cad_cam_fatigue_factor`; the fail line, factor >= 1.0, is unchanged):

| Pin | Old | New |
|---|---|---|
| Load Ts | 1404.3 N (BOLT-190) | 1415.7 N (DRYFIRE-REJUDGE) |
| FE | CAM-FLOOR `ramp_shot`, 336 MPa | `cad_r02` top6 / top4, `cad_r02g` tip2 / tip3, 255 MPa |
| u | 0.994 | 0.760 |
| Cam hash | ff360b5a (12-20) | 94c8d939 (12-23) |

## Decisions
- 12-23 Decided: R0.2 on the run-out corner, the task's one small correction. R0.4 was refused by SolidWorks; R0.3 runs flush into the groove's end
  and reads 251 MPa there. So step 3's larger hub round was not tried: the hub is at margin 1.32 without it.
- 12-23 Decided: the groove's end corner stays as drawn; its R0.1 exists only in a study file (`..._r02g.step`).
- 12-23 Decided: Winder off limits, so solves ran here under 3 GB (peak 2.9 GB) with a coarser mesh away from the spots (`local`).
  Read only the refined spots from those. Known noise: 261-270 MPa at one node of a 0.01 mm sliver, (-9.70, 5.17, -0.6), study copy only;
  the same place reads 80-125 MPa on ten other meshes.
- 12-23 Decided: assemblies opened and checked, not saved. The full PX2.SLDASM was not opened (it has crashed SolidWorks).
- 12-23 Decided, **for the coordinator to confirm:** the test required the twin's rows to be read from the solved cam. They are on the 12-20 cam until
  CAD-RESYNC-LAST (queued). It now accepts all rows on the new cam or all on the one this edit started from, never a third or a mix.
  After that task, drop `{before}`.

## Next steps
None here. CAD-RESYNC-LAST brings the new cam into the twin.
