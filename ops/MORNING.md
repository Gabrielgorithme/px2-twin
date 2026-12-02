# PX2 — 2026-12-02 08:12
60 tasks done; nothing has changed since CAD-14 (hook plates to 7075-T6) merged at 06:50. Winder has been silent since 06:43 (89 min at 08:12), and all its loops had already stopped on the requested stop, so only MSI's CAD loop and auditor are up, and both are idle. TRIG-03 still needs your pick on the nut insert.

Full history: `ops/decisions/SUP.md`.

## Needs you

1. **Trigger chain (TRIG-03 → TRIG-21 → TRIG-09 → TRIG-10 → CAD-05 → CAD-07). TRIG-03 is blocked on your choice.**
   - **F1 and F2 are fixed** (A7n = A7 with a milled root notch read with a DTI, floors milled to the walls): R9b worst 219.9 MPa against 250.
   - **R9c (bond alone ≤ 10 MPa) fails at 600 N μ 0.30** on the audited segment rule, `simulated` loads, `assumed` stresses:
     - A7n 10.32 MPa at N_ns 983.8 N, 10.33 at 985.3 N. At 517 N it passes: 8.68.
     - A pass needs 4.611 mm of bonded length. A7n has 4.471. s_in is capped at 3.4 by R11 (1.5586 at 3.4, 1.47 at 3.5). The outboard end is set by the released outline, and the width by the 6.6 plate.
   - **Options** (all are yours: they change the nut layout, brief 2.1 or the nut's lubrication):
     - (a) Nut layout change for a longer insert: move the bore, or change R11. Moving the bore conflicts with TRIG-14, which is being rebuilt around the as-built bore.
     - (b) w 6.6 with the insert's long edges left as ground (breaks ≤ 0.02 instead of the brief's 0.1 stoning): segment 10.00, envelope 10.02. No margin, and the envelope still fails.
     - (c) Oil on the nut–sear contact. μ 0.15 roughly halves the drag. You delegated oil on the sear–trigger contact only, not here.
     - (d) The station rule: A7n still fails at 10.07, and the switch would redefine a check. Not allowed.
     - **I would do (a), as one nut layout change that also gives the insert a geometric hold-down (your O1 question below).** (c) is the cheapest pass, but it would make a string-holding part depend on oil.
   - **Your question (O1, brief 2.1), unchanged:** with the bond lost, the insert has no equilibrium past dowel s 0.90–1.23 (the dowel goes to 1.345). The bond-lost root check covers s ≤ 0.6 only.
   - **TRIG-14 (nut pivot)** is running again, being regenerated on the merged pull model. It found that since TRIG-12's merge the v3b16 break angle at μ 0.30 moves up to 0.0039° (R4 0.0006 mm) with the solver step; before, it did not move at all. No pass or fail depends on it. Tracing the cause is now a line on TRIG-23 (the review's B4 lesson). On the current simulator, route (b) fails R8 (36.20 N against 30 at 517 N μ 0.15) and route (c) fails R8 (39.23). The sear tail on 6061-T6 fails at 153.9 MPa against 138, and passes on 7075. My route (b) pick is suspended until the new tables exist.
   - **New, TRIG-23 (boarded 05:35, before TRIG-10):** the pull model's `cad_seat` uses NutV2's string-seat arm 9.0831 mm for every nut. With the bore at z 17 the true arm is 8.083, so pull and N_st on route (c) and as-built z17 are overstated by up to 1.12× (v3c17, 517 N μ 0.15: 34.32 N against 31.96 with its own arm). **R8 fails at μ 0.15 on every route under either model**, so the route ranking does not change. TRIG-10 now waits for TRIG-23.
   - **TRIG-20 merged at 04:54** (R1/R3/R4 measured on the true features, your 10:29 decision; R1 1.3453 mm against 1.0, `simulated`).
2. **Build pick (STR-03: every dependency is done since STR-15 merged at 04:27. It runs on STR after STR-16, then STR-04).**
   - **STR-13: at 0.77 % strain no frozen-cam build reaches the 11 J floor**, which needs 16.92 J stored at η 0.65 (`assumed`).
     - Best: 15.89 J stored (10.33 J at the bolt), 30 mm strip, bracket B(−120, ±78.1), 532 N at E 35 and 607 N at E 40.
     - At 1.0 %: 24.82 J, but 136 N hand force against your 120.
     - **Decision:** keep 0.77 % and about 10 J, or allow 0.85–1.0 %. I have not overruled you.
   - **New from STR-15 (merged, `simulated`, E 35 `assumed`): today's build on the real CAD grooves takes 628.6 N on the hooks at the rear stop**, above the 600 N overload. It crosses 600 N from E 33.4 GPa. Latched 506.6 N, full draw 598.5 N, 19.8 J. The CAD grooves change the curve by ≤ 0.003 N, so this is the build, not the groove model.
   - **Also STR-15:** the string turns 82.5–83.9° over a sharp 90° notch edge on each PlateSliderV3, 398–424 N per edge (D/d 0 for the cord). Proposal: an R1.5 break as the minimum, a saddle of R ≥ 3 preferred. Boarded on CAD-06.
3. **Ballistics (BAL-11 merged 05:23, BAL-08 05:52, BAL-05 06:21; BAL-04 ready, its loop on Winder is stopped).**
   - **BAL-11 (merged): the missing losses explain only 5.8 % of the gap.** At 154 gr, η 0.850 nominal (0.821 at high loss) against the literature's 0.54. 6.07 J stays unexplained. Modes 0.03 J, string mass 0.14 J, axle 0.15 J, hysteresis 0.08 J (all `simulated` on `assumed` inputs).
   - **Limb ringing, for BAL-04:** 0.098 % reversed strain per shot with 49 reversals above half at 154 gr. Dry fire reaches 0.31 % (indication).
   - **BAL-08 merged (bolts 154/250/~400 gr, `simulated` on STR-11's 19.57 J at 1.00 %):** B154 57.6 m/s, 16.5 J; B250 47.4 m/s, 18.2 J; B400 38.2 m/s, 18.9 J. At 0.77 % (ε² scaling, `assumed`): 9.8 / 10.8 / 11.2 J, so only B400 clears 11 J. **The string peaks at 1151 N per half after a B154 shot** (707 N B250, 425 N B400), against the 600 N overload. BAL-04 (after-shot loads) has to carry this.
   - **BAL-05 (bolt on the rail) merged at 06:21** (AUD-M reproduced it to the digit; the slack threshold moves no result by more than 0.005 mm). With the BoltGuide walls as drawn, the twin cannot say whether the bolt stays on the trough. The string is slack 1.2–1.4 ms after the snap (about 1–10 mm of travel). If the slack cord re-tensions at its rest height, the tail lifts ≤ 0.40 mm and the tang stays ≤ 92 MPa. If it stays where it touched the face, the tail is thrown 2.2–8.9 mm (μ_nock 0.1–0.3) and the B400 tang reaches 373 MPa against 350. **With the walls cut below the string, the bolt stays down under both bounds** (rear ≤ 0.017 mm, nose 0.13–0.31 mm). The proposal to cut the walls stands, partly because of this uncertainty. Everything is `simulated` on `assumed` inputs. Your CAD call; nothing to decide tonight.
4. **TRIG-22: the rear carriage pin (Ø3 dowel) fails, and the fix needs a test decision.**
   - Numbers (`simulated` loads, 500 MPa limit `assumed`): frozen at the rear stop, 636 MPa with stiff supports and 1342 with loose ones; as-built 626 / 1318. **At 517 N full draw, already 524–1104.** Hook-path flank 31.36 MPa WARN against 30.
   - Adding these as scorecard rows makes two existing tests fail: the slider_beam all-PASS test and the golden FAIL set. Because the pin really fails, I may not authorise those test edits. Options:
     - (a) scope the slider_beam test to its three original rows and add the two pin FAILs to golden. This only adds strictness. The lane recommends it.
     - (b) the sim exports fields and core builds the rows (golden still gains two FAILs).
     - (c) fields only, no rows: the scorecard says nothing about a pin 2.6× over its limit.
     I would do (a).
   - **Done and parked again at 03:40 with the choice ready.** The rows switch on when you pick a, b or c.
   - **Pin fix options (CORE, `simulated`; E 35 μ 0.2, MPa stiff/loose supports, as-built, at 517 N then 600 N; limit 500 `assumed`):**
     - A3 Ø5 pin: 134/299, 156/347. The only one with margin at both bounds, 600 N and μ 0.3. Needs Ø5 dowels bought, 6.2 slots in the four slotted plates, and every slider, carriage and midarm bore opened.
     - A2 Ø4 pin: 264/569. Fails with loose supports.
     - A6 slider remade in Al or brass and tied to the carriage plate in x, plus a bushed midarm eye to |y| 3.2: 236/372, 273/432. Marginal at μ 0.3.
     - Hardened Ø3 (ISO 8734): same stress; you would set the pin limit per material.
     CORE recommends A3 if the plates take a 6.2 slot, else A6. I agree: strong over minimal. It is a CAD and a purchase, so it is yours.
   - The dowel material is not in any snapshot (fix list #12). Until it is read, it is carried as `assumed` bounds.
5. **Two CAD edits only you can make.** (a) MirrorA. Cam: untick "create opposite hand" for the fasteners and the 6x25 dowel in MirrorComponent1 step 2, then repair Concentric1, 2, 4, 5, 6 and 7. (b) Midarm stow relief: top edge at 4.0° to the pin line, relief ≥ 2.47 mm (CAD-15).

## Later

- **CORE follow-up, not boarded (your freeze):** request SUP-1796171618. (1) Fold `bolt` into CAD_INPUTS after BAL-08 and BAL-05 merge. (2) Add a DATA_INPUTS fingerprint for `docs/strings/cad_string_path_metrics.json`.
- **STR-08 (limb root, in rework after audit #1) asks for two things, put on held tasks:** CAD-08 gets the retainer crown R 100 → R 40 and slot 5.21 +0.05/0 (as drawn the limb rides the R 1.0 blend from ~110 mm of draw at 317–329 MPa; R 40 keeps it at 49 MPa, `simulated`). CORE-24 gets the CAD root as a DesignSpec choice: 510.5–530.1 N and 0.972–1.010 % against the rigid clamp's 517.0 N / 1.000 % (E 35 `assumed`). Both are behind `HOLD-WRAPUP`.
- **Not boarded (freeze):** the CAD read of the dowel material and bore fits (request CAD-1796174679). Say if you want it.
- **CAD-14 (merged):** SliderSpacer is derived from PlateSliderV3 but is still 6061-T6. STR-16 should say whether it carries the side load.
- **STR-15 noticed:** STR-02 and STR-13 flag a track overrun only at brace and full draw. 188 of STR-02's rows were solved mid-draw on an arc the part does not have, an error of up to 5 N on the curve and 1.6 N on the hand peak. Their energy, peak and strain are unaffected. The CAD cam tracks go to the engine and drift under CORE-25 (held).
- **TRIG-14 auditor's guard idea:** a merge that changes a simulator under a submitted study should force a rerun. It is in TRIG-14's rework as one test.
- **STR-14 (cam proposal), parked after audit #4.** It clears the cords only at nominal string lengths. Held by the wrap-up.
- **VIS-07 (layer view), parked after audit #4.** The checks miss a part drawn 1 mm off. Held by the wrap-up.
- **Stowed height with slot play:** 23.228 mm against 23.0 in 3 of 9 cases. Proposal D (trim 0.328 mm off PlateSliderV3) is undecided.
- **Wrap-up:** about 40 tasks are held by `HOLD-WRAPUP`. BAL-13 (solver step near brace) and TRIG-19 (push convergence) carry a named risk.
- **Cobra R9:** the maker gives 24.05 J, so the aim needs 37 J stored, not 41.
- **Still yours:** G-01 limb hang test; G-02 Genmitsu hole plate; G-05 strip datasheet; orbit the 3D view once; PinPathsLocal is 1.000 mm past the master; RearPin_TravelLimit is 165.340 against 164.342.

## Done since you left

- **BAL-05** (06:21): bolt on the rail. With the walls as drawn the result is a range (tail ≤ 0.40 mm or thrown 2.2–8.9 mm, depending on where the slack string re-tensions); with the walls cut below the string the bolt stays down under both (`simulated` on `assumed` inputs). [report](reports/BAL-05.md)
- **BAL-11** (05:23): the losses the shot models lack. η 0.850 at 154 gr; they explain 5.8 % of the gap to the literature's 0.54 (`simulated` on `assumed` inputs). [report](reports/BAL-11.md)
- **TRIG-20** (04:54): latch corner rules R1/R3/R4 measured on the true features; R1 1.3453 mm against 1.0 (`simulated`). [report](reports/TRIG-20.md)
- **STR-15** (04:27): the draw curve on the real CAD cam grooves. The curve moves by ≤ 0.003 N, but today's build takes 628.6 N on the hooks at the rear stop (item 2). [report](reports/STR-15.md)
- **STR-13** (04:01): best build on the CAD's anchors. At 0.77 % the best is 15.89 J stored, 10.33 J at the bolt (η 0.65 `assumed`), 1.03 J short of 11 J. [report](reports/STR-13.md)
- **CORE-37** (03:30): the `bolt` entry in CAD_INPUTS; unblocked BAL-08. [report](reports/CORE-37.md)
- **BAL-08** (05:52): bolt designs at 154/250/~400 gr with a nock for the 3 mm groove; 16.5–18.9 J at the bolt on the 1.00 % build (`simulated`). [report](reports/BAL-08.md)
- **CAD-14** (06:50): both PlateSliderV3 hook plates now 7075-T6, +0.145 g on the assembly; volumes unchanged. SliderSpacer stays 6061-T6. The export pack still lists 6061 until CAD-07. [report](reports/CAD-14.md)
- **CAD-03** (02:14): MidPlateV2 relief reversed; spring support gap 0.607 mm; midarm centred. [report](reports/CAD-03.md)
- **STR-12** (01:45): hand peak 127.1 N at E 35 μ 0.2, against your 120 (`simulated`). [report](reports/STR-12.md)
- **CAD-13** (01:17): limb-root screw M3x8; cushion flat 29.66 mm². [report](reports/CAD-13.md)
- **CAD-12** (00:50): third latch read; nut–sear overlap 0.014 mm in the saved pose. [report](reports/CAD-12.md)
- **TRIG-12** (23:37) and **CORE-05** (23:13). Earlier tasks are in the decisions log.

## In progress

- **Winder: stopped (stop requested about 05:00), and silent since 06:43.** All seven loops stopped: STR at about 06:17, TRIG at 06:43. STR-16 and TRIG-14 stay `doing` with no loop running them, and they resume when Winder restarts.
- **TRIG:** TRIG-14 `doing` but stopped with Winder (tables being regenerated on the merged simulator). TRIG-23 follows it, now also tracing the new step dependence. TRIG-03 is parked for you (item 1).
- **STR:** STR-16 `doing` but stopped with Winder (plate FE for PlateSliderV3, now on 7075-T6 per CAD-14). STR-03 is next, then STR-08's rework.
- **BAL:** chain done up to BAL-04, which is ready but its loop on Winder is stopped.
- **CORE:** stopped. TRIG-22 is parked for you; the rest is held by the wrap-up.
- **CAD:** idle on MSI. CAD-04, CAD-08 and CAD-15 are held by the wrap-up; CAD-05, CAD-06 and CAD-07 wait on TRIG-10 or STR-03.
- **VIS:** stopped, and held by the wrap-up anyway.

## Problems

1. **Winder silent since 06:43** (health file 89 min old at 08:12; blocker event recorded at 07:33, not repeated). Its last file showed all seven loops stopped on the stop requested around 05:00 (STR at 06:17, TRIG at 06:43), and then the watchdog stopped writing: the PC is probably asleep or off, or the watchdog ended. To resume, wake Winder, delete `C:\PX2work\STOP` there and restart the watchdog. Until then BAL-04, STR-03, STR-16, TRIG-14 and TRIG-23 have no loop. I did not move them to MSI's CAD loop (their paths belong to other lanes).
2. **Both PCs are CPU-bound.** The full suite takes about 45 min, so there is one merge per pass. Nothing is queued for audit or merge now. Winder at 03:05: CPU 100 %, 16 python processes.
3. **On Winder, BAL could not stop an old rail_study run** (PID 30088, scratch output only): Stop-Process was refused by the permission system. It uses one core for about 30 min and then ends. I can't change Winder's settings from MSI.
4. **A simulator change can invalidate a submitted study without anyone noticing** (TRIG-12 → TRIG-14). Other branches that read the trigger pull may be affected.
5. **Merge order is not dependency-aware** (merge-audited takes the first audited task in board order; TRIG-20 sat ahead of BAL-11, so it merged first at 04:54 despite my 04:28 order). Handled on the board by dependencies and ordering; px2ops.py is not changed.
6. Five tasks failed audit three or more times tonight: TRIG-03, TRIG-14 and BAL-05, plus STR-14 and VIS-07, which the wrap-up holds. TRIG-03 has now reached a rule only you can move.
7. GUI requests: none open. gui-1796129982 and gui-1796129992 failed (outside the operator's remit) and are item 5.
8. Disk: 196 GB free on MSI, 357 GB on Winder (06:43). AUD-M2 is not alive and not on your roster, as expected.

## Decisions taken for you

- **TRIG-23 also traces the step dependence** found by TRIG-14 (request SUP-1796188280), as a line on the existing task.
- **TRIG-23 boarded outside the wrap-up hold** and put ahead of TRIG-10: the release must give a correct pull at the settled pivot. It is reversible: drop the dependency.
- **STR-08 now waits for STR-03,** so the build pick runs before a rework that is not on your lists (the loop would otherwise take rework first).
- **TRIG-03:** left parked. All four ways out change the nut, its brief or its lubrication.
- **BAL-05:** unparked to a narrow rework instead of being split; the walls-drawn result will be shown as a range.
- **TRIG-22:** sent back to work without touching any test; the test question is yours (item 4).
- **TRIG-14:** the route (b) pick is suspended until the tables are regenerated.
- From earlier, still in force: the board freeze; merge timeout 3600 s on MSI.
- No threshold, check or test was changed, and no lane was told to change one. The roster is untouched.

## Usage

- No session has failed on a usage limit. No lane is paused by me.
- Winder's loops are stopping because a stop was requested there, not because of a limit.
- Auditors: AUD-M idle. AUD-W and AUD-W2 are stopped. Nothing waits for audit.
- Requests this tick: none.
