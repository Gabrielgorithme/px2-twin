# PX2 — 2026-12-02 08:35
Your 08:30 decisions are applied: TRIG-03, STR-14 and TRIG-22 are back in rework on the options you picked, CAD-16 (dowel material and bore fits, read-only) is on the idle CAD loop, and MSI alone runs SUP, CAD, AUD-M and TRIG (TRIG-14 running). Hard stop 2026-12-05 20:00.

Full history: `ops/decisions/SUP.md`.

## Needs you

1. **Trigger chain (TRIG-03 → TRIG-21 → TRIG-09 → TRIG-10 → CAD-05 → CAD-07): nothing waits on you.**
   - **TRIG-03 in rework on your option (a):** a bonded length of at least 4.611 mm plus a margin (A7n has 4.471), and a geometric hold-down that holds the insert with the bond lost over the whole dowel travel, to s 1.345 (your O1).
     - The bore does not move. The length comes from R11 and/or the outline, and the lane must give R11's old and new values and say what R11 protected.
     - Oil on the nut is rejected. It runs on TRIG after TRIG-14 and TRIG-23.
   - **TRIG-14** is being regenerated on MSI with 2 workers (`audit_out/trig14r5`). Winder's 478-run output from rework 4 stays on Winder's disk.
   - **TRIG-23** runs next. It fixes the pull arm (9.0831 mm used, 8.083 true at z 17) and traces the solver-step drift (break angle moves up to 0.0039°).
   - **R8 fails at μ 0.15 on every route under both pull models** (route b 36.20 N, route c 39.23 N, against 30 at 517 N; `simulated`). The route pick waits for TRIG-14's new tables.
2. **Build (STR-14 → STR-03 → CAD-06, then STR-04). Your call is made, but the STR lane is not running.**
   - STR-14 is in rework on the STR-14.4 close-out only:
     - F1: eye-to-post clearance over a stated string-length and creep band;
     - F2: a mutation test;
     - O1: lug bending, about 48 MPa;
     - O2: solid-core boss.
   - STR-03 now depends on STR-14. It picks the build on the optimised cam at 0.77 %, with the frozen cam as the comparison row.
   - Frozen-cam reference at 0.77 %: 15.89 J stored, 10.33 J at the bolt (η 0.65 `assumed`), 1.03 J short of the 11 J floor.
   - STR-15: today's build puts 628.6 N on the hooks at the rear stop (E 35), above the 600 N overload. STR-03 must carry this.
   - **STR runs only when the compute lane cycles to it after TRIG.** At today's pace that is far off, so this chain is the one most at risk before the 12-05 stop.
3. **Ballistics: BAL-04 (after-shot loads) is ready but has no loop until the cycle reaches BAL.** It has to carry the string peak of 1151 N per half after a B154 shot, against the 600 N overload (`simulated`).
4. **TRIG-22 (rear pin) is in rework on your option (a).**
   - Your authorisation of the test edit is quoted in the report. It runs when the cycle reaches CORE.
   - Pin fix: A3 (Ø5) if the four slotted plates take a 6.2 slot, else A6. CAD-16 reads this now.
   - Ø3 as-built: 524–1104 MPa at 517 N and 626–1318 MPa at the rear stop, against 500 (`simulated` loads, limit `assumed`).
5. **Your CAD edits, at the very end before the final export:**
   - MirrorA.Cam: in MirrorComponent1 step 2, untick "create opposite hand" for the fasteners and the 6x25 dowel, then repair Concentric1, 2, 4, 5, 6 and 7. CAD-06 leaves this to you.
   - Midarm stow relief: 4.0°, ≥ 2.47 mm (CAD-15).

## Later

- **Sequencing (the roster is yours; I have not changed it):** with one compute lane cycling TRIG → STR → BAL → CORE, the whole TRIG queue runs first (TRIG-14, TRIG-23, TRIG-03 rework, then TRIG-21/09/10). STR-14, STR-03, STR-16, BAL-04 and TRIG-22 all wait behind it. If the build chain matters as much as the trigger, consider letting STR take a turn after TRIG-14.
- **Stall guard (yours, 08:30):** I recommend an early stop if any task fails 2 more audits or 12 h pass with no merge.
  - Last merge: CAD-14 at 06:50, so the 12 h runs out at 18:50 today.
  - Failed audits so far: STR-14 4, TRIG-14 3 or more, TRIG-03 several, STR-08 1.
- **CORE-38 boarded:** bolt CAD_INPUTS fold-in and a fingerprint for the string path metrics (request SUP-1796171618). It runs after TRIG-22 on CORE.
- **STR-08 (limb root, rework):** waits for STR-03. CAD-08 (retainer crown R 100 → R 40) and CORE-24 (CAD root as a DesignSpec choice) stay held.
- **CAD-14 (merged):** SliderSpacer is still 6061-T6. STR-16 should say whether it carries the side load.
- **STR-15 noticed:** 188 of STR-02's rows were solved mid-draw on an arc the part does not have. That is up to 5 N on the curve and 1.6 N on the hand peak; energy, peak and strain are unaffected. CORE-25 is held.
- **STR-15:** the string runs over a sharp 90° notch edge on each PlateSliderV3 at 398–424 N. R1.5 is the minimum, a saddle of R ≥ 3 is preferred. This is on CAD-06.
- **BAL-05:** with the BoltGuide walls cut below the string, the bolt stays down under both bounds. Cutting the walls is your CAD call.
- **BAL-11:** η 0.850 at 154 gr against the literature's 0.54. The missing losses explain 5.8 % of the gap (`simulated` on `assumed` inputs).
- **VIS-07 (layer view):** parked after audit #4 and held by the wrap-up. Your 08:30 message does not release it.
- **Stowed height with slot play:** 23.228 mm against 23.0 in 3 of 9 cases. Proposal D (trim 0.328 mm) is undecided.
- **Cobra R9:** the maker gives 24.05 J, so the aim needs 37 J stored, not 41.
- **Still yours:**
  - G-01 limb hang test, G-02 Genmitsu hole plate, G-05 strip datasheet;
  - orbit the 3D view once;
  - PinPathsLocal is 1.000 mm past the master;
  - RearPin_TravelLimit is 165.340 against 164.342.

## Done since you left

- No merge since CAD-14 at 06:50.
- Tonight's merges: CAD-14 06:50, BAL-05 06:21, BAL-08 05:52, BAL-11 05:23, TRIG-20 04:54, STR-15 04:27, STR-13 04:01, CORE-37 03:30, CAD-03 02:14, STR-12 01:45, CAD-13 01:17, CAD-12 00:50. Reports are in `ops/reports/`.

## In progress

- **TRIG:** TRIG-14 running on MSI (2 workers). Queue: TRIG-23, TRIG-03 rework, then TRIG-21.
- **CAD:** CAD-16 (read-only dowel and bore-fit read) is ready for the idle loop. CAD-05 and CAD-06 wait on TRIG-10 and STR-03.
- **AUD-M:** idle; nothing waits for audit.
- **STR, BAL, CORE:** dormant until the cycle reaches them (your 08:20 order).
  - STR: STR-16 `doing`, STR-14 and STR-08 in rework.
  - BAL: BAL-04 ready.
  - CORE: TRIG-22 ready.
- **VIS:** off.

## Problems

1. **Throughput:** one compute lane, at most 2 Python workers. TRIG-14 has to regenerate from scratch because Winder's output stayed on Winder. Earlier tonight the full suite took about 45 min per merge.
2. **A simulator change can invalidate a submitted study without anyone noticing** (TRIG-12 → TRIG-14). TRIG-14's rework adds one test for this.
3. **Merge order is not dependency-aware.** I handle it through board dependencies.
4. **GUI requests:** none open. Two failed (they are item 5) and one is done.
5. **Disk:** 195.9 GB free on MSI. Winder is retired; on your order, I raise no blockers for it.

## Decisions taken for you

- **CAD-16 boarded** from your request CAD-1796174679. I added a check of the room for a 6.2 mm slot (A3).
- **CORE-38 boarded,** with a dependency on TRIG-22.
- **STR-03 now depends on STR-14,** as you sequenced it.
- **From earlier, still in force:** TRIG-23 runs ahead of TRIG-10 and also traces the step dependence; STR-08 waits for STR-03.
- **No rule changes from me:** no threshold or check was changed. The only test edit in play is TRIG-22's, which you authorised. The roster is untouched.

## Usage

- No session has failed on a usage limit, and I have paused no lane.
- The roster is your Phase 3 MSI-only set: SUP every 30 min, CAD, AUD-M, TRIG.
- Requests this tick: 2 from you, both applied.
