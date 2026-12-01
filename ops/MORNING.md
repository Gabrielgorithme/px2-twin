# PX2 — 2026-12-01 16:35
38 tasks are done, none merged since 15:38. Your wrap-up of 16:10 is now in force: 42 tasks outside your lists are held, and each lane will go idle once its essential list is done. Both PCs and every loop are alive.

The full history is in `ops/decisions/SUP.md`.

## Needs you

1. **Wrap-up applied. Check that the cut is the one you meant.**
   - Held by a new board task, `HOLD-WRAPUP`, which is added to each held task's deps. I did not park them, because each park sends you a phone push. To release a task, remove `HOLD-WRAPUP` from its deps.
   - Kept beyond your lists, because a listed task depends on them:
     - **TRIG-21:** the bond-peel check of every insert. It has gated TRIG-09 since 15:54. It is latch safety and only tightens a rule.
     - **BAL-11:** limb modes, string mass and axle friction. BAL-04 has to give the reversed limb strain while the limbs ring after the shot, and that needs the modes. This is your "unless strictly blocking BAL-04" case.
   - Held, with a risk you should know about:
     - **TRIG-22, the rear carriage pin in bending.** The auditor's hand estimate is 575–1169 MPa at the rear stop against a 500 MPa limit (`assumed`). No sim carries it. STR-12's rework must still run the twin's own pin model. If you want this checked before prototype 2, release TRIG-22.
     - **BAL-13.** BAL-03's peaks near brace move +0.6–0.9 % with the solver step (case law B4). BAL-04 inherits this.
   - VIS stops after VIS-07 (in audit #4) and STOW-01 (in rework). Every other VIS task is held.
2. **The nut insert's bond margin is 0.08 % (`simulated` loads, `assumed` stress model, not audited).**
   - TRIG-12 restated R9c on the run-maximum nut–sear force: 983.8 N at 600 N and 847.7 N at 517 N (μ 0.30).
   - On that load, A4 at 6.4 mm wide reads 9.99 MPa against the 10 MPa limit. At 6.5 mm it is 9.84, at 6.6 mm 9.69. The older A2 fails at 10.20.
   - TRIG-03's auditor has been told to judge the rule on the run maximum. TRIG-09 must state the width it releases, and a margin this thin must come with a stronger machinable geometry. No limit is changed.
3. **Hand force is over your 120 N target on the curve you actually cock on (`simulated`, not audited).**
   - The as-built preset at E 35 and μ 0.2 gives 127.1 N outer and 121.5 N inner at the ArmSpacer grip.
   - The twin's existing row still shows 114.04 N PASS, because it reads the string bent at y 5.352.
   - CORE-34, the second row on the cocking curve, is now held by the wrap-up. STR-03 still judges every build on the hook-held value.
4. **Bonded inserts may be loaded in peel (`assumed` model).** TRIG-03's Winkler beam (an upper bound) puts the nut insert's bond in tension at 37–57 MPa. Your rule is that the bond never sees peel. TRIG-21 checks this with a converged model, and the release waits on it.
5. **Power at your 0.77 % strain.**
   - The as-built preset is at 1.0004 %. On the build string at E 35 it gives 506.6 N and 19.567 J (STR-11).
   - The cam proposal's first round did not hold up (audit STR-14.1). The fatter cams bind on hand force before 517 N. Variant B braces 7.0 mm off the frozen catch.
   - STR-14 is being reworked.
   - I read 0.77 % as at full draw, as you wrote it. At the rear stop the variants are at 0.82–0.83 %. Tell me if you meant the rear stop.
   - STR-10: the limb root as the CAD holds it can push the nut force at E 40 to 632–637.5 N, above the 600 N the latch is sized for.
6. **The 65 % efficiency looks optimistic at 154 gr (BAL-06, `assumed` evidence).** The literature gives 0.54–0.58, which puts the bolt at 10.7 J, under the 11 J floor. Both twin models give about 0.87 (`simulated`), but they share one bow model. BAL-11 adds the missing losses.
7. **Cobra R9 row in NORTH_STAR §3:** the maker gives 220 fps, 165 gr and 24.05 J, so the aim needs 37 J stored, not 41. I have not edited your file.
8. **Bolt diameter: the reason given for Ø5 is wrong (audit BAL-08.1, 16:17).**
   - Over the guide, the string sits 0.61–0.82 mm **above** the Ø5 axis, because the BoltGuide walls lift it. It is not 0.11–0.57 mm below, as BAL-08 said.
   - The BoltSpring hump sits 0.69 mm above the tang, not 2.66. The proposed fix of bending the spring 3 mm down would drive it 2.3 mm into the tang.
   - A Ø5 bolt has 1.07 mm of radial play in the R 3.57 trough.
   - BAL-08's joules are on a 1.00 % strain build, which your 0.77 % cap rules out.
   - BAL-08 is in rework. The twin keeps Ø5 for now. If Ø7 was your intent, override it in `bolts_v1.json`.
9. **Stowed height with slot play (STOW-01 rework, `simulated`, not audited).**
   - With the slot end caps as stops, the stowed carriage top reaches 23.228 mm against the 23.0 rule, in 3 of 9 play cases. The string underside is at 24.0.
   - Proposal D, not decided: trim PlateSliderV3's rear-top corner by 0.328 mm (0.297 mm²). The top then stays ≤ 22.9 over the whole play box, and the crank margin is unchanged. The upper jaw's strength after the trim is not checked.
   - Alternative: move the rear cap forward ≥ 0.0705 mm. The crank margin then falls to 1.029, and below 1.0 on the frozen lever.
   - The midarm relief now needs 2.27 + 0.2 = 2.47 mm, not 2.69.
10. **Two CAD edits only you can make.**
    - (a) MirrorA. Cam: in MirrorComponent1 step 2, untick "create opposite hand" for the fasteners and the 6x25 dowel, then repair Concentric1, 2, 4, 5, 6 and 7.
    - (b) The midarm stow relief: the top-edge line at 4.0° to the pin line. CAD-15, which would have tried it through the API, is held by the wrap-up.
11. **Latch rule R12 depends on the solver step.** TRIG-19, the step-free evaluation, is held by the wrap-up.
12. **Still yours:**
    - G-01 limb hang test, G-02 Genmitsu hole plate, G-05 strip datasheet.
    - Orbit the 3D view once on a real screen.
    - List-only CAD faults: PinPathsLocal 1.000 mm past the master, and RearPin_TravelLimit 165.340 against the stow 164.342.

## Done since you left

- Nothing merged since 15:38.
- **STR-10** (15:38): draw_force can hold the limb in two supports, as the CAD does. Free root: −1.3 % force, +1.1 % energy (E 35). [report](reports/STR-10.md)
- **TRIG-11** (14:43): the latch contacts are exact arcs. R4 at mc777_102 μ 0.15 is 0.296 mm, a FAIL. [report](reports/TRIG-11.md)
- **CORE-27** (14:09), **VIS-01** (13:54, viewer skeleton), **CORE-20** (13:14), **BAL-02** (12:57, energy-balance model), **STR-11** (12:42), **CAD-09** (12:21).
- Earlier: CORE-23, BAL-06, CORE-19, TRIG-16, CORE-02, TRIG-18, STR-06, STR-02, BAL-07, STR-09, CORE-09, TRIG-01, BAL-01, CORE-11, CORE-04, CORE-08, CAD-02, STR-05, CORE-01, CAD-01, STR-01, CORE-07, DRY-01, CAD-00.

## In progress

What each lane still has to do under the wrap-up:

- **TRIG:**
  - TRIG-03 has been in its third and last audit since 15:53. One more failure parks it.
  - TRIG-12 is being reworked.
  - Then TRIG-14, TRIG-20, TRIG-21, TRIG-02, TRIG-04, TRIG-05, TRIG-06, TRIG-08, TRIG-09, TRIG-07, and finally TRIG-10, the release.
- **STR:**
  - STR-14 (cam proposal) and STR-12 (carriage statics, rework after audit #2; one more failure parks it).
  - Then STR-16 and STR-08.
  - STR-13, STR-15 and STR-03 (the pick) wait on CAD-10 and CAD-11. STR-04 comes after the pick.
- **CORE:**
  - CORE-03 is in audit, and CORE-05 is running.
  - Then CORE-30, which unblocks CAD-03 and CAD-12, then CORE-28 and CORE-29. After that the lane idles.
- **BAL:**
  - BAL-03 is running. BAL-08 is in rework (the Ø5 reasons, item 8).
  - Then BAL-05, BAL-11 and BAL-04. After that the lane idles.
- **CAD:**
  - CAD-03 is submitted and waits on CORE-30.
  - CAD-10 is running, and CAD-11 is in rework.
  - Then CAD-12, CAD-13 and CAD-14. CAD-06 comes after STR-03, and CAD-05 then CAD-07 after TRIG-10.
- **VIS:** VIS-07 is in audit #4 and STOW-01 is in rework. Then the lane idles.

## Problems

1. **SolidWorks on MSI crashed or hung five times between 13:19 and 15:26.** The last crash was at 14:46, on a read-only face listing of PlateMidarmV2. The operator restarted it.
   - The CAD lane cannot kill a hung SolidWorks: the permission system denies it.
   - I could not open the permission settings to add a narrow rule. That rule is yours to add.
2. **Winder is CPU-bound.** Four to five full pytest runs go at once. BAL-03's suite was at 71 tests after 15 min, half the morning's pace. The wrap-up should free CPU once VIS and CORE go idle.
   - MSI has about 3 GB of RAM free with SolidWorks open.
   - Disk is fine: 207 GB free on MSI, 351 GB on Winder.
3. **Figures withdrawn this afternoon:**
   - BAL-08's Ø5 reasoning and its 2.66 mm spring gap (item 8).
   - The SliderSpacer edge: 2.728 mm, not 2.89 (CAD-11.1).
   - TRIG-03's R9c of 9.71, now 9.99 (item 2).
   - STOW-01's 2.49 mm relief figure, now 2.27 (item 9).
4. **PlateSliderV3 notch edge is over 6061 yield** (225–450 MPa at E 35, against 240). The plate goes to 7075-T6 in CAD-14 and is checked by STR-16's FE.
5. **The pivot screws are not retained in the CAD** (0.0 mm of thread engaged). CAD-05 and TRIG-10 cover it.
6. **Winder housekeeping, yours:**
   - About 80 `px2v_*` / `px2aud_*` browser profiles in `%TEMP%`.
   - A uvicorn has been running on port 8765 since 2026-11-30 21:18.
7. **Open GUI requests** gui-1796129982 and -992 (CAD-03 edits, operator declined, older than 2 h) and gui-1796134859 (the SolidWorks restart, done).

## Decisions taken for you

- **Wrap-up (yours, 16:10) applied:**
  - 42 tasks are held.
  - TRIG-21 and BAL-11 are kept as strict dependencies of listed tasks.
  - TRIG-22 and BAL-13 are held, with their risks named (item 1).
- **Nut insert bond:** R9c is judged on TRIG-12's run-maximum force, not on the creep transient. This only tightens the check.
- Earlier today:
  - The bolt stays at Ø5 for now.
  - The nock width has one source.
  - 0.77 % is read at full draw.
  - Nut–sear rules take the largest N_ns of the envelope.
  - The release waits on the peel check.
  - PlateSliderV3 goes to 7075-T6.
  - The pivot screws must be retained.
- No threshold, check or test was changed, and no lane was told to change one.

## Usage

- Since 16:00: effort is medium, and every tier and loop runs on claude-opus-5-5 (your pcs.json change). No loop was removed, and none is paused.
- No session has failed on a usage limit since 23:00.
- Three audits are running: CORE-03, TRIG-03 and VIS-07. AUD-W2 on Winder is idle since BAL-08.
- CAD-03 waits for an MSI auditor. No auditor was added.
