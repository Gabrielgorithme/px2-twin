# Audit CAD-03 #1 — REWORK
Branch `task/CAD-03`, commit fe510ebf054c (base a79187e40bd7), audited 2026-12-01 by AUD-M on MSI.
Scratch scripts: `C:\PX2work\run\AUD-M.scratch\` (`sweep.py`+`secfix.py`+`sweep2.py`, `xz9.py`, `p2.py`, `minsec.py`). Each takes the repository root as its argument. My numbers are `simulated` (offline kinematics on the 2026-11-30_v1 meshes with the CAD-03 edits applied: midarm −0.5 y, MidPlateV2 rear band swapped behind x −189.5, support +0.2306 z) or derived from the CAD reads. Nothing was measured.

## What it has to do (A.1, my words)
Fix four known CAD faults without touching the trigger design:
- P2: open the MidPlateV2 pair to an 11 mm gap behind x −189.5. The plate was thickened inward only, so the outer face stays at |y| 7.5 and the inner face goes to 5.5.
- IF-3: raise TriggerSpringSupport ≥ 0.5 mm clear of the trigger over its travel.
- #9: centre the midarm pair (Gabriel), taking out its 0.5 mm y overlap with the rear-pin slider.
- #10: take the HandleStock master body out of the physical model without breaking the in-context handles.

The minor faults are listed, not fixed (Gabriel). The stow clash is fixed from the sketch, or handed to CAD-15 under SUP 14:15 (a) with the part restored. The CAD checklist applies, the drift classification is settled before submitting, and the midarm's smallest section is reported (SUP 14:55).

## Assumptions: mine vs the builder's
| Item | Primary source | Builder | Agree? |
|---|---|---|---|
| P2 geometry | HANDOFF §7 step 1 "thickness 2 → 4, inward only, outer face stays at y 7.5"; trigger_v2/04_handoff P2 | material at \|y\| 5.5…7.5 behind −189.5 | yes |
| IF-3 limit | 05_review / 03_tolerances R13 ≥ 0.5 | ≥ 0.5, checked over −30…+30° | yes |
| #9 neighbour | fix list / TRANSLATION_SHEET: midarm vs **rear-pin** oblong slider (now 4.3x0, CAD_CHANGES 2026-11-29 §4) | reports both the 4.3x0 gap and an eye vs **closer-bushing** "coplanar, no axial clearance" stack | no: see finding 3 |
| Mechanism kinematics | asbuilt.json `linkage` (crank 86.4, midarm 125.4, rear pin on z 6, carriage upright for x_r ≤ −35.21) | not used ("API cannot drive the mechanism") | finding 4 |
| Stow clash depth for CAD-15 | task line SUP 14:55: 2.49 withdrawn, 2.27 + 0.2 | 2.49 (STOW-01 sec. 8) | no: finding 2 |

## Findings
| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **Submitted with a failing test and before its dependency was done.** CAD-03 depends on CORE-30. The SUP note (15:40) says: when CORE-30 is done, merge origin/main, run test_drift and the full suite, then submit. CORE-30 is still `doing` (since 16:39); the branch was submitted at 16:23. `CLAUDE.md`: tests must pass before submit. A pass now would put a red test on main. Fix: wait for CORE-30, merge, rerun, resubmit. No CAD change is needed. | `test_cad02_snapshot_and_cad01_pack_are_classified_and_read`: drift_cli exits 3 (STALE: `2026-12-01_CAD-03_edits.json` not classified). Full suite on the branch: see "Tests" below. | `python -m pytest -q tests/test_drift.py -x`; `type C:\PX2work\main\ops\state\CORE-30.json` |
| 2 | **SUP 14:55 not followed.** (a) The midarm's smallest section is not reported anywhere: report, change log and snapshot have no such figure. (b) C3-5, the snapshot (`smallest_relief_clearing_0p2_nominal.note`) and the report's line 11 still size CAD-15's relief on STOW-01's 2.49 mm, which the task withdraws ("keeps about 0.30 at STOW-01's worst case", "Keep 4.0° or more"). Restate both with 2.27 + 0.2 (the 4.0° design removing 2.79 then keeps about 0.52), plus the angle that just clears 2.27 + 0.2. For reference (mine, derived from the 2026-11-30 meshes): the smallest section beyond the eye is 34.99 mm² (13.99 × 2.5 mm thin zone, 4 mm from the rear pin), and the eye ligament is (7.0 − 3.1)/2 = 1.95 mm per side, 2.5 thick, 7075. | 0 occurrences of a midarm section figure; "2.49" in CL C3-5 and S `open.midarm_stow_interference` | `git grep -n -i "smallest section" fe510eb` (no hit); `git grep -n "2.49" fe510eb -- docs/cad/CAD_CHANGES_2026-12-01.md data/cad_snapshots/2026-12-01_CAD-03_edits.json ops/reports/CAD-03.md`; `python minsec.py <repo>` |
| 3 | **#9 record names the wrong neighbour and states a contact that does not exist.** CL C3-4, the snapshot (`rear_pin_eye_gaps_y_mm` "to closer bushings… after 0.0") and the report say the eye and the closer bushings "are coplanar, so there is no y clearance… they stack with zero axial clearance". The closer bushings never overlap the midarm's x-z footprint at any pose. The part that does is the 4.3x0 rear-pin slider: it overlaps the eye zone by 18 mm² at every pose, and its y gap is 0.7 / 0.7 after centring (was 0.2 / 1.2). So #9 is fixed with 0.7 mm. The record should say that, not a zero-clearance stack. TRIG/CORE read this snapshot: a false zero-clearance contact at the midarm eye could lead a lane to thin the eye or add a gap. | Closer bushing to midarm footprint, in-plane distance: 6.02 (stow), 4.80…4.83 (x_r −25 … −183.52); x-z overlap 0.0 everywhere | `python xz9.py <repo>` |
| 4 | **Checklist "interference at catch, mid-stroke, full draw, rear stop" not done, and the reason given is not accurate.** "The API cannot drive the mechanism" contradicts CAD-02's own finding (asbuilt.json `full_draw_pose.what_is_needed` (a)): a CAD task may add a temporary lever-angle or distance mate in memory, read the interference and close without saving. My offline check shows no new interference from the CAD-03 edits at catch (−35.21), mid-stroke (−108), full draw (−180.79), or anywhere in a 2 mm sweep. At the rear stop (−183.52), centring shifts the known IF-2 midarm–trigger overlap between layers. That change is not recorded for TRIG anywhere. Fix: do the SolidWorks check via route (a), or cite an offline check and say why SolidWorks was not used. Record the IF-2 layer change for TRIG either way. | Rear stop, old → new (mm³): PlateMidarmV2-2 × TriggerLeft 238.2 → 273.7; PlateMidarmV2_M-1 × TriggerRight 261.1 → 260.4; PlateMidarmV2_M-1 × TriggerLeft 35.5 → 0; × M3x4-1 7.7 → 7.7. Stow (validation against the builder): 26.46 + 16.80 vs CAD 26.391 + 17.443 | `python sweep2.py <repo>` (≈5 min) |

## Checked and fine
- **P2.** The fix matches the handoff (inward thickening, outer face 7.5). Trigger zone against the MidPlateV2 pair (TriggerLeft/Right, Sear, TriggerSpringSupport): 1061 mm³ of overlap before, **0** after (`p2.py`). Plate thickness behind −189.5 is still 2.0 mm, 6061, the same as before. Volume unchanged, 14460.603 mm³. Mate alignment flips on Coincident35, Distance3 and Distance4 are explained (face normal flipped).
- **IF-3.** `python data/cad_exports/tools/cad03_if3_gap.py` reproduces 0.3831 → 0.6066, the same over −30…+30°, and sear to support 3.5011 → 3.5968. Moved at its source (fixed point of the d1.6 hole), with no rotation. Margin 0.107 over R13: hole and pivot position at ±0.05 each still leaves about 0.5. The value is 13.05, a round number, not one tuned to the limit. The spring seat moves +0.2306, which changes trigger spring preload; TRIG is told.
- **#10.** ExcludeFromBOM rather than suppression, with the reason (in-context references go out-of-context) logged in the decisions log. Mass 1897.745 g `assumed`.
- **Centring (Distance1 1.05).** Allowed by Gabriel's 2026-12-01 line, which overrides the older task note; decisions log entry 14:00:10. Stow clash after centring 26.391 + 17.443 mm³: I reproduce 26.46 + 16.80 offline (0.1 mm slice bands).
- **Stow fix fallback (SUP 14:15 a).** PlateMidarmV2.SLDPRT and _M: file times 2026-11-29 22:46:56 on disk, the same as inside both backup zips. Not saved, as stated. The stow clash belongs to CAD-15; no fail for it, as SUP instructs.
- **Backups.** `PX2_backup_2026-12-01_CAD-03_SW.zip` (13:09) and `…CAD-03-midarm_SW.zip` (14:43): 157 files each, `testzip` None. The first holds the pre-edit files (MidPlateV2 2026-11-29, A. Slider 2026-11-30). On disk, every edited file was last written between 13:27 and 13:42. Nothing was saved after the builder's final read.
- **List-only items** (0.1213, right clamps 0.0907, duplicate retainer, Plane2/PinPathsLocal, cable mirror, HandleMiddle) are listed and not edited, as Gabriel's rule says. MirrorA. Cam-3 is listed with its cause and UI steps (SUP 14:15 b). The Preload float is left, with the reason written down.
- **Gaming.** The diff touches only `docs/`, `data/`, `ops/`. No test, threshold, check or tolerance changed.
- **Change log.** The 87 "deleted" lines of the CAD-02 entry are all present in the new file (line-ending rewrite only).

## Not checked, and why
- **SolidWorks not opened.** Three hangs and one crash on this PC today, all on midarm and assembly reads. The edited files have not changed on disk since the builder's final read (`cad03_final_read.json`, session 1), so I rely on that read for rebuild errors, mate errors and What's Wrong. The feature values (Distance1 1.05, ReverseDirection, Sketch10 z 13.05, ExcludeFromBOM) were not re-read by me.
- **Interference only offline**, on 2026-11-30 meshes with the edits applied analytically, in 0.1 mm y bands. The nut is in its saved pose, and the trigger and sear are not rotated. The stow-branch carriage is approximated by the R17 arc closure.
- **Convergence (D).** Not applicable: no solver. Slice band 0.1 mm; stow figures agree with SolidWorks within 0.64 mm³.
- **Export pack not regenerated.** SUP's 15:40 note calls the edits complete, and the deferral is filed (CORE-1796130026, CAD-15). Not counted as a finding. The supervisor should know that drift cannot see these edits until CAD-15 re-exports.
- **The 4.0° relief design and the possible sliver.** Out of this task (CAD-15).

## Out of scope (no effect on the verdict)
- Midarm eye ligament 1.95 mm in 7075 (Ø7 eye, d3.1 bore), below the 2.0 mm investigation trigger. Pre-existing geometry, unchanged by CAD-03. CAD-15 touches this part and should look at it.
- Rear-stop midarm vs trigger overlap (IF-2) of about 250 mm³ per side exists before and after. It is the trigger redesign's item (D15 keep-out). Its layering changed with the centring (finding 4).

## Tests
- `python -m pytest -q tests/test_drift.py -x` on fe510eb: **1 failed**, `test_cad02_snapshot_and_cad01_pack_are_classified_and_read` (drift_cli exit 3, STALE on `2026-12-01_CAD-03_edits.json`). This is finding 1 and matches the builder's report.
- Full suite: started, but at 16 % after about 20 min because two test processes were sharing the CPU (logged with `event info`). I stopped waiting. I did not confirm the builder's 439 passed / 1 failed. With no code or test changed on the branch (docs, data and ops only), I expect no other failure, but that is not verified.
