# DRYFIRE-PARTS-CAD: the slim cable mount, its knob and M8 screw are in his CAD

## Result (session 2, 2026-12-25; the CAD is as session 1 saved it)
Status: ready.
- **Saved in his CAD:** `Tensioner`, `CableKnob`, new `Fasteners/M8`, `A. Handles`, `PX2`: 0 errors, 0 warnings, read back from disk. Backup: `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-25_CAD-RESYNC-LAST_run2.zip`.
- **Shape = what was solved:** saved file against the solved export 0.000 mm.
- **His CAD has the knob 0.53 mm back from the slot's front end; the whole contact solves have it at the front end.** Both, at 5050 N (simulated on assumed loads):
  - **CAD place:** pocket corner **368 to 377 MPa, u 0.82** (target 0.85) with the cable's real pull, 9 N up. With the 30 N down of the coarse solve it is 396, u 0.86: a miss. The target is passed from 19 N (0.2 deg) down, or from 0.87 mm back.
  - **Front end:** slot edge 362, u 0.79; pocket 344 to 353, u 0.77.
- **Miss at the CAD place: "no yield" (ledger 28).** If the screw holds there (9.6 kN clamp), its shoulder presses a line mark into the slot's outer side wall: 1.2 % strain at worst, 1 mm3 of metal, about 0.4 mm deep (one density). Nothing there is in tension over 277 MPa. At 5.3 kN clamp the screw slides 0.5 mm to the front end instead. At the front end there is no such mark.
- **`docs/strings/BUILD_STRINGS.md` sections 4 and 6 still tell him to slide the knob back for a long cable (2 mm of cable = 2.6 mm of slot). By this branch's numbers that puts the pocket over yield in a dry fire: 482 to 494 MPa against 460.** Not changed here. Twist is no way out: that sheet gives 3 turns and calls "far over 4" too much.

Check first: `real_pull()` in `drawn_sub.py`; `tip_*` rows of `drawn.json`.

## Numbers
| Quantity | Value | Limit / target | u | Label | Source file |
|---|---|---|---|---|---|
| Saved Tensioner against the solved export | 0.000 mm | 0.02 | - | measured in CAD | `compare.py` |
| Saved CableKnob against its export; export against the solved knob | 0.000; 0.011 mm | 0.02 | - | measured in CAD | same |
| Height; mass, mount / knob | 14.0 mm; 74.7 / 1.80 g | 14.5 | - | measured in CAD | `data/cad_snapshots/2026-12-25_DRYFIRE-PARTS-CAD.json` |
| Slot edge, 5050 N, knob at the front end | 362 / 360 MPa | 391 (0.85), 460 yield | 0.79 | simulated, two densities | `docs/dryfire/parts/drawn.json` |
| Slot edge, CAD place, tension side: screw slides / holds | 334 / 277 (same model at the front end: 364) | 391 | 0.73 / 0.60 | simulated, arm's end alone in contact, one density | same, `tip_cad`, `tip_cad_tight`, `tip_front` |
| Slot side wall under the shoulder, CAD place, screw holds | 1.2 % plastic strain, 1.0 mm3 over 0.02 % | no yield (ledger 28) | over | simulated, elastic-plastic (curve assumed), one density | same, `tip_cad_tight_ep` |
| Middle pocket's corner, front end, as solved (30 N down / 20 N up) | 372 / 339 | 391 | 0.81 / 0.74 | simulated, submodels, last two meshes within 3 % | `drawn_sub.json` |
| **Same, CAD place, 9 N up** | **377 / 368** (from either solve) | 391 | **0.82** | simulated, arm alone, scaled to the contact solves | same, `real pull` |
| Same, CAD place, 0 / 30 / 88 N down | 381 / 396 / 426 | 391; 460 yield | 0.83 / 0.86 / 0.93 | same | same |
| Same, 1 / 2 / 3.13 mm back, 9 N up | 397 / 439 / 494 | 391; 460 | 0.86 / 0.96 / 1.07 | same | same |
| Rear corner, top edge, front end (30 N down / 20 N up) | 347 / 307 | 391 | 0.75 / 0.67 | simulated, submodels, converged | same |
| Same, CAD place, 9 N up / 30 N down | 335 / 361 | 391 | 0.73 / 0.78 | simulated, arm alone, scaled | same |
| Arm's front edge at the root, front end (lower at the CAD place) | 323 / 318 | 391 | 0.70 | simulated, converged | same |
| Knob, groove; screw, thread core | 267 / 268; 399 / 425 MPa | 391; 1080 | 0.58; 0.39 | simulated, two densities | `drawn.json` |
| Pocket at 5350 N, 9 N up: front end / CAD place | 373 / 400 | 460 (391 target) | 0.81 / 0.87 | hand scaling from 5050 N | - |
| Slot edge at 5350 N, front end | 386 | 460 | 0.84 | simulated on `w13`, one density | `tens.json` w13_5350 |
| Pocket / rear corner, knob at the bend / the rear end, 30 N down | 683, 814 / 513, 608 MPa | 460 yield | 1.48, 1.77 | simulated, arm alone, scaled | `drawn_sub.json` |
| Climb of the cable from knob to cam | 0.10 deg, 9 N | - | - | measured in CAD | `drawn_sub.json` |
| Safety button to the arm | 2.50 mm | aim 2 | - | measured in CAD | change log |
| Axle to clamp origin, four corners | 7.85 mm | 7.85 | - | measured in CAD | snapshot |

Old against new: `docs/cad/DRYFIRE-PARTS-CAD/old_new.png`; the table is in the change log.

## Decisions
- 2026-12-25 Decided: leave out the 1.6 mm hole; alternative keep it (u 0.89 at its edge); why: it fits the old sear spring's M2 screw, gone since the torsion spring. Inferred from dates and Run 1's sear, not written down.
- 2026-12-25 Decided: solve the drawn arm instead of copying the FE model's edge ends; why: the ends of a hand or cutter chamfer are not worth features, and the solve shows they change nothing (slot 362 both, rear corner 347 both).
- 2026-12-25 Decided: second meshes as submodels of the three spots; alternative the whole fine model; why: 1 min against 54 min on Winder, and finer at the spot.
- 2026-12-25 Decided: the rear corner rib's lower edge stays unbroken in the CAD (obtuse, break it by hand); why: a round there cut into the rib.
- 2026-12-25 Decided: outer round of the arm's root R3.95, not 4.0; why: SolidWorks cannot build 4.0 against its neighbour; it is in the solved export.
- 2026-12-25 Decided: M8 parts as new files made from his M6 ones; the M6 files stay.
- 2026-12-25 Decided: clamp group corrected in PX2 (rigid, then flexible), not in `MirrorA. Cam`; why: it was right there already.
- 2026-12-25 Decided: the drawn cables are left to CAD-RESYNC-MOUNT or a string task; why: outside this task's parts; CAD-RESYNC-MOUNT takes the cable's new end point into the twin.
- 2026-12-25 Decided: keep the approved shape saved, although it is proved only near the slot's front: pocket u 0.82 at his CAD's knob place, 0.77 at the front end, target passed from 0.87 mm back, yield from about 2.4 mm; why: he approved it; a stronger plate needs its own proof and his look.
- 2026-12-25 Decided: judge the CAD place on the cable's real pull (9 N up, measured in CAD) and show the 30 N down beside it; why: the 30 N comes from the coarse mesh's groove, not from the cable. The solve that pulls 20 N up gives the same answer within 3 %.
- 2026-12-25 Decided: the knob is not moved in the CAD; why: at the front end the mark goes and the pocket gains, but the slot can then give nothing back to a short cable (0.4 mm today). For the coordinator, with the string sheet.
- 2026-12-25 Decided: arm's end solved here instead of the whole arm on Winder; why: Winder's long lane was taken; at the front end it reads 364 against the whole model's 362.

## Limits of this
- The whole arm in contact is not solved at the CAD place, nor the drawn part at 5350 N. `drawn_rear` (rear end) is still on Winder, but the process waiting for it has ended: `tools/fe` would solve it again, not read it.
- **No tightening torque is set for the M8 screw.** The sheet's 5.4-6.0 N m is the old M6's. The clamp decides whether the screw slides or marks the wall.
- If the screw slides 0.5 mm in a dry fire, the cable is about 0.4 mm slack afterwards: look at the knob's place then.
- `MirrorA. Cam` sits rolled by 0.14 deg in Preload, as before: the left side has the mate `ClampRollPreload`, the right side none. Not touched.
- The cable's 1 mm higher end and 2.4 mm longer path are not in the twin yet: CAD-RESYNC-MOUNT.
