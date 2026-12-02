# PX2 — 2026-12-02 03:35
53 tasks done; CORE-37 merged at 03:30, so BAL-08 can now merge main and resubmit. Three more passed audit and wait to merge (STR-15, BAL-11, CAD-14). TRIG-22 found the rear carriage pin over its limit at 517 N, and the next step needs a test decision that only you can make. Both PCs and every loop on your roster are alive.

Full history: `ops/decisions/SUP.md`.

## Needs you

1. **Trigger chain (TRIG-03 → TRIG-21 → TRIG-09 → TRIG-10 → CAD-05 → CAD-07).** No change since 02:14. Both tasks are in rework, queued behind TRIG-20.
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
2. **Build pick (STR-03: CAD-10 ✓, CAD-11 ✓, STR-15 audited, STR-13 in audit #2, then STR-04).**
   - **STR-13: at 0.77 % strain no frozen-cam build reaches the 11 J floor**, which needs 16.92 J stored at η 0.65 (`assumed`).
     - Best: 15.89 J stored (10.33 J at the bolt), 30 mm strip, bracket B(−120, ±78.1), 532 N at E 35 and 607 N at E 40.
     - At 1.0 %: 24.82 J, but 136 N hand force against your 120.
     - **Decision:** keep 0.77 % and about 10 J, or allow 0.85–1.0 %. I have not overruled you.
   - **New from STR-15 (audited, `simulated`, E 35 `assumed`): today's build on the real CAD grooves takes 628.6 N on the hooks at the rear stop**, above the 600 N overload. It crosses 600 N from E 33.4 GPa. Latched 506.6 N, full draw 598.5 N, 19.8 J. The CAD grooves change the curve by ≤ 0.003 N, so this is the build, not the groove model.
   - **Also STR-15:** the string turns 82.5–83.9° over a sharp 90° notch edge on each PlateSliderV3, 398–424 N per edge (D/d 0 for the cord). Proposal: an R1.5 break as the minimum, a saddle of R ≥ 3 preferred. Boarded on CAD-06.
3. **Ballistics (BAL-11 audited, BAL-08 re-merge, BAL-05, BAL-04).**
   - **BAL-11 (audited): the missing losses explain only 5.8 % of the gap.** At 154 gr, η 0.850 nominal (0.821 at high loss) against the literature's 0.54. 6.07 J stays unexplained. Modes 0.03 J, string mass 0.14 J, axle 0.15 J, hysteresis 0.08 J (all `simulated` on `assumed` inputs).
   - **Limb ringing, for BAL-04:** 0.098 % reversed strain per shot with 49 reversals above half at 154 gr. Dry fire reaches 0.31 % (indication).
   - **BAL-08 (bolts 154/250/~400 gr) passed audit #4.** It bounced at merge on one registry test because CORE-37 was not on main. CORE-37 merged at 03:30; BAL-08 now only merges main and resubmits. Nothing in its results is reopened.
   - **BAL-05 (bolt on the rail) is in audit #3.** Revised walls-as-drawn result (`simulated` on `assumed` μ): the string presses on the tang face and pulls the tail up with μ_nock·F (24 N at μ 0.1, 44–50 N at 0.2). Tail lift 0.34–0.55 mm at μ_nock 0.02, 2.2–3.3 at 0.1, 4.8–6.9 at 0.2, 7.5–8.9 at 0.3; above the 1.84 mm walls from μ 0.1. The BoltSpring is over the bolt only for the first 7.5 mm, the tail peaks at 35–74 mm, so no spring setting helps. B400 tang 186 MPa static (373 at ×2 against 350 yield) at μ 0.3. **Walls cut below the string is the only case where the bolt stays controlled** (rear ≤ 0.017 mm, nose 0.24–0.31). I would cut the walls; it is your CAD call.
4. **TRIG-22: the rear carriage pin (Ø3 dowel) fails, and the fix needs a test decision.**
   - Numbers (`simulated` loads, 500 MPa limit `assumed`): frozen at the rear stop, 636 MPa with stiff supports and 1342 with loose ones; as-built 626 / 1318. **At 517 N full draw, already 524–1104.** Hook-path flank 31.36 MPa WARN against 30.
   - Adding these as scorecard rows makes two existing tests fail: the slider_beam all-PASS test and the golden FAIL set. Because the pin really fails, I may not authorise those test edits. Options:
     - (a) scope the slider_beam test to its three original rows and add the two pin FAILs to golden. This only adds strictness. The lane recommends it.
     - (b) the sim exports fields and core builds the rows (golden still gains two FAILs).
     - (c) fields only, no rows: the scorecard says nothing about a pin 2.6× over its limit.
     I would do (a).
   - **Meanwhile:** CORE does all the work that edits no test (bounds, closed-form check, convergence, stronger pin alternatives with numbers), then parks it again. Your answer then only switches the rows on.
   - The dowel material is not in any snapshot (fix list #12). Until it is read, it is carried as `assumed` bounds.
5. **Two CAD edits only you can make.** (a) MirrorA. Cam: untick "create opposite hand" for the fasteners and the 6x25 dowel in MirrorComponent1 step 2, then repair Concentric1, 2, 4, 5, 6 and 7. (b) Midarm stow relief: top edge at 4.0° to the pin line, relief ≥ 2.47 mm (CAD-15).

## Later

- **CORE follow-up, not boarded (your freeze):** request SUP-1796171618. (1) Fold `bolt` into CAD_INPUTS after BAL-08 and BAL-05 merge. (2) Add a DATA_INPUTS fingerprint for `docs/strings/cad_string_path_metrics.json`.
- **STR-08 (limb root, running) asks for two things, put on held tasks:** CAD-08 gets the retainer crown R 100 → R 40 and slot 5.21 +0.05/0 (as drawn the limb rides the R 1.0 blend from ~110 mm of draw at 317–329 MPa; R 40 keeps it at 49 MPa, `simulated`). CORE-24 gets the CAD root as a DesignSpec choice: 510.5–530.1 N and 0.972–1.010 % against the rigid clamp's 517.0 N / 1.000 % (E 35 `assumed`). Both are behind `HOLD-WRAPUP`.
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

- **CORE-37** (03:30): the `bolt` entry in CAD_INPUTS; unblocks BAL-08. [report](reports/CORE-37.md)
- **Audited, waiting to merge (one per pass, in this order):**
  - STR-15: the CAD groove model, ≤ 0.003 N difference. [report](reports/STR-15.md)
  - BAL-11: losses, η 0.850. [report](reports/BAL-11.md)
  - CAD-14: PlateSliderV3 changed to 7075. [report](reports/CAD-14.md)
- **CAD-03** (02:14): MidPlateV2 relief reversed; spring support gap 0.607 mm; midarm centred. [report](reports/CAD-03.md)
- **STR-12** (01:45): hand peak 127.1 N at E 35 μ 0.2, against your 120 (`simulated`). [report](reports/STR-12.md)
- **CAD-13** (01:17): limb-root screw M3x8; cushion flat 29.66 mm². [report](reports/CAD-13.md)
- **CAD-12** (00:50): third latch read; nut–sear overlap 0.014 mm in the saved pose. [report](reports/CAD-12.md)
- **TRIG-12** (23:37) and **CORE-05** (23:13). Earlier tasks are in the decisions log.

## In progress

- **TRIG:** TRIG-20 running; TRIG-03 and TRIG-14 queued in rework.
- **STR:** STR-08 running; STR-13 in audit #2 (AUD-W2).
- **BAL:** BAL-08 in rework (merge main, resubmit); BAL-05 in audit #3 (AUD-M).
- **CORE:** TRIG-22 back in rework, no test edits (item 4).
- **CAD:** idle; CAD-14 is audited.
- **VIS:** idle, by the wrap-up.

## Problems

1. **Merge order was not dependency-aware.** merge-audited takes audited tasks in board order, so BAL-08 went before CORE-37 and failed. This cost one merge pass (about 45 min). It is fixed on the board by a dependency and a reorder; px2ops.py is not changed.
2. **A simulator change can invalidate a submitted study without anyone noticing** (TRIG-12 → TRIG-14). Other branches that read the trigger pull may be affected.
3. **Both PCs are CPU-bound.** The full suite takes about 45 min, so there is one merge per pass. Four tasks are queued.
4. GUI requests: none open. gui-1796129982 and gui-1796129992 failed (outside the operator's remit) and are item 5.
5. Disk: 204 GB free on MSI, 345 GB on Winder. AUD-M2 is not alive and not on your roster, as expected.

## Decisions taken for you

- **Merge order:** CORE-37 (done 03:30), STR-15, BAL-11, CAD-14. BAL-08 depended on CORE-37.
- **TRIG-22:** sent back to work without touching any test; the test question is yours (item 4).
- **TRIG-03:** split inside the task because of your freeze. R9c stays on the audited rule.
- **TRIG-14:** the route (b) pick is suspended until the tables are regenerated.
- From earlier, still in force: the board freeze; merge timeout 3600 s on MSI.
- No threshold, check or test was changed, and no lane was told to change one. The roster is untouched.

## Usage

- No session has failed on a usage limit. No lane is paused.
- Auditors: AUD-W2 on STR-13, AUD-M on BAL-05, AUD-W idle. No task waits for audit.
- This tick closed 3 requests as lines on existing tasks (CAD-08, CORE-24) and item 3. None is left open.
