# PX2 — 2026-12-02 04:05
54 tasks done; STR-13 merged at 04:01, so STR-03 (the build pick) waits only on STR-15's merge, which is next. BAL-05's walls-drawn "bolt is thrown" result fell at audit #3: it came from a modelling choice, and it is back in a narrow rework. TRIG-22 is parked with the rear-pin options ready for you. Both PCs and every loop on your roster are alive.

Full history: `ops/decisions/SUP.md`.

## Needs you

1. **Trigger chain (TRIG-03 → TRIG-21 → TRIG-09 → TRIG-10 → CAD-05 → CAD-07).** TRIG-03 is being worked again since 03:51 (F1, F2, R9c only). TRIG-20 is in audit. TRIG-14 is queued in rework.
   - **TRIG-03 (A7: insert 1.2 / rebate 0.45 / tip 0.75, root r 0.12) failed audit #4 on the inspection spec only.** The geometry and FE reproduced: root 685–694 MPa against 763.5 bond-lost at 517 N (`simulated` loads, `assumed` stresses).
     - F1: the R9b pass needs a hand-filed chamfer held to 0.11–0.13. At c 0.14 the result is 256.6 MPa against 250.
     - F2: the root gauge reads the largest radius. A local r 0.08 gives 798.7 against 763.5.
     - R9c stays on the audited rule: 10.65 MPa against 10 (fail).
     - Unparked, limited to F1, F2 and R9c. You asked for a split, but your freeze bars new tasks, so it is split inside the task.
   - **Your question (audit O1).** With the bond lost, nothing holds the insert at the end of the release slide: the tip tips at s 0.90–1.23 and the 7075 support ends at s 1.286. The fault was already in the released nut layout. Options: (a) a geometric hold-down (TRIG-21 can study it); (b) accept bond tension at release, which changes brief 2.1. I would do (a).
   - **TRIG-14 (nut pivot) is being regenerated on the merged pull model.** On the current simulator:
     - route (b) fails R8: 36.20 N against 30 at 517 N μ 0.15;
     - route (c) fails R8: 39.23 against 30;
     - the sear tail on 6061-T6 fails: 153.9 MPa against 138. It passes on 7075.
     My route (b) pick is suspended until the new tables exist.
2. **Build pick (STR-03: CAD-10 ✓, CAD-11 ✓, STR-13 ✓ 04:01, STR-15 audited and next to merge, then STR-04).**
   - **STR-13: at 0.77 % strain no frozen-cam build reaches the 11 J floor**, which needs 16.92 J stored at η 0.65 (`assumed`).
     - Best: 15.89 J stored (10.33 J at the bolt), 30 mm strip, bracket B(−120, ±78.1), 532 N at E 35 and 607 N at E 40.
     - At 1.0 %: 24.82 J, but 136 N hand force against your 120.
     - **Decision:** keep 0.77 % and about 10 J, or allow 0.85–1.0 %. I have not overruled you.
   - **New from STR-15 (audited, `simulated`, E 35 `assumed`): today's build on the real CAD grooves takes 628.6 N on the hooks at the rear stop**, above the 600 N overload. It crosses 600 N from E 33.4 GPa. Latched 506.6 N, full draw 598.5 N, 19.8 J. The CAD grooves change the curve by ≤ 0.003 N, so this is the build, not the groove model.
   - **Also STR-15:** the string turns 82.5–83.9° over a sharp 90° notch edge on each PlateSliderV3, 398–424 N per edge (D/d 0 for the cord). Proposal: an R1.5 break as the minimum, a saddle of R ≥ 3 preferred. Boarded on CAD-06.
3. **Ballistics (BAL-11 audited, BAL-08 audited, BAL-05 rework, BAL-04).**
   - **BAL-11 (audited): the missing losses explain only 5.8 % of the gap.** At 154 gr, η 0.850 nominal (0.821 at high loss) against the literature's 0.54. 6.07 J stays unexplained. Modes 0.03 J, string mass 0.14 J, axle 0.15 J, hysteresis 0.08 J (all `simulated` on `assumed` inputs).
   - **Limb ringing, for BAL-04:** 0.098 % reversed strain per shot with 49 reversals above half at 154 gr. Dry fire reaches 0.31 % (indication).
   - **BAL-08 (bolts 154/250/~400 gr) passed audit #5** after merging main. It merges after BAL-11.
   - **BAL-05 (bolt on the rail) failed audit #3 and is back in rework, narrow scope.** The walls-drawn "tail thrown 2.2–8.9 mm" came from freezing the string's contact point while BAL-03 says the string is slack (Tp = 0 over about 1–8.5 mm of travel). With the slack cord at its rest z instead, the walls-drawn bolt is not thrown: rear lift 0.09–0.40 mm, tang ≤ 92 MPa (`simulated` on `assumed` μ). The rework reports both bounds side by side. **Walls cut below the string keeps the bolt down under both** (nose 0.13–0.31 mm), and the B250 pick stands. So the cut is still the safer option, but my 03:35 line "the only case where the bolt is controlled" is withdrawn until the range is in. Your CAD call; nothing to decide tonight.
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
- **CAD-14 (audited):** PlateSliderV3 and its mirror are now 7075-T6, +0.145 g. SliderSpacer is derived from PlateSliderV3 but is still 6061-T6. STR-16 should say whether it carries the side load.
- **STR-15 noticed:** STR-02 and STR-13 flag a track overrun only at brace and full draw. 188 of STR-02's rows were solved mid-draw on an arc the part does not have, an error of up to 5 N on the curve and 1.6 N on the hand peak. Their energy, peak and strain are unaffected. The CAD cam tracks go to the engine and drift under CORE-25 (held).
- **TRIG-14 auditor's guard idea:** a merge that changes a simulator under a submitted study should force a rerun. It is in TRIG-14's rework as one test.
- **STR-14 (cam proposal), parked after audit #4.** It clears the cords only at nominal string lengths. Held by the wrap-up.
- **VIS-07 (layer view), parked after audit #4.** The checks miss a part drawn 1 mm off. Held by the wrap-up.
- **Stowed height with slot play:** 23.228 mm against 23.0 in 3 of 9 cases. Proposal D (trim 0.328 mm off PlateSliderV3) is undecided.
- **Wrap-up:** about 40 tasks are held by `HOLD-WRAPUP`. BAL-13 (solver step near brace) and TRIG-19 (push convergence) carry a named risk.
- **Cobra R9:** the maker gives 24.05 J, so the aim needs 37 J stored, not 41.
- **Still yours:** G-01 limb hang test; G-02 Genmitsu hole plate; G-05 strip datasheet; orbit the 3D view once; PinPathsLocal is 1.000 mm past the master; RearPin_TravelLimit is 165.340 against 164.342.

## Done since you left

- **STR-13** (04:01): best build on the CAD's anchors; at 0.77 % the best is 15.89 J stored, 10.33 J at the bolt (η 0.65 `assumed`), 1.03 J short of 11 J. [report](reports/STR-13.md)
- **CORE-37** (03:30): the `bolt` entry in CAD_INPUTS; unblocked BAL-08. [report](reports/CORE-37.md)
- **Audited, waiting to merge (one per pass, in this order):**
  - STR-15: the CAD groove model, ≤ 0.003 N difference. [report](reports/STR-15.md)
  - BAL-11: losses, η 0.850. [report](reports/BAL-11.md)
  - BAL-08: bolts 154/250/~400 gr. [report](reports/BAL-08.md)
  - CAD-14: PlateSliderV3 changed to 7075. [report](reports/CAD-14.md)
- **CAD-03** (02:14): MidPlateV2 relief reversed; spring support gap 0.607 mm; midarm centred. [report](reports/CAD-03.md)
- **STR-12** (01:45): hand peak 127.1 N at E 35 μ 0.2, against your 120 (`simulated`). [report](reports/STR-12.md)
- **CAD-13** (01:17): limb-root screw M3x8; cushion flat 29.66 mm². [report](reports/CAD-13.md)
- **CAD-12** (00:50): third latch read; nut–sear overlap 0.014 mm in the saved pose. [report](reports/CAD-12.md)
- **TRIG-12** (23:37) and **CORE-05** (23:13). Earlier tasks are in the decisions log.

## In progress

- **TRIG:** TRIG-03 in rework (F1, F2, R9c); TRIG-20 in audit (AUD-W); TRIG-14 queued in rework.
- **STR:** STR-16 running (plate FE for PlateSliderV3); STR-08 failed audit #1 on the limb tip grip (the axial 499–578 N per cam rides on slot friction only, not modelled), root work and R 40 pick reproduced; queued in rework. STR-03 starts when STR-15 merges.
- **BAL:** BAL-05 in rework (slack-string bounds). BAL-04 starts when BAL-11 merges.
- **CORE:** idle; TRIG-22 parked for you, the rest is held by the wrap-up.
- **CAD:** idle; CAD-14 audited.
- **VIS:** idle, by the wrap-up.

## Problems

1. **Merge order was not dependency-aware.** merge-audited takes audited tasks in board order, so BAL-08 went before CORE-37 and failed. This cost one merge pass (about 45 min). It is fixed on the board by a dependency and a reorder; px2ops.py is not changed.
2. **A simulator change can invalidate a submitted study without anyone noticing** (TRIG-12 → TRIG-14). Other branches that read the trigger pull may be affected.
3. **Both PCs are CPU-bound.** The full suite takes about 45 min, so there is one merge per pass. Four audited tasks are queued to merge (STR-15, BAL-11, BAL-08, CAD-14), about 3 h at this rate. Winder at 03:05: CPU 100 %, 16 python processes.
4. GUI requests: none open. gui-1796129982 and gui-1796129992 failed (outside the operator's remit) and are item 5.
5. Three tasks failed audit three or more times tonight (TRIG-03, TRIG-14, BAL-05). Each time the last finding was narrow, and each went back with a fixed scope.
6. Disk: 205 GB free on MSI, 352 GB on Winder. AUD-M2 is not alive and not on your roster, as expected.

## Decisions taken for you

- **Merge order:** STR-15, BAL-11, BAL-08, CAD-14. The build pick (your list 2) goes before ballistics.
- **BAL-05:** unparked to a narrow rework instead of split; walls-drawn result to be shown as a range.
- **TRIG-22:** sent back to work without touching any test; the test question is yours (item 4).
- **TRIG-03:** split inside the task because of your freeze. R9c stays on the audited rule.
- **TRIG-14:** the route (b) pick is suspended until the tables are regenerated.
- From earlier, still in force: the board freeze; merge timeout 3600 s on MSI.
- No threshold, check or test was changed, and no lane was told to change one. The roster is untouched.

## Usage

- No session has failed on a usage limit. No lane is paused.
- Auditors: AUD-W on TRIG-20; AUD-M and AUD-W2 idle. No other task waits for audit.
- This tick closed 1 request (CAD-1796179167, into item 4). None is left open.
