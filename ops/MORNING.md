# PX2 — 2026-12-01 18:45
41 tasks are done; STOW-01 and CORE-30 merged at 18:08 and 18:33, and CAD-10 and CORE-05 have passed audit and merge next. Your 17:22, 17:24 and 18:20 orders are applied: TRIG-03 and TRIG-12 are back in rework, and TRIG-22 has moved to CORE. Both PCs and every loop are alive.

Full history: `ops/decisions/SUP.md`.

## Needs you

1. **Trigger chain (TRIG-03 → TRIG-21 → TRIG-09 → TRIG-10 → CAD-05 → CAD-07).**
   - TRIG-03 is in rework 4 on your answers: insert ground from already-hardened stock with no heat treatment, root checked as ground, reliefs in the 7075, microscope used only with a known-size reference in view. It stays in option A (1.0 / 0.35 / 0.65). If it fails again, it gets split as you asked.
   - **Your input when you have the stock:** its grade and hardness. Until then the spec labels them `assumed`.
   - Risks still open on this chain (all `simulated` loads):
     - The nut insert's bond is at 9.99 MPa against 10 on A4 at 6.4 mm wide, a 0.08 % margin. TRIG-09 must state the width it releases; 6.6 mm gives 9.69.
     - TRIG-21 (the bond peel check) has not started. The `assumed` Winkler bound is 37–57 MPa of tension, and your rule is no peel.
   - TRIG-12 is in rework 4 (audit TRIG-12.3: the N_st figures restated on the basis they were computed on, plus the 600 N μ 0.30 row). This is its one unpark. TRIG-14 is running.
2. **Two CAD edits only you can make.** CAD-03 is in rework after audit CAD-03.1, and CAD-05 waits on it.
   - (a) MirrorA. Cam: in MirrorComponent1 step 2, untick "create opposite hand" for the fasteners and the 6x25 dowel, then repair Concentric1, 2, 4, 5, 6 and 7.
   - (b) The midarm stow relief: the top-edge line at 4.0° to the pin line, relief ≥ 2.27 + 0.2 = 2.47 mm (STOW-01, merged). CAD-15, which would have tried it through the API, is held by the wrap-up.
3. **Build pick (STR-03: CAD-10, CAD-11, STR-13, STR-15, then STR-04).**
   - CAD-10 passed audit #4 and merges next. CAD-11 is in audit. Its corrections are on STR-15's board entry: R5 is seated only to 148.80°, the hook has two seats, and the SliderSpacer is at 2.728 mm, not 2.89.
   - **Hand force:** 127.1 N outer and 121.5 N inner at the ArmSpacer, against your 120 N, on the curve you actually cock on (as-built, E 35, μ 0.2, `simulated`). The twin's row still shows 114.04 N PASS because it reads the string bent at y 5.352. CORE-34, which adds the cocking-curve row, is held by the wrap-up.
   - **Power at 0.77 %:** the as-built preset is at 1.0004 % strain and 19.567 J stored (506.6 N, E 35, STR-11, `simulated`). The cam proposal STR-14 failed audit #2:
     - its new anchors were placed against a misread of the part and cut through existing Ø6.97 holes;
     - its 30 mm rows are 0.5 mm over your ~4.5 mm stack allowance without being labelled so.
     It is in rework.
   - Open question: I read 0.77 % as at full draw. At the rear stop the variants are at 0.82–0.83 %. Tell me if you meant the rear stop.
4. **Ballistics (BAL-03, BAL-11, BAL-04).**
   - BAL-03 (the time-domain model) is in rework 3, waiting on its suite. BAL-11 and BAL-04 follow.
   - **Efficiency:** the literature gives 0.54–0.58 at 154 gr, so 10.7 J at the bolt, under your 11 J floor (`assumed`). Both twin models give about 0.87 (`simulated`), but they share one bow model. BAL-11 adds the missing losses.
   - **BoltGuide walls, one proposal:** cut them below the string. As drawn, they lift the string from 0.99 mm of travel and leave a 0.35 mm gap under the BoltSpring hump. Audit BAL-08.2 corrects the nose-down moment over the guide to 199 / 208 / 291 N·mm (154 / 250 / 400 gr), not 107. Ø5 still comes out smallest. BAL-08 is in rework.
5. **TRIG-22, the rear carriage pin. Done as you ordered: released and moved to CORE.**
   - The auditor's hand estimate is 575–1169 MPa at the rear stop against 500 (`assumed`).
   - STR also found that slider_beam judges only one point of the path. Point by point, the flank reaches 34.94 MPa on the hook path against a 30 target (WARN; limit 60), and the dowel 214.4 MPa (`simulated`). TRIG-22 now covers both.
   - It starts when STR-12 (in audit) and CORE-05 (passed, merging) are on main.

## Later

- **Stowed height with slot play (STOW-01, merged, `simulated`):** the top reaches 23.228 mm against the 23.0 rule in 3 of 9 play cases (±0.05 mm play `assumed`). The crank margin is ≥ 1.040 frozen and ≥ 1.090 as-built.
  - Proposal D, not decided: trim 0.328 mm off PlateSliderV3's rear-top corner. The upper jaw's strength after the trim is not checked.
- **VIS-07, the layer view:** parked after audit #4. The view is right; the checks miss a part drawn 1 mm off position. To resume, unpark it to rework (checks only).
- **Wrap-up:** 41 tasks are held by `HOLD-WRAPUP` in their deps (TRIG-22 has been released). To release one, remove it from that task's deps or tell me.
  - Still held, with a named risk: BAL-13 (BAL-03's peaks near brace move +0.6–0.9 % with the solver step) and TRIG-19 (latch rule R12 depends on the solver step).
- **Cobra R9 row in NORTH_STAR §3:** the maker gives 220 fps, 165 gr and 24.05 J, so the aim needs 37 J stored, not 41. Your file is not edited.
- **STR-10:** the limb root as the CAD holds it can push the nut force at E 40 to 632–637.5 N, above the 600 N the latch is sized for (`simulated`).
- **Still yours:**
  - G-01 limb hang test, G-02 Genmitsu hole plate, G-05 strip datasheet.
  - Orbit the 3D view once on a real screen.
  - Two list-only CAD faults: PinPathsLocal is 1.000 mm past the master, and RearPin_TravelLimit is 165.340 against the stow 164.342.

## Done since you left

- **CORE-30** (18:33): CAD-12's and CAD-03's snapshots are classified in the drift detector, so neither is stuck any more. [report](reports/CORE-30.md)
- **STOW-01** (18:08): stow kinematics with the CAD's slot end caps as stops.
  - Stowed top 22.777–23.228 mm over ±0.05 play, 3 of 9 cases over 23.0.
  - Crank margin ≥ 1.040; midarm relief ≥ 2.47 mm.
  - [report](reports/STOW-01.md)
- **Passed audit, merging next:**
  - CAD-10: cable-anchor envelope; the new post point is B(−170.5, ±31.0).
  - CORE-05: validation registry and aggregation gate. The auditor saw a `server.py` conflict in a trial merge, so it may bounce once.
- **CORE-03** (17:16), **STR-10** (15:38), **TRIG-11** (14:43), **CORE-27**, **VIS-01**, **CORE-20**, **BAL-02**, **STR-11**, **CAD-09**, and the earlier ones listed in the decisions log.

## In progress

- **TRIG:**
  - TRIG-14 (nut pivot at the CAD bore) is running.
  - TRIG-03 and TRIG-12 are in rework, waiting for the lane.
  - TRIG-20 is ready.
  - Then TRIG-21, TRIG-02, TRIG-04, TRIG-05, TRIG-09, TRIG-07, TRIG-10.
- **STR:**
  - STR-14 (cam proposal, rework 2) is running.
  - STR-12 (carriage statics) is in audit #3; one more failure parks it.
  - STR-13 and STR-15 wait on CAD-10's merge and CAD-11's audit.
  - STR-08 now also waits on CAD-13, which changed the limb root: M3x8 from the holder face, and a 29.66 mm² cushion flat instead of 9.39.
- **CORE:**
  - CORE-29 (the CRLF test) is running.
  - Then CORE-28, now priority 1. It moves the drift classification into a file the CAD lane owns, and includes CAD-13's entries, so that this fifth "classify my snapshot" deadlock is the last.
  - Then TRIG-22.
- **BAL:** BAL-03 is in rework 3 (running), and BAL-08 is in rework. Then BAL-05, BAL-11, BAL-04.
- **CAD:**
  - CAD-13 (limb-root screw) is running, and CAD-11 is in audit.
  - CAD-03 is in rework.
  - CAD-12 is ready.
  - CAD-14 waits on CAD-03.
- **VIS:** idle, by the wrap-up.

## Problems

1. **The supervisor was silent from 17:21 to 18:34.** The merge step holds the loop and runs the full suite on MSI for every audited task (about 30 min each). Your 17:22 and 17:24 orders and 18:20 unpark waited about an hour for that reason.
   - Roster suggestion, yours to decide: run merge-audited in its own loop, or let the tick run before a long merge.
2. **Winder is CPU-bound.** There were 34 python processes at 18:04. Full suites take 25–37 min, and CORE-29's reached 16 % after 20 min.
   - From the next sessions on, lane.md now limits each lane to its own tests while working and one full suite before submit. It also requires an explicit worker count on every long run: ≤ 4 per lane on Winder, ≤ 2 on MSI.
3. **SolidWorks on MSI:** five crashes or hangs between 13:19 and 15:26, none since.
   - The narrow kill rule was added at 17:27.
   - CAD.md now tells the lane to kill by name only.
4. **Winder housekeeping, yours:** about 80 `px2v_*` / `px2aud_*` browser profiles in `%TEMP%`, and a uvicorn on port 8765 since 2026-11-30 21:18.
5. Disk: 200 GB free on MSI, 348 GB on Winder. GUI requests: none open (two failed and one done earlier).

## Decisions taken for you

- **TRIG-22 goes to CORE rather than BAL.** CORE goes idle after CORE-29 and CORE-28. BAL still has five tasks. slider_beam and docs/carriage now belong to CORE.
- **CORE-28 is raised to priority 1** and absorbs CAD-13's classification, instead of a sixth one-off CORE task.
- **STR-08 waits on CAD-13,** because CAD-13 changes exactly what bears on the limb root.
- Applied as you ordered:
  - TRIG-03's acceptance is rewritten to ground, pre-hardened inserts and your microscope.
  - TRIG-12 is unparked once.
  - The test and worker rules are in lane.md, and the kill rule is in CAD.md.
  - pcs.json is now yours alone: noted in supervisor.md, so later ticks will not touch it.
  - This report has at most 5 items under "Needs you".
- No threshold, check or test was changed, and no lane was told to change one.

## Usage

- No session failure on a usage limit has been seen in the events since 23:00. No lane is paused, and the roster is unchanged (it is now yours).
- Auditors: AUD-M is on CAD-11 and AUD-W2 on STR-12. AUD-M2 and AUD-W are idle. Nothing waits in needs_audit.
- This tick handled 11 requests.
