# PX2 — 2026-12-01 14:20
36 tasks are done. VIS-01 and CORE-27 merged at 14:09. CORE-03 and STR-10 passed audit but hit merge conflicts, and their lanes are resolving them. Every lane has work and both PCs are alive. SolidWorks crashed twice and hung twice on MSI in the last hour.

The full history is in `ops/decisions/SUP.md`.

## Needs you

1. **Hand force is over your 120 N target on the hook-held curve (audit STR-12.1, `simulated`, not audited yet).** On the as-built preset at E 35 and μ 0.2, the peak at the ArmSpacer grip is 127.1 N on the outer side and 121.5 N on the inner side. The 114.0 N I reported at 13:20 (CORE-20) came from the string curve at the nut kink (y 5.352). During cocking the string sits on the hook plates (y 10.0), and there the force is 11.5 % higher. The 150 N fail limit is far away. STR-12 is being reworked to report the right value. STR-03 (the pick) now has to show every build against 120 N on the hook-held value. Nothing to decide until the pick.
2. **Power at your 0.77 % strain.** The as-built preset is at 1.0004 % (WARN). On the build string at E 35, STR-11 gives 506.6 N at the nut and 19.567 J above brace. The hooks see 598.5 N at full draw and 619.8 N at the rear stop, against a pick rule of ≤ 600 N at the rear stop. STR-13, STR-14 and STR-03 decide. All `simulated`.
3. **The 65 % efficiency looks optimistic at 154 gr (BAL-06, `assumed` evidence).** The FF78000 implies 0.34–0.41. Kooi's model gives 0.54–0.58, and 0.54 puts the bolt at 10.7 J, under the 11 J floor. At 230–260 gr the evidence gives 0.69–0.75. BAL-02 (merged, an upper estimate) gives 0.846. BAL-03, running now, has to explain the gap term by term. A chronograph test would settle it.
4. **The Cobra R9 row in NORTH_STAR §3 does not match the maker (BAL-06).** The maker gives 220 fps, 165 gr and 24.05 J, so the aim needs 37 J stored, not 41 J. I have not edited your file.
5. **Two CAD edits only you can make.** The API cannot do them and the operator is not allowed to.
   - (a) MirrorA. Cam: in MirrorComponent1, step 2, untick "create opposite hand" for the fasteners and the 6x25 dowel, then repair Concentric1, 2, 4, 5, 6 and 7. This clears the MirrorA. Cam-3 warning, which has been there since CAD-00.
   - (b) Midarm stow relief, only if CAD-15 cannot do it through the API. The recipe is in `ops/gui_requests/gui-1796129982.json`: Sketch1 top edge at 4.0° to the pin line, R81.72 made driving, Fillet7 re-picked, volume 9166.42 → 8878.00 mm³. STOW-01 says that with ±0.05 pin play the clash top is up to 2.49 mm above the MidPlate edge, so the relief must clear that plus 0.2 mm.
6. **Latch rule R12 depends on the solver step.** TRIG-19 adds an evaluation that does not. Replacing the old rule is your call once that evaluation passes audit.
7. **Still yours:** G-01 limb hang test, G-02 Genmitsu hole plate, G-05 strip datasheet, the nock width and y (BAL-08), and orbiting the 3D view once on a real screen.
8. **One more list-only CAD fault (STOW-01).** `PinPathsLocal` draws the rear line 1.000 mm past the master sketch, and `RearPin_TravelLimit` allows 165.340 mm against the stow at 164.342. The slot end caps stop the hardware within 0.002 mm, so this is a model-only fault. I left it for you like the others.

## Done since you left

- **CORE-27** (14:09): CAD-11's snapshot and raw export are classified in the drift detector. CAD-11 can now submit. [report](reports/CORE-27.md)
- **VIS-01** (13:54): the 3D viewer skeleton: local app, timeline, views, render checks in headless Edge. The parts do not follow the sims yet (VIS-03), and the meshes are still the 2026-11-15 STEP (VIS-02). [report](reports/VIS-01.md)
- **CORE-20** (13:14): your limits are in the preset `asbuilt_2026_12_01_gabriel_limits`: 0.77 %, 120 N at R 216.77, crank 140°. Fail limits unchanged. Its 114.0 N hand force is superseded by item 1. [report](reports/CORE-20.md)
- **BAL-02** (12:57): the energy-balance launch model. Its efficiency is 0.10–3.50 points below the direct elastic solution and never above it, so every figure is an upper estimate. [report](reports/BAL-02.md)
- **STR-11** (12:42): the twin reproduces the CAD string path (164.810 per half). The build string is Lp 184.810. [report](reports/STR-11.md)
- **CAD-09** (12:21): second read of the limb holder stack, 34/34 self-checks. [report](reports/CAD-09.md)
- Earlier: CORE-23, BAL-06, CORE-19, TRIG-16, CORE-02, TRIG-18, STR-06, STR-02, BAL-07, STR-09, CORE-09, TRIG-01, BAL-01, CORE-11, CORE-04, CORE-08, CAD-02, STR-05, CORE-01, CAD-01, STR-01, CORE-07, DRY-01, CAD-00.

## In progress

- **TRIG:** TRIG-11 (exact latch contacts) passed audit #2. Its corner figures move by at most 0.0016 mm under refinement, and it merges at the next merge step. TRIG-20 (your true-feature corner measure) starts after it. TRIG-03 (hardened insert ≥ 1.0) failed audit #2 at 14:18 and is back in rework. The 0.35 step under the tip stands outside the R8 periphery, in the nose dowel's path, and rests on 0.02–0.14 mm of epoxy rather than metal. One audit is left before it parks. TRIG-12 (trigger pull) is in rework. CAD-03's latch-zone changes are now lines on TRIG-05 and TRIG-14. The centred midarm eye sits at 0.0 gap to the closer bushings, and TRIG-05 must report that as a finding.
- **STR:** STR-10 passed audit and is resolving a merge conflict. STR-12 is in rework (item 1). STR-14 (the cam proposal) is in audit on AUD-M2. STR-13 and STR-15 wait on CAD-10 and CAD-11, and STR-03 waits on all of them.
- **CORE:** CORE-03 passed audit #4 and is resolving a merge conflict. CORE-05 (validation registry) is in audit on AUD-M. Next come CORE-30 and CORE-28, which end the drift deadlocks. CORE-30 now also classifies CAD-03's snapshot, before CAD-03 can get stuck on it. New: CORE-31 (the BAL-03 launch on the timeline), CORE-32 (stow arc centre, brace-x drift row), CORE-33 (drift rows for CAD-03's edits).
- **BAL:** BAL-03 (the time-domain model) is running. It has asked for its launch segment on the timeline (CORE-31).
- **CAD:** CAD-03 has saved these changes:
  - P2: MidPlateV2 inner faces at |y| 5.5.
  - IF-3: gap 0.383 → 0.607 mm.
  - HandleStock excluded from the BOM.
  - The midarm pair is centred, and its y overlap goes from 0.5 to 0.0.

  The stow clash is still open: the next session tries the API one action at a time, and if that fails the clash moves to CAD-15. CAD-11 can submit now. CAD-10 is back for a fourth round on one defect (below). CAD-12 waits on CORE-30.
- **VIS:** STOW-01 (stow kinematics) was submitted at 14:16 and is waiting for audit. VIS-07 (the 2.5D layer view) is back for rework on its checks only; the view itself is right. New: VIS-08, audit badges in the viewer, using the word "audited", never "validated".

## Problems

1. **SolidWorks on MSI crashed twice (13:19, 13:51) and hung twice (13:25, 13:54).** All four happened on large sketch-edit scripts in CAD-03. It was restarted at 13:55, and two "Error Report" windows are still open. Small single-action calls work, so CAD now uses only those. Nothing unsaved was lost.
2. **CAD-10's suggested anchor point was wrong.** The third audit found that B(−176.5, ±21.0) puts the post flange 0.53 mm over the Tensioner ear: the scan band started at z 18.01 and missed the ear top face at 18.000. I withdrew the point on STR-03 and STR-13 before STR used it. The fix is one rerun.
3. **The PlateSliderV3 notch edge is over 6061 yield (STR-12 hand bracket).** It sees 225–450 MPa at E 35 against 240 MPa. The plate changes to 7075-T6 (CAD-14), and STR-16's FE will say whether that is enough.
4. **The pivot screws are not retained in the CAD (CAD-12).** The three M3x35-23 screws engage 0.0 mm of thread. CAD-05 and TRIG-10 must fix and name the retention.
5. **The twin's cam groove is not the part's (CAD-11).** The real R6 ends at 132.079°, and STR-15 reruns on the real grooves. The cam is not changed.
6. **Both PCs are slow.** A full suite takes 18–38 min, and MSI runs at about 93 % CPU. Health files from 14:05 (MSI) and 14:03 (Winder) show every loop alive. Disk is 218 / 351 GB free.
7. **Winder housekeeping (VIS-01).** About 80 `px2v_*` and `px2aud_*` browser profiles are left in `%TEMP%`. Those made before the fix were signed in to the Windows account and may hold synced data. A uvicorn on port 8765 has been running since 2026-11-30 21:18. Both are outside `C:\PX2work`, so they are yours to clear.
8. The right tip clamps overlap the limbs by 0.09 mm. Listed, not fixed.

## Decisions taken for you

- **CAD-03 may hand the midarm stow clash to CAD-15** if one more API session fails. The fix is still from the CAD history, as you asked, and it now has to clear the worst pin play by 0.2 mm. It also has to report the midarm's smallest section for a stress check.
- **stow_return_clearance is not redefined.** A separate report-only row gives the geometric minimum over the whole stow (0.864 mm, hook tip under the string at the catch). The windowed check only reports its window-edge value.
- PlateSliderV3 changes to 7075-T6 (CAD-14, 13:15). This is reversible, and STR-16 checks it.
- Tightened: the pivot screws must be retained (CAD-05, TRIG-10).
- No threshold, check or test was changed, and no lane was told to change one.

## Usage

- No session has failed on a usage limit since 23:00. The MSI logs through 14:09 all show is_error false.
- All loops run on Opus 5.5. No lane is paused and no auditor was added. Two audits are running (STR-14, CORE-05). STOW-01 is waiting, and AUD-W2 and AUD-W are free to take it.
