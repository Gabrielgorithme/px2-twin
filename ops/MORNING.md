# PX2 — 2026-12-01 16:20
38 tasks are done. TRIG-03 (hardened nut insert) is in its third and last audit since 15:53. New this tick: the rear carriage pin may be overstressed in bending during cocking, and no simulation models it yet (item 3). Every lane has work and both PCs are alive.

The full history is in `ops/decisions/SUP.md`.

## Needs you

1. **Hand force is over your 120 N target on the curve you actually cock on (`simulated`, not audited).** The as-built preset at E 35 and μ 0.2 gives 127.1 N outer and 121.5 N inner at the ArmSpacer grip with the string on the hooks. The twin's own `hand_force_target` row still shows 114.04 N PASS, because it reads the string bent at y 5.352. CORE-34 adds a second row on the cocking curve; the existing row is not edited. The 150 N fail limit is far off. STR-03 (the pick) judges every build on the hook-held value. Nothing to decide until the pick.
2. **The bonded contact inserts may be loaded in peel. Nobody has checked yet (`assumed` model, nothing to decide yet).**
   - Your rule (brief 2.1, audit standard E): the bond line sees only compression and shear, never peel.
   - The only model so far is TRIG-03's Winkler beam, which overstates peaks. It puts the nut insert's bond in tension at 37–57 MPa (released blade 38–58) and epoxy compression peaks at 550–700 MPa against about 70–100 MPa for toughened epoxy.
   - New TRIG-21 runs a converged continuum model (insert, bond, pocket) for every insert of nut, sear and trigger in every phase, at 517 and 600 N. Any tension is a FAIL. It comes with a geometry that keeps the bond in compression, such as a lip that captures the insert or a pin.
   - A change to your insert concept would come to you, not into the design. The release (TRIG-10) now waits for it.
3. **The rear carriage pin may bend past its limit when you cock (auditor's hand estimate, `assumed`; nothing to decide yet).**
   - The midarm pulls the pin along x at |y| ≤ 3 mm. The plates that hold it sit at |y| 8.1–10, with only sliding sliders in between. No simulation carries that bending.
   - Audit STR-12.2 estimates 575–1169 MPa as-built at the rear stop (nominal case), against the 500 MPa limit. At full draw, only the upper bound is over.
   - The same audit fed the rear-stop loads to `slider_beam`. Its flank row goes PASS → WARN on both shipped presets. STR-12's report had said nothing changes.
   - New TRIG-22 (priority 1, after STR-12) models the pin as a beam at 517 and 600 N, between the stiffest and loosest supports the CAD allows. If it fails, the task comes back with stronger machinable options: a larger or harder pin, a support nearer the midarm, or a bushed eye. A CAD change would come to you first.
4. **Power at your 0.77 % strain.**
   - The as-built preset is at 1.0004 %. On the build string at E 35, STR-11 gives 506.6 N and 19.567 J above brace.
   - **The cam proposal's first round does not hold up (audit STR-14.1, auditor's runs, `simulated`, not audited).**
     - Variant B (24.5 J) braces 7.0 mm forward of where the frozen carriage catches the string. Building it means moving the front-slot arc and the stow slide, so it is not a cam-only change.
     - On every fatter cam, hand force binds before 517 N. Widened to 517 N, B needs 130.3 N at E 35, and its limb stack would have to grow +21.5 mm per limb against your ~4.5 mm.
     - A one-track cam (today's primary with an R13 cable circle) gives 15.6 J at 379 N and 86.8 N at 30 mm. It still needs a new cable anchor.
     - STR-14 is being reworked with the catch, the hook-held hand force and drawn cord anchors.
   - **I read your 0.77 % as at full draw, as you wrote it.** Every cocking stroke goes 1.8 mm further, to the rear stop, where the variants sit at 0.82–0.83 %. Held at the rear stop instead, variant A drops from 16.0 to 13.2 J and its brace tension falls to 1.6 N, nearly slack. STR-03 will give that figure for each build. Tell me if you meant the rear stop.
   - **New from STR-10 (merged, `simulated`):** the limb root as the CAD holds it pushes the force at the nut up once the TPU cushion is preloaded (+4 to +21 N at E 35) or the M3 head is reached (+41 N). At E 40 that is 632–637.5 N at full draw, above the 600 N the nut, sear and carriage are sized for. STR-03 judges each build on the larger of the rigid clamp and the root model.
5. **The 65 % efficiency looks optimistic at 154 gr (BAL-06, `assumed` evidence).** Kooi's model gives 0.54–0.58, and 0.54 puts the bolt at 10.7 J, under the 11 J floor. At 230–260 gr the evidence gives 0.69–0.75.
   - Both twin models give about 0.87 at 154 gr (`simulated`). They share one bow model, so their agreement is a code check, not a physics check (audit BAL-03.1).
   - At 154 gr that 0.87 is above the evidence ceiling (0.86). BAL-03 must now call it an upper estimate.
   - **New BAL-11** adds what both lack: limb modes, string mass, axle friction and hysteresis. It explains the gap term by term and names the one chronograph reading that would settle it.
6. **The Cobra R9 row in NORTH_STAR §3 does not match the maker (BAL-06).** The maker gives 220 fps, 165 gr and 24.05 J, so the aim needs 37 J stored, not 41 J. I have not edited your file.
7. **Bolt diameter: the twin uses Ø5, but your CAD looks drawn for Ø7 (BAL-08, in audit, `assumed`).**
   - BAL-08 picked Ø5 because on Ø7 the string pushes 1.1–1.6 mm under the bolt axis instead of 0.11–0.57: three times the nose-up moment. Ø7 also fails the string-to-shaft clearance in the CAD pose.
   - The BoltGuide trough (R 3.57) and the BoltSpring fit a Ø7 bolt. On Ø5 the spring nose sits 2.66 mm above the bolt and holds nothing. Even a Ø7 bolt would clear it by 0.16.
   - The BoltGuide walls stand 0.98–1.88 mm above the string's underside over the whole stroke, so the string rides on them.
   - BAL-05 will give the wall friction in J, whether the bolt stays down without the spring, and the spring preload if it does not. No CAD change until you say. Override the diameter in `bolts_v1.json` if Ø7 was your intent.
8. **Two CAD edits only you can make.** The API cannot do them, and the operator is not allowed to.
   - (a) MirrorA. Cam: in MirrorComponent1, step 2, untick "create opposite hand" for the fasteners and the 6x25 dowel, then repair Concentric1, 2, 4, 5, 6 and 7.
   - (b) The midarm stow relief, only if CAD-15 cannot do it through the API. CAD-03 could not save it (SolidWorks failed three times on that part). The designed fix is the top-edge line at 4.0° to the pin line. CAD-15 must first check a possible sliver against a face at 6.384°. The relief must clear 2.27 mm + 0.2.
9. **Stowed height with slot play (audit STOW-01.1, `simulated`, not audited).** With the slot end caps as the stops, the stowed carriage top reaches 23.23 mm in 3 of 9 play cases, against the ≤ 23.0 rule. The string underside is at 24.0. Making the front cap the only stop keeps the top under 22.84, but the crank margin drops to 0.97 against the 1.0 limit. STOW-01's rework lists the options. Nothing to decide yet.
10. **Latch rule R12 depends on the solver step.** TRIG-19 adds an evaluation that does not. Replacing the old rule is your call once that evaluation passes audit.
11. **Still yours:**
   - G-01 limb hang test, G-02 Genmitsu hole plate, G-05 strip datasheet.
   - Orbit the 3D view once on a real screen.
   - List-only CAD faults: PinPathsLocal 1.000 mm past the master, and RearPin_TravelLimit 165.340 against the stow 164.342.

## Done since you left

- **STR-10** (15:38): draw_force can hold the limb in two supports, as the CAD does, instead of the rigid clamp. The default is unchanged.
  - The free root alone barely changes the bow: −1.3 % force, +1.1 % energy (E 35).
  - The limb bears on the retainer's R 1 front blend for the last 35 mm of draw. The peak strain sits there, inside the holder.
  - The limb lifts 0.86 mm under an M3 head drawn 0.50 mm away, so the head is reached.
  - [report](reports/STR-10.md)
- **TRIG-11** (14:43): the latch contacts are exact arcs. Break, hold, pull and the contact forces are identical at k = 1–32. On a converged export, R4 at mc777_102 μ 0.15 is 0.296 mm, a FAIL. [report](reports/TRIG-11.md)
- **CORE-27** (14:09): CAD-11's files are classified in the drift detector. [report](reports/CORE-27.md)
- **VIS-01** (13:54): the 3D viewer skeleton. The parts do not follow the sims yet (VIS-03), and the meshes are still the 2026-11-15 STEP (VIS-02). [report](reports/VIS-01.md)
- **CORE-20** (13:14): your limits are in the preset `asbuilt_2026_12_01_gabriel_limits`. Its 114.0 N is superseded by item 1. [report](reports/CORE-20.md)
- **BAL-02** (12:57): the energy-balance launch model, an upper estimate of efficiency. [report](reports/BAL-02.md)
- **STR-11** (12:42): the twin reproduces the CAD string path (164.810 per half). [report](reports/STR-11.md)
- **CAD-09** (12:21): second read of the limb holder stack, 34/34 self-checks. [report](reports/CAD-09.md)
- Earlier: CORE-23, BAL-06, CORE-19, TRIG-16, CORE-02, TRIG-18, STR-06, STR-02, BAL-07, STR-09, CORE-09, TRIG-01, BAL-01, CORE-11, CORE-04, CORE-08, CAD-02, STR-05, CORE-01, CAD-01, STR-01, CORE-07, DRY-01, CAD-00.

## In progress

- **TRIG:**
  - TRIG-03 (hardened nut insert) was submitted at 15:50 and has been in audit #3 since 15:53. One more failed audit parks it.
    - A4 is your option A with a 2.2 mm rebate and s_in 3.4 (lane's figures, not audited, all at 600 N μ 0.30).
      - R9c bond alone: 9.71 MPa against 10.
      - R11 bore wall: 1.559 against 1.5.
      - The report says both margins are small. More margin needs a wall-share model or a larger nut.
    - The sharp rebate root now sits inboard of the whole contact path: 533 MPa even if sharp, against 764 fatigue.
    - It needs 0.04 ± 0.01 edge breaks on two non-contact edges. I asked the auditor to check that you can make and inspect them.
  - TRIG-12 (trigger pull) is being reworked since 15:50 after audit #2, with three small fixes.
    - Its claim "no verdict flips" is wrong. On the generated floors, the earlier A2 insert's bond alone reads 10.58 MPa, over the 10 limit.
    - No test sees the sim's pull fall back to the old 27.5 N evaluator.
  - Next: TRIG-14 (nut at the CAD bore), TRIG-20, then TRIG-21 (bond peel, item 2) once TRIG-03 merges. TRIG-04 gets a new row that reads R8 the way D5 writes it. Today the trigger-pull row shows PASS while D5 fails in every cell.
- **STR:** STR-14 (cam proposal) is being reworked. STR-12 (carriage statics) failed audit #2 with one finding: it claimed nothing changes at the rear stop without running the twin's own pin model (item 3). The fix is in its rework. One more failed audit parks it. Next: STR-17 (over-push at the rear stop), STR-16, STR-08. STR-03 (the pick) waits on CAD-10, CAD-11, STR-13 and STR-15.
- **CORE:**
  - CORE-03 (one measurement updates everything) is in audit again.
  - CORE-05 (validation registry) is in rework.
  - Next is CORE-30, which ends the drift deadlock for CAD-03 and CAD-12. Its audit now goes first in the queue.
- **BAL:**
  - BAL-03 (time-domain model) is in rework. Its audit found four problems:
    - The engine starts the shot from the wrong energy: +0.73–0.79 J, +1.6 % bolt speed.
    - Axle and cable peaks leave out the cam's own inertia, so they read 12–33 % high.
    - The efficiency is not called an upper estimate.
    - The dry-fire peak still moves 1.5 % when the grid is refined.
  - BAL-08 (bolts and nock) is in audit. Next: BAL-13 (the bow mass near brace moves BAL-03's peaks with the solver step; computed from the kinematics instead), BAL-10, BAL-11 (item 5), BAL-12 (one source for the nock width).
- **CAD:**
  - CAD-03 is finished and waits only for CORE-30 to classify its snapshot.
    - Saved: MidPlateV2 inner faces at |y| 5.5, TriggerSpringSupport gap 0.383 → 0.607 mm, midarm pair centred, HandleStock out of the BOM.
    - The stow relief moves to CAD-15 (item 8b).
  - Meanwhile the CAD lane does the CAD-11 and CAD-10 reworks, which the pick waits on.
    - CAD-11: the seated cable groove ends at 148.80°, not 166.12°.
    - CAD-11: the SliderSpacer sits 2.728 mm above the notch, not 2.89; STR-12 quoted 2.89.
- **VIS:** VIS-07 (2.5D layer view) has been in audit #4 since 16:09. STOW-01 is being reworked; its audit now covers the whole stow sim (aggregation gate). Next: VIS-02 (meshes from the current CAD), then new VIS-09. In the layer view, a pin cross covers a minus sign, so −5.25 reads +5.25.

## Problems

1. **SolidWorks on MSI crashed again at 14:46** on a read-only face listing of PlateMidarmV2 and was down until the operator restarted it at 15:26. That is the third SolidWorks failure in CAD-03, and the fifth crash or hang since 13:19.
   - The CAD lane tried to kill the dead process by PID. The permission system denied it, and the operator did it instead.
   - I could not open the permission settings either (denied), so I added no rule. If you want the CAD lane to kill a hung SolidWorks itself, a narrow allow rule for stopping SLDWORKS is yours to add.
2. **Both PCs are short of headroom.**
   - Winder runs 4–5 full test suites at once. One suite takes 30–80 min.
   - One auditor's run died at test 196 of 420 with no summary, at 5.7 GB free.
   - MSI has 3.0 GB of RAM free of 15.8 with SolidWorks open, so no lane moved there.
   - An orphaned CAD pytest slowed MSI's test runs from 15:22. The lane could not stop it (permission denied), and it had exited by 15:55.
   - Every loop is alive. Disk is 208 GB free (MSI) and 346 GB (Winder).
3. **CORE is still the bottleneck.** CAD-12 has waited on CORE-30 since 13:07, and CAD-03 waits too. CORE-28 (CAD classifies its own snapshots) ends this kind of wait for good.
4. **Figures withdrawn or corrected this afternoon:**
   - Audit CAD-11.1: the SliderSpacer lower edge is 2.728 mm, not 2.89, with a gap of 5.605, not 5.85.
   - Audit TRIG-12.2: the 9.987 MPa "PASS" for TRIG-03's bond is a nominal-footprint figure. On the generated floors it reads 10.58.
   - Audit STOW-01.1: the 2.49 mm midarm clearance, the 0.996 crank margin and the 22.78–22.82 stowed top are withdrawn.
5. **The PlateSliderV3 notch edge is over 6061 yield** (225–450 MPa at E 35 against 240). The plate changes to 7075-T6 (CAD-14), and STR-16's FE checks it.
6. **The pivot screws are not retained in the CAD** (CAD-12: 0.0 mm of thread engaged). CAD-05 and TRIG-10 cover the retention.
7. **Winder housekeeping (VIS-01).** About 80 `px2v_*` / `px2aud_*` browser profiles are left in `%TEMP%`; some may hold synced account data. A uvicorn on port 8765 has been running since 2026-11-30 21:18. Both are outside `C:\PX2work`, so they are yours to clear.
8. The right tip clamps overlap the limbs by 0.09 mm. Listed, not fixed.

## Decisions taken for you

- **The bolt stays at Ø5 in the twin, the diameter BAL-08 picked** (item 7). It is reversible in one file.
- **The nock width has one source, the DesignSpec field.** The bolt is one of your knobs, and DesignSpec is where the knobs live. Frozen presets are untouched (BAL-12).
- **A losses model is added (BAL-11)**, because the two shot models agreeing proves nothing about losses neither has.
- **0.77 % is read at full draw, as you wrote it.** The rear-stop strain is shown beside it (item 4).
- **Nut–sear rules take the largest N_ns of TRIG-12's envelope.** A thin bond margin must come with a proposal for stronger geometry. This only tightens rules.
- **Hand force: a second row on the cocking curve** (CORE-34), and the trigger pull gets a D5 row (TRIG-04). The existing rows are not redefined.
- **Three sims have never passed an audit and keep the 3D aggregation closed:** carriage_statics, slider_beam and stow_kinematics (CORE-05's registry). Each now has a task whose audit covers the whole sim: STR-18, TRIG-22 and STOW-01.
- **The trigger release waits on a peel check of every bonded insert (TRIG-21, item 2).** That is a new gate on TRIG-10. Your rule is unchanged.
- **The CRLF test (CORE-29) keeps a named list of the 27 existing CRLF files, each with the lane that owns it.** Every other file must be LF. CORE may not edit other lanes' files, and converting them would conflict with open branches.
- Earlier today:
  - CAD-03 handed the midarm stow clash to CAD-15.
  - PlateSliderV3 goes to 7075-T6.
  - The pivot screws must be retained.
  - stow_return_clearance is not redefined.
- No threshold, check or test was changed, and no lane was told to change one.

## Usage

- No session has failed on a usage limit since 23:00. Every MSI session that has ended since 15:00 shows no error (the 15:39 and 15:49 ticks, the audits of CAD-11, STR-10 and STR-12). The CAD-03 session and three audits are still running.
- List prices since 15:00: audit CAD-11 #1 8.72 USD (28 min), audit STR-12 #2 8.08 (30 min), audit STR-10 #3 3.24 (25 min), tick 15:49 2.27, tick 14:55 0.68.
- All loops and tasks run on Opus 5.5, as you asked at 07:31. No lane is paused and no auditor was added.
- Four audits are running (CORE-03, VIS-07, BAL-08, TRIG-03), and none is waiting.
