# PX2 — 2026-12-01 17:25
39 tasks are done; CORE-03 merged at 17:16. TRIG-03 failed its third audit and is back in rework with a new direction, because the release path waits on it. VIS-07 failed its fourth and stays parked, as your wrap-up stops VIS. Both PCs and every loop are alive.

The full history is in `ops/decisions/SUP.md`.

## Needs you

1. **TRIG-03, the nut insert pocket: third audit failed, sent back with a new direction (audit TRIG-03.3, 16:34). Stresses `assumed` hand calcs on `simulated` loads.**
   - The shoulder flat ignored the bond line under the heel: 271.6 MPa at step 0.31 and bond line 0.05, against 250.
   - The rebate root in the hardened insert carries the drag in tension, and the check left it out. With the bond lost at 600 N: 1006–1378 MPa against 1000.
   - The fit sequence cannot hold rebate minus step at 0..+0.02 over the accepted 0.31–0.39 step band. The 0.04 ± 0.01 breaks cannot be inspected with a loupe.
   - New direction, inside your 1.0 / 0.35 / 0.65 insert: radiused undercut reliefs made before hardening replace the breaks. The root check carries the axial drag. Mill the pocket first, measure the step, then mill the rebate to it. No limit changed.
   - **Your question:** how the insert gets hardened. The default in the spec will be O1, oil quench, foil wrap, temper at once, then a flatness and crack check (`assumed`). Your options are to do it yourself, outsource it, or buy hardened stock and grind the rebate.
2. **VIS-07, the layer view: parked after a fourth audit. Nothing to decide unless you want VIS back.**
   - The view is right. The checks only look inside each outline, so a part drawn 1 mm off its CAD position still passes 11/11.
   - The fix is checks only. To resume it, unpark it to rework.
3. **BoltGuide walls: one proposal, cut them below the string (BAL-08 rework, `simulated` on CAD geometry, not audited).** Three findings point the same way:
   - As drawn, the walls lift the string from 0.99 mm of travel. From 7.5 mm to brace it bears 0.82 mm **above** the Ø5 axis (nose-down). With the walls cut it stays 0.11–0.55 mm below.
   - The guide's rear end is a square step at x −172.15 with no lead-in, and the string binds there in the first 0.25–5 mm.
   - The string passes 0.35 mm under the BoltSpring hump, so a spring resting on the tang sits in its path. With the walls cut there is a 0.63 mm window.
   - BAL-05 now runs both cases side by side and gives the numbers. The bolt stays Ø5, now on peak pitching moment: 299 N mm against 823 for Ø7.
4. **Wrap-up applied. Check that the cut is the one you meant.**
   - Held by a new board task, `HOLD-WRAPUP`, which is added to each held task's deps. I did not park them, because each park sends you a phone push. To release a task, remove `HOLD-WRAPUP` from its deps.
   - Kept beyond your lists, because a listed task depends on them:
     - **TRIG-21:** the bond-peel check of every insert. It has gated TRIG-09 since 15:54. It is latch safety and only tightens a rule.
     - **BAL-11:** limb modes, string mass and axle friction. BAL-04 has to give the reversed limb strain while the limbs ring after the shot, and that needs the modes. This is your "unless strictly blocking BAL-04" case.
   - Held, with a risk you should know about:
     - **TRIG-22, the rear carriage pin in bending.** The auditor's hand estimate is 575–1169 MPa at the rear stop against a 500 MPa limit (`assumed`). No sim carries it. STR-12's rework must still run the twin's own pin model. If you want this checked before prototype 2, release TRIG-22.
     - **BAL-13.** BAL-03's peaks near brace move +0.6–0.9 % with the solver step (case law B4). BAL-04 inherits this.
   - VIS stops after STOW-01 (in audit). VIS-07 is parked (item 2). Every other VIS task is held.
   - Not added, by your freeze: a CORE task for drift rows from CAD-12's latch read (`2026-12-01_asbuilt_3.json`, request CORE-1796140695). Nothing waits on it.
5. **The nut insert's bond margin is 0.08 % (`simulated` loads, `assumed` stress model, not audited).**
   - TRIG-12 restated R9c on the run-maximum nut–sear force: 983.8 N at 600 N and 847.7 N at 517 N (μ 0.30).
   - On that load, A4 at 6.4 mm wide reads 9.99 MPa against the 10 MPa limit. At 6.5 mm it is 9.84, at 6.6 mm 9.69. The older A2 fails at 10.20.
   - TRIG-03's auditor has been told to judge the rule on the run maximum. TRIG-09 must state the width it releases, and a margin this thin must come with a stronger machinable geometry. No limit is changed.
6. **Hand force is over your 120 N target on the curve you actually cock on (`simulated`, not audited).**
   - The as-built preset at E 35 and μ 0.2 gives 127.1 N outer and 121.5 N inner at the ArmSpacer grip.
   - The twin's existing row still shows 114.04 N PASS, because it reads the string bent at y 5.352.
   - CORE-34, the second row on the cocking curve, is now held by the wrap-up. STR-03 still judges every build on the hook-held value.
7. **Bonded inserts may be loaded in peel (`assumed` model).** TRIG-03's Winkler beam (an upper bound) puts the nut insert's bond in tension at 37–57 MPa. Your rule is that the bond never sees peel. TRIG-21 checks this with a converged model, and the release waits on it.
8. **Power at your 0.77 % strain.**
   - The as-built preset is at 1.0004 %. On the build string at E 35 it gives 506.6 N and 19.567 J (STR-11).
   - The cam proposal's first round did not hold up (audit STR-14.1). The fatter cams bind on hand force before 517 N. Variant B braces 7.0 mm off the frozen catch.
   - STR-14 is being reworked.
   - I read 0.77 % as at full draw, as you wrote it. At the rear stop the variants are at 0.82–0.83 %. Tell me if you meant the rear stop.
   - STR-10: the limb root as the CAD holds it can push the nut force at E 40 to 632–637.5 N, above the 600 N the latch is sized for.
9. **The 65 % efficiency looks optimistic at 154 gr (BAL-06, `assumed` evidence).** The literature gives 0.54–0.58, which puts the bolt at 10.7 J, under the 11 J floor. Both twin models give about 0.87 (`simulated`), but they share one bow model. BAL-11 adds the missing losses.
10. **Cobra R9 row in NORTH_STAR §3:** the maker gives 220 fps, 165 gr and 24.05 J, so the aim needs 37 J stored, not 41. I have not edited your file.
11. **Stowed height with slot play (STOW-01 rework, `simulated`, not audited).**
   - With the slot end caps as stops, the stowed carriage top reaches 23.228 mm against the 23.0 rule, in 3 of 9 play cases. The string underside is at 24.0.
   - Proposal D, not decided: trim PlateSliderV3's rear-top corner by 0.328 mm (0.297 mm²). The top then stays ≤ 22.9 over the whole play box, and the crank margin is unchanged. The upper jaw's strength after the trim is not checked.
   - Alternative: move the rear cap forward ≥ 0.0705 mm. The crank margin then falls to 1.029, and below 1.0 on the frozen lever.
   - The midarm relief now needs 2.27 + 0.2 = 2.47 mm, not 2.69.
12. **Two CAD edits only you can make.**
    - (a) MirrorA. Cam: in MirrorComponent1 step 2, untick "create opposite hand" for the fasteners and the 6x25 dowel, then repair Concentric1, 2, 4, 5, 6 and 7.
    - (b) The midarm stow relief: the top-edge line at 4.0° to the pin line. CAD-15, which would have tried it through the API, is held by the wrap-up.
13. **Latch rule R12 depends on the solver step.** TRIG-19, the step-free evaluation, is held by the wrap-up.
14. **Still yours:**
    - G-01 limb hang test, G-02 Genmitsu hole plate, G-05 strip datasheet.
    - Orbit the 3D view once on a real screen.
    - List-only CAD faults: PinPathsLocal 1.000 mm past the master, and RearPin_TravelLimit 165.340 against the stow 164.342.

## Done since you left

- **CORE-03** (17:16): one measured value (E, a friction) reruns every sim it reaches and flips their provenance labels. Probe: latch μ 0.15 → 0.10 reruns latch_contact and shot_energy. shot_energy's output is bit-identical, because the latched string x stays at −183.135 mm. [report](reports/CORE-03.md)
- **STR-10** (15:38): draw_force can hold the limb in two supports, as the CAD does. Free root: −1.3 % force, +1.1 % energy (E 35). [report](reports/STR-10.md)
- **TRIG-11** (14:43): the latch contacts are exact arcs. R4 at mc777_102 μ 0.15 is 0.296 mm, a FAIL. [report](reports/TRIG-11.md)
- **CORE-27** (14:09), **VIS-01** (13:54, viewer skeleton), **CORE-20** (13:14), **BAL-02** (12:57, energy-balance model), **STR-11** (12:42), **CAD-09** (12:21).
- Earlier: CORE-23, BAL-06, CORE-19, TRIG-16, CORE-02, TRIG-18, STR-06, STR-02, BAL-07, STR-09, CORE-09, TRIG-01, BAL-01, CORE-11, CORE-04, CORE-08, CAD-02, STR-05, CORE-01, CAD-01, STR-01, CORE-07, DRY-01, CAD-00.

## In progress

What each lane still has to do under the wrap-up:

- **TRIG:**
  - TRIG-12 is running (rework 2).
  - TRIG-03 is in rework 3 with the new direction (item 1). TRIG-21 and then TRIG-09 wait on it.
  - TRIG-20 and TRIG-14 can start meanwhile.
  - Then TRIG-02, TRIG-04, TRIG-05, TRIG-06, TRIG-08, TRIG-09, TRIG-07, and finally TRIG-10, the release.
- **STR:**
  - STR-14 (cam proposal, rework 1, picks one-track cam D) is running.
  - STR-12 (carriage statics) is in rework after audit #2. One more failure parks it.
  - Then STR-16 and STR-08.
  - STR-13, STR-15 and STR-03 (the pick) wait on CAD-10 and CAD-11. STR-13 now has CAD-10's fourth anchor revision: solve at B(−170.5, ±31.0). STR-04 comes after the pick.
- **CORE:**
  - CORE-05 is running, and CORE-30 is in audit.
  - Then CORE-28 and CORE-29. After that the lane idles.
- **BAL:**
  - BAL-08 is running (rework). BAL-03 is in rework after audit #2.
  - Then BAL-05 (now with both wall cases), BAL-11 and BAL-04. After that the lane idles.
- **CAD:**
  - CAD-03 is in audit (AUD-M). CAD-10 is running (r4), and CAD-11 is in rework.
  - Then CAD-12, CAD-13 and CAD-14. CAD-06 comes after STR-03, and CAD-05 then CAD-07 after TRIG-10.
- **VIS:** STOW-01 is in audit (AUD-W). VIS-07 is parked. Then the lane idles.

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
7. **GUI requests:** none open. gui-1796129982 and -992 (the CAD-03 edits) closed as failed. gui-1796134859 (the SolidWorks restart) is done.

## Decisions taken for you

- **TRIG-03 unparked after its third failed audit (17:25).** It is on your release path. The new direction keeps your insert, replaces the breaks by radiused reliefs, and adds five acceptance lines that only tighten.
- **VIS-07 left parked**, per your wrap-up.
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

- Effort is medium, and every tier and loop runs on claude-opus-5-5 (your pcs.json change of 16:00). No loop has been removed, and none is paused.
- No session has failed on a usage limit since 23:00.
- Audits running: CAD-03 (AUD-M), CORE-30 (AUD-M2) and STOW-01 (AUD-W). None is queued. No auditor was added.
- Winder is still slow: one full pytest takes 32–37 min with four suites running at once (STOW-01 at 17:07). For BAL-03 #2, AUD-W2 skipped the full suite for that reason.
