# PX2 — 2026-12-01 15:00
37 tasks are done. Nothing new since 14:52. TRIG-11 merged at 14:43. Three first audits came back as rework: the cam proposal (STR-14), stow (STOW-01) and the validation registry (CORE-05). Every lane has work and both PCs are alive. There have been no new SolidWorks crashes since 13:55.

The full history is in `ops/decisions/SUP.md`.

## Needs you

1. **Hand force is over your 120 N target on the curve you actually cock on (`simulated`, not audited).** The as-built preset at E 35 and μ 0.2 gives 127.1 N outer and 121.5 N inner at the ArmSpacer grip with the string on the hooks. The twin's own `hand_force_target` row still shows 114.04 N PASS, because it reads the string bent at y 5.352. New CORE-34 adds a second row on the cocking curve. The existing row is not edited. The 150 N fail limit is far off. STR-03 (the pick) judges every build on the hook-held value. Nothing to decide until the pick.
2. **Power at your 0.77 % strain.**
   - The as-built preset is at 1.0004 %. On the build string at E 35, STR-11 gives 506.6 N and 19.567 J above brace.
   - **The cam proposal's first round does not hold up (audit STR-14.1, auditor's runs, `simulated`, not audited).**
     - Variant B (24.5 J) braces 7.0 mm forward of where the frozen carriage catches the string. Building it means moving the front-slot arc and the stow slide, so it is not a cam-only change.
     - On every fatter cam, hand force binds before 517 N. Widened to 517 N, B needs 130.3 N at E 35, and its limb stack would have to grow +21.5 mm per limb against your ~4.5 mm.
     - A one-track cam (today's primary with an R13 cable circle) gives 15.6 J at 379 N and 86.8 N at 30 mm. It still needs a new cable anchor.
     - STR-14 is being reworked with the catch, the hook-held hand force and drawn cord anchors.
   - **I read your 0.77 % as at full draw, as you wrote it.** Every cocking stroke goes 1.8 mm further, to the rear stop, where the variants sit at 0.82–0.83 %. Held at the rear stop instead, variant A drops from 16.0 to 13.2 J and its brace tension falls to 1.6 N, nearly slack. STR-03 will give that figure for each build. Tell me if you meant the rear stop.
3. **The 65 % efficiency looks optimistic at 154 gr (BAL-06, `assumed` evidence).** Kooi's model gives 0.54–0.58, and 0.54 puts the bolt at 10.7 J, under the 11 J floor. At 230–260 gr the evidence gives 0.69–0.75. BAL-02 (merged, an upper estimate) gives 0.846. BAL-03, the time-domain model, has been in audit since 14:26 and has to explain the gap term by term. A chronograph test would settle it.
4. **The Cobra R9 row in NORTH_STAR §3 does not match the maker (BAL-06).** The maker gives 220 fps, 165 gr and 24.05 J, so the aim needs 37 J stored, not 41 J. I have not edited your file.
5. **Two CAD edits only you can make.** The API cannot do them, and the operator is not allowed to.
   - (a) MirrorA. Cam: in MirrorComponent1, step 2, untick "create opposite hand" for the fasteners and the 6x25 dowel, then repair Concentric1, 2, 4, 5, 6 and 7.
   - (b) The midarm stow relief, only if CAD-03 and CAD-15 cannot do it through the API. The recipe is in `ops/gui_requests/gui-1796129982.json`. **Corrected figure:** the relief must clear 2.27 mm + 0.2, not 2.49 + 0.2. The 2.49 came from play poses that pushed the rear pin through its slot end cap (audit STOW-01.1).
6. **Stowed height with slot play (audit STOW-01.1, `simulated`, not audited).** With the slot end caps as the stops, the stowed carriage top reaches 23.23 mm in 3 of 9 play cases, against the ≤ 23.0 rule. The string underside is at 24.0. The rear cap protects the crank toggle and the front cap protects the height. Making the front cap the only stop keeps the top under 22.84, but the crank margin drops to 0.97 on the frozen lever against the 1.0 limit. STOW-01's rework lists the options. Nothing to decide yet.
7. **Latch rule R12 depends on the solver step.** TRIG-19 adds an evaluation that does not. Replacing the old rule is your call once that evaluation passes audit.
8. **Still yours:**
   - G-01 limb hang test, G-02 Genmitsu hole plate, G-05 strip datasheet.
   - The nock width and y. BAL-08 designs them now; override if you want.
   - Orbit the 3D view once on a real screen.
   - List-only CAD faults: PinPathsLocal 1.000 mm past the master, and RearPin_TravelLimit 165.340 against the stow 164.342.

## Done since you left

- **TRIG-11** (14:43): the latch contacts are exact arcs, so they no longer depend on faceting. Break, hold, pull and the N_ns/N_st forces are identical at k = 1–32 in all 24 cases. On a converged export, R4 at mc777_102 μ 0.15 is 0.296 mm, a FAIL; the first submission said PASS. TRIG-20 now applies your true-feature measure. [report](reports/TRIG-11.md)
- **CORE-27** (14:09): CAD-11's files are classified in the drift detector. [report](reports/CORE-27.md)
- **VIS-01** (13:54): the 3D viewer skeleton. The parts do not follow the sims yet (VIS-03), and the meshes are still the 2026-11-15 STEP (VIS-02). [report](reports/VIS-01.md)
- **CORE-20** (13:14): your limits are in the preset `asbuilt_2026_12_01_gabriel_limits`: 0.77 %, 120 N at R 216.77, crank 140°. Its 114.0 N is superseded by item 1. [report](reports/CORE-20.md)
- **BAL-02** (12:57): the energy-balance launch model, an upper estimate of efficiency. [report](reports/BAL-02.md)
- **STR-11** (12:42): the twin reproduces the CAD string path (164.810 per half). [report](reports/STR-11.md)
- **CAD-09** (12:21): second read of the limb holder stack, 34/34 self-checks. [report](reports/CAD-09.md)
- Earlier: CORE-23, BAL-06, CORE-19, TRIG-16, CORE-02, TRIG-18, STR-06, STR-02, BAL-07, STR-09, CORE-09, TRIG-01, BAL-01, CORE-11, CORE-04, CORE-08, CAD-02, STR-05, CORE-01, CAD-01, STR-01, CORE-07, DRY-01, CAD-00.

## In progress

- **TRIG:**
  - TRIG-03 (the hardened nut insert) is in its last rework. One more failed audit parks it.
  - TRIG-12 (trigger pull) has been in audit since 14:46. Its envelope over friction senses raises the nut–sear force at 600 N, μ 0.30, from 922.5 to 985.3 N. On that load, TRIG-03's nut bond alone reads 9.987 MPa against 10, a 0.13 % margin (9.24 with the walls).
  - TRIG-04 and TRIG-09 now judge every nut–sear rule at the envelope maximum. TRIG-09 must propose stronger geometry if it comes free. This only tightens rules.
  - Next: TRIG-14 (nut at the CAD bore) and TRIG-20.
- **STR:**
  - STR-10 (two-support limb root) is back in audit after its merge fix.
  - STR-12 is in rework (item 1). STR-14 is in rework (item 2).
  - New STR-17, the over-push case. Every cocking stroke ends on the stop, and near toggle the crank multiplies the push about 10.5×. The auditor's linear estimate at 150 N puts the midarm flank at 35.7 MPa against 30 and the pin at 198 MPa. STR-17 solves it and gives the grip force at which the first part reaches its limit.
- **CORE:**
  - CORE-03 (one measurement updates everything) is fixing the tests that broke when BAL-02 merged. It now refuses a calibrated run that the energy balance would ignore, and new BAL-10 lifts that.
  - CORE-05 (validation registry) is in rework. Its audit found two problems: it credits audits to packages a branch never changed, and it misses core code such as `sections.py` that changes a sim's numbers.
  - Next: CORE-30 and CORE-28, which end the drift deadlocks. CAD-12 has waited since 13:07, and CAD-03 will wait too. Then the new CORE-34.
- **BAL:** BAL-03 (time-domain model) is in audit. BAL-08 (bolts at 154, 250 and ~400 gr, with the nock) is running. Next is the new BAL-10 (weighed masses reach the energy balance).
- **CAD:**
  - CAD-11 (cam grooves as built) has been in audit since 14:49.
  - CAD-03 has been in its last session on the midarm relief since 14:40, with one API action per call. If it fails, the relief moves to CAD-15.
  - CAD-10 is in rework on one defect. CAD-12 waits on CORE-30.
- **VIS:**
  - VIS-07 (2.5D layer view) is in rework, on its checks only.
  - STOW-01 is in rework. Its play study ignored the slot caps (item 6), and five mutations that make a failing check pass go unnoticed by the tests.
  - Next: VIS-02 (meshes from the current CAD).

## Problems

1. **SolidWorks on MSI crashed twice (13:19, 13:51) and hung twice (13:25, 13:54)**, all on large sketch-edit scripts in CAD-03. It was restarted at 13:55. Two "Error Report" windows were still open at 14:03. There has been no new event since. CAD uses one action per call now.
2. **The CORE lane is the bottleneck.** It has 9 tasks ready and the deadlock fix (CORE-30) is queued behind CORE-03's fifth rework. CAD-12 has waited since 13:07. CORE-28 makes CAD classify its own snapshots, so this class of wait ends there.
3. **Figures withdrawn this tick (audit STOW-01.1):** the 2.49 mm midarm clearance (CAD), and the 0.996 crank margin and 22.78–22.82 stowed top (CORE). The board lines that quoted them (CAD-03, CAD-15, CORE-18, CORE-32) now say so.
4. **The PlateSliderV3 notch edge is over 6061 yield** (225–450 MPa at E 35 against 240). The plate changes to 7075-T6 (CAD-14), and STR-16's FE checks it.
5. **The pivot screws are not retained in the CAD** (CAD-12: 0.0 mm of thread engaged). CAD-05 and TRIG-10 name the retention.
6. **Both PCs are slow.** A full suite takes 18–38 min. Health at 14:50 (MSI) and 14:49 (Winder) shows every loop alive. Disk is 207 / 351 GB free.
7. **Winder housekeeping (VIS-01).** About 80 `px2v_*` / `px2aud_*` browser profiles are left in `%TEMP%`; some may hold synced account data. A uvicorn on port 8765 has been running since 2026-11-30 21:18. Both are outside `C:\PX2work`, so they are yours to clear.
8. The right tip clamps overlap the limbs by 0.09 mm. Listed, not fixed.

## Decisions taken for you

- **0.77 % is read at full draw, as you wrote it.** The rear-stop strain is shown beside it, and STR-03 gives the energy cost of the other reading (item 2).
- **Nut–sear rules take the largest N_ns of TRIG-12's envelope**, and a thin bond margin must come with a stronger-geometry proposal. This only tightens rules.
- **Hand force: a second row is added on the cocking curve**, and the existing row is not redefined (CORE-34).
- **The midarm relief target is 2.27 + 0.2 mm** until STOW-01's rework is merged.
- Earlier today: CAD-03 may hand the midarm clash to CAD-15. PlateSliderV3 goes to 7075-T6. The pivot screws must be retained. stow_return_clearance is not redefined.
- No threshold, check or test was changed, and no lane was told to change one.

## Usage

- No session has failed on a usage limit since 23:00. The MSI logs through 14:49 show is_error false. The 14:44 tick cost 3.82 USD (11 min) and audit STR-14 #1 cost 7.94.
- All loops run on Opus 5.5. No lane is paused and no auditor was added. Four audits are running (TRIG-12, CAD-11, STR-10, BAL-03), and none is waiting.
