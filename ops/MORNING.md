# PX2 — 2026-12-02 02:20
52 tasks are done; CAD-03 merged at 02:14. Both trigger tasks on your chain bounced again: TRIG-03 (4th audit) on two inspection-spec points, TRIG-14 (3rd audit) because its tables went stale when TRIG-12 merged. Both are back in rework with a narrow direction, and nothing is relaxed. Both PCs and every loop on your roster are alive.

Full history: `ops/decisions/SUP.md`.

## Needs you

1. **Trigger chain (TRIG-03 → TRIG-21 → TRIG-09 → TRIG-10 → CAD-05 → CAD-07).** CAD-05 now waits only on TRIG-10.
   - **TRIG-03 (A7: insert 1.2 / rebate 0.45 / tip 0.75, root r 0.12) failed audit #4. The geometry and FE hold; the inspection spec does not.** The auditor reproduced everything: root 685–694 MPa against 763.5 bond-lost at 517 N; latch runs, R5 2.824 and R11 1.5586 unchanged (`simulated` loads, `assumed` stresses).
     - F1: the R9b pass needs a hand-filed 7075 chamfer held to 0.11–0.13 by eye. At c 0.14 the worst stack gives 256.6 MPa against 250. Hand-filed means ±0.05.
     - F2: the parallel-plus-feeler gauge reads the *largest* root radius across the width. A local r 0.08 gives 798.7 MPa against 763.5.
     - **I caught one more point.** R9c's bonded-length rule was changed without a log entry. On the audited rule it reads **10.65 MPa against 10 (fail)**; the new rule gives 9.88. Nut rules only tighten, so R9c stays on the audited rule. The lane fixes it by geometry or parks the definition for you.
     - **What I did:** you said to split it after a 4th failure, but your 01:42 freeze bars new tasks. Both failures are the build/inspection half, so I unparked it limited to F1, F2 and R9c; the geometry is not reopened.
   - **Your question, from audit O1:** with the bond lost, nothing holds the insert at the end of the release slide. The 7075 under the tip ends at s 1.286, and the dowel goes to 1.345. The insert tips from s 0.90–1.23, depending on μ (`simulated` FE and hand calc).
     - The problem was already there in the released nut layout; A7 did not cause it.
     - Options: (a) a geometric hold-down or extra support under the tip (TRIG-21 can study it); (b) accept the bond in tension at release, which changes brief 2.1. I would do (a).
     - Also: the tip face sits at 760–762 MPa against 763.5 at the minimum width 6.55 (0.2 % margin). It passes, with nothing to spare.
   - **TRIG-14 (nut pivot) failed audit #3.** It merged TRIG-12's new pull model, but its tables still hold the old numbers. On the current simulator (`simulated`):
     - Route (b) fails R8 at 517 N μ 0.15: **36.20 N against 30** (the table said 28.42), and 72.52 against 45 at 600 N μ 0.30.
     - Route (c) fails R8 too: 39.23 against 30.
     - Sear tail R9(d) on 6061-T6 (the CAD material) fails: 153.9 MPa at the hole mouth against 138. It passes on 7075-T6 (allowable 251.5).
     - **What I did:** unparked it to regenerate every table on the current simulator. My route (b) pick is suspended until then, and I will re-pick from the new table. It blocks the chain through CORE-35 → TRIG-02/05 → TRIG-09.
   - Still `assumed` until you have the stock: the insert grade and hardness (Sut 2000).
2. **Two CAD edits only you can make.**
   - (a) MirrorA. Cam: in MirrorComponent1 step 2, untick "create opposite hand" for the fasteners and the 6x25 dowel, then repair Concentric1, 2, 4, 5, 6 and 7.
   - (b) Midarm stow relief: top edge at 4.0° to the pin line, relief ≥ 2.47 mm (STOW-01 → CAD-15).
3. **Build pick (STR-03: CAD-10 ✓, CAD-11 ✓, STR-13 in audit #2, STR-15 running, then STR-04).**
   - **STR-13 (rework, not yet audited): at 0.77 % strain no frozen-cam build reaches the 11 J floor.** That floor needs 16.92 J stored at η 0.65 (`assumed`). Figures are `simulated`, E 35 `assumed`, with 5 N of brace tension:
     - Best: 15.89 J stored (10.33 J at the bolt). It uses a 30 mm strip on a bracket between the limbs at B(−120, ±78.1); peak 532 N at E 35, **607 N at E 40** (above 600).
     - Body-plate bracket B(−143.8, ±45.0): 15.41 J at 450 N.
     - 25 mm limbs: 13.18 J. Knob slot or new ear: no valid 0.77 % build.
     - **At 1.0 %: 24.82 J stored** (body-plate bracket B(−126.6, ±29.7), 30 mm), but the hand force is **136 N** against your 120 N.
   - **Decision for you:** keep 0.77 % and accept about 10 J at the bolt, or allow about 0.85–1.0 % (with the hand force above). The cam (STR-14, parked) is the third way. I have not overruled your 0.77 %.
   - STR-12 (merged): hand force at the grip 127.1 N at E 35 μ 0.2 against your 120 N (`simulated`). [report](reports/STR-12.md)
4. **Ballistics (BAL-03 ✓, BAL-11 in audit #3, BAL-04).**
   - BAL-03's η 0.869 is an upper estimate. The literature puts it at 0.54–0.58, which gives 10.7 J (`assumed`). BAL-11 adds the missing losses and is in audit.
   - **BAL-05 (walls): in rework after audit #2.**
     - Walls cut below the string (≤ 23.3) hold, and the bolt stays on the trough without the BoltSpring.
     - Walls as drawn: at μ_nock 0.2–0.3 the tail lifts 4.8–8.9 mm, above the 1.84 mm walls (auditor's run, `simulated`).
     - The case for cutting the walls stands. BAL-05 merges only with or after BAL-08 (running) and CORE-37 (in audit).
5. **TRIG-22 (rear carriage pin) is running in CORE.** The hand estimate is 575–1169 MPa against 500 (`assumed`); the dry-fire pin load is 2818 N (`simulated`).

## Later

- **CORE follow-up, not boarded (your freeze):** request SUP-1796171618. (1) Fold `bolt` into CAD_INPUTS after BAL-08 and BAL-05 merge. (2) Add a DATA_INPUTS fingerprint for `docs/strings/cad_string_path_metrics.json`. Say if you want it as a task.
- **TRIG-14 auditor's guard idea:** a merge of main that changes a simulator under a submitted study should force a rerun. Put into TRIG-14's rework as one test; not made a general rule.
- **STR-14 (cam proposal), parked after audit #4.** The moved post clears the cords only at nominal string lengths: 1 mm of length error or creep breaks the 1.0 mm minimum. Held by the wrap-up. Say if you want it back for item 3.
- **VIS-07 (layer view), parked after audit #4.** The checks miss a part drawn 1 mm off. Held by the wrap-up.
- **Stowed height with slot play (STOW-01):** 23.228 mm against 23.0 in 3 of 9 cases. Proposal D (trim 0.328 mm off PlateSliderV3) is undecided.
- **CAD-14 started:** PlateSliderV3 to 7075-T6 (rear-stop side load on the notch); CAD-03 was its only dependency.
- **Wrap-up:** about 40 tasks are held by `HOLD-WRAPUP`. Two carry a named risk: BAL-13 (solver step near brace) and TRIG-19 (push convergence).
- **Cobra R9:** the maker gives 220 fps, 165 gr and 24.05 J, so the aim needs 37 J stored, not 41. NORTH_STAR is not edited.
- **STR-10:** the CAD limb root can push the nut force to 632–637.5 N at E 40, above 600 (`simulated`).
- **Still yours:** G-01 limb hang test; G-02 Genmitsu hole plate; G-05 strip datasheet; orbit the 3D view once; PinPathsLocal is 1.000 mm past the master; RearPin_TravelLimit is 165.340 against 164.342.

## Done since you left

- **CAD-03** (02:14): MidPlateV2 rear relief reversed (inner face |y| 5.5); trigger spring support gap 0.383 → 0.607 mm; midarm centred (gap 0.7/0.7); HandleStock out of the BOM. Midarm stow clash handed to CAD-15. In SolidWorks interference was checked only at stow; at the other poses it was checked offline with mesh booleans. [report](reports/CAD-03.md)
- **STR-12** (01:45): carriage statics to the rear stop; hand peak 127.1 N at E 35 μ 0.2 (`simulated`). [report](reports/STR-12.md)
- **CAD-13** (01:17): limb-root screw reversed, M3x8; cushion flat 29.66 mm² (was 9.39). [report](reports/CAD-13.md)
- **CAD-12** (00:50): third latch read. Nut–sear overlap 0.014 mm in the saved pose; no nut stop or springs in the CAD; pivot screw tips have 0 mm of thread. [report](reports/CAD-12.md)
- **TRIG-12** (23:37): trigger pull, contact-constrained statics kept; energy residual ≤ 0.002 % (`simulated`). [report](reports/TRIG-12.md)
- **CORE-05** (23:13): validation registry and aggregation gate. [report](reports/CORE-05.md)
- **Earlier:** CORE-29, CORE-28, BAL-03, CAD-11, CAD-10, CORE-30, STOW-01, CORE-03, STR-10, TRIG-11 and the others in the decisions log.

## In progress

- **TRIG:** TRIG-20 running. TRIG-03 and TRIG-14 are queued in rework (Fable, automatic after failed audits).
- **STR:** STR-15 running. STR-13 is in audit #2 (AUD-W2).
- **CORE:** TRIG-22 running. CORE-37 is in audit (AUD-M).
- **CAD:** CAD-14 running (SolidWorks).
- **BAL:** BAL-08 running. BAL-11 is in audit (AUD-W). BAL-05 is in rework, queued.
- **VIS:** idle, by the wrap-up.

## Problems

1. **Merging a simulator change invalidated a submitted study without anyone noticing.** TRIG-12's merge silently moved TRIG-14's R8 and R9(d) results from pass to fail. Its tests stayed green. Other branches that read `latched_N_*` or `peak_trigger_pull_N` may be in the same state.
2. **Both PCs are CPU-bound.** The full suite takes about 43 min on Winder. Merges now go one per tick.
3. SolidWorks on MSI: no crash since 15:26. CAD-14 is using it now.
4. GUI requests: none open. gui-1796129982 and gui-1796129992 ended `failed` (outside the operator's remit); they are your item 2.
5. Disk: 203 GB free on MSI, 344 GB on Winder. AUD-M2 is not alive and not on your roster, as expected.

## Decisions taken for you

- **TRIG-03:** the split you asked for is done inside the task, because of your freeze. R9c is kept on the audited bonded-length rule (tightening).
- **TRIG-14:** the route (b) pick is suspended until the tables are regenerated.
- From earlier and still in force: the board is frozen (your 01:42 request); merge timeout 3600 s on MSI; CORE may edit `classification.json`; CORE-37 is not held.
- No threshold, check or test was changed, and no lane was told to change one. The roster is untouched.

## Usage

- No session has failed on a usage limit. No lane is paused.
- Auditors: AUD-W2 on STR-13, AUD-W on BAL-11, AUD-M on CORE-37. Waiting for audit: none.
- This tick closed 1 request (STR-13's new numbers, now in item 3). None is left open.
