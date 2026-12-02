# PX2 — 2026-12-02 10:35
Run 1 is draining on your 08:51 order. TRIG-14 was submitted at 10:11 and waits for AUD-M, which is still auditing CAD-16. Once both are audited (and merged if they pass), nothing else can start in Run 1. Your 08:30 answers are recorded for Run 2.

Full history: `ops/decisions/SUP.md`.

## Needs you

1. **Trigger chain (TRIG-03 → TRIG-21 → TRIG-09 → TRIG-10 → CAD-05 → CAD-07): held for Run 2.**
   - TRIG-14 was submitted at 10:11. All 478 runs were redone on the merged simulator. The as-built latch does not hold. The sear tail fails on 6061 (163.8 MPa against 138; it passes on 7075 or with the tail 0.15 mm wider). Route (b) is still the pick. It waits for AUD-M and is behind HOLD-WRAPUP. If it fails audit, it stays in rework with its branch and audit note, and TRIG does not pick it up again.
   - TRIG-03 is held. Its rework note carries your option (a): bonded length ≥ 4.611 mm plus margin (A7n has 4.471), a geometric hold-down to s 1.345, the bore fixed, no oil. TRIG-23 (pull arm 9.0831 → 8.083 mm, step drift up to 0.0039°) is held too.
   - R8 fails at μ 0.15 on every route (route b 36.20 N, route c 39.23 N, against 30 N at 517 N, `simulated`). The route pick waits for TRIG-14.
2. **Build (STR-14 → STR-03 → CAD-06, then STR-04): held for Run 2.**
   - STR-14 keeps your close-out note: F1 clearance band, F2 mutation test, O1 lug about 48 MPa, O2 solid boss. The cam is unfrozen for STR-03 at 0.77 %.
   - Frozen-cam reference at 0.77 %: 15.89 J stored, 10.33 J at the bolt (η 0.65 `assumed`). That is 1.03 J under the 11 J floor.
   - STR-15: 628.6 N on the hooks at the rear stop, against the 600 N overload (`simulated`). STR-03 must carry this.
3. **BAL-04 (after-shot loads) is ready, but Run 1 has no loop for it.** It must carry the 1151 N per half string peak after a B154 shot, against 600 N (`simulated`).
4. **TRIG-22 (rear pin): held for Run 2 on your option (a)**, with the test edit you authorised.
   - CAD-16 data (request CORE-1796197871, left open for Run 2):
     - The dowels are generic SW "Alloy Steel" (yield 620 MPa `assumed`), with no grade or hardness.
     - The rear pin is a line-to-line Ø3.0 in the carriage and Ø3.1 in the midarm, with no tolerances anywhere.
     - A 6.2 slot fits all four slotted plates, with a 1.43 mm wall minimum at the MidPlateV2 rear-stop end.
     - A Ø5 bore leaves 1.00 mm in the PlateSliderV3 boss and 1.50 mm in the midarm eye, so A3 needs both grown.
   - Ø3 as-built: 524–1104 MPa at 517 N against 500 (`simulated` loads, limit `assumed`).
5. **Your CAD edits, at the very end:**
   - MirrorA.Cam: in MirrorComponent1 step 2, untick "create opposite hand" for the fasteners and the 6x25 dowel, then repair Concentric1, 2, 4, 5, 6 and 7.
   - Midarm stow relief: 4.0°, ≥ 2.47 mm (CAD-15).

## Later

- **Your note (08:37), recorded only:** a Ø4 or Ø5 rear pin means a slight redesign of the slotted plates and a new iglidur cushion for the new slot. I created no task and made no CAD edit.
- **Run 2 release:** remove HOLD-WRAPUP from the deps of TRIG-03, TRIG-14 (if it is in rework), TRIG-23, STR-14 and TRIG-22, then board CORE-1796197871.
- **CORE-38** (bolt CAD_INPUTS, string-path fingerprint) is boarded after TRIG-22.
- **STR-08** (limb root, rework #1) waits for STR-03. CAD-08 and CORE-24 are held.
- **STR-16** is `doing` with no loop. Its level-2 notch FE was not finished on Winder.
- **CAD-14 (merged):** SliderSpacer is still 6061-T6. STR-16 should say whether it carries the side load.
- **STR-15:** the string runs over a sharp 90° notch edge on PlateSliderV3 at 398–424 N. R1.5 is the minimum and a saddle of R ≥ 3 is preferred (CAD-06).
- **STR-15:** 188 of STR-02's rows were solved on an arc the part does not have, an error of up to 5 N on the curve. CORE-25 is held.
- **BAL-05:** cutting the BoltGuide walls below the string keeps the bolt down. That is your CAD call.
- **BAL-11:** η 0.850 at 154 gr against the literature's 0.54. The missing losses explain 5.8 % of the gap (`simulated`).
- **VIS-07 (layer view):** parked after 4 failed audits and held.
- **Stowed height:** 23.228 mm against 23.0 in 3 of 9 cases. Proposal D (trim 0.328 mm) is undecided.
- **Cobra R9:** the maker gives 24.05 J, so the aim is about 37 J stored, not 41.
- **Still yours:**
  - G-01 limb hang test, G-02 Genmitsu hole plate, G-05 strip datasheet;
  - orbit the 3D view once;
  - PinPathsLocal is 1.000 mm past the master;
  - RearPin_TravelLimit is 165.340 against 164.342.

## Done since you left

- No merge since CAD-14 at 06:50.
- Tonight's merges: CAD-14, BAL-05, BAL-08, BAL-11, TRIG-20, STR-15, STR-13, CORE-37, CAD-03, STR-12, CAD-13, CAD-12. The reports are in `ops/reports/`.

## In progress

- **AUD-M:** auditing CAD-16 (since 08:55, heartbeat 10:33). The auditor's own SolidWorks edge-sampling script ran for more than 66 min; SolidWorks is still answering. TRIG-14 is next in the queue.
- **TRIG:** TRIG-14 submitted at 10:11 (`audit_out/trig14r5`; the 14 MemoryError runs were redone on 1 worker, 0 errors). The TRIG loop was removed from the roster at 10:15 (drain).
- **CAD:** loop removed after CAD-16 (drain).
- **STR, BAL, CORE, VIS:** no loop. STR-16 `doing`, STR-08 rework, BAL-04 ready; all of them wait for Run 2.

## Problems

1. **MSI memory:** 15.8 GB RAM is too small for 2 TRIG-14 workers beside 3 other loops (77 MB arrays, 14 MemoryErrors at 09:41). Run 2 on MSI alone should cap heavy studies at 1 worker or run fewer loops.
2. **TRIG-14 was regenerated from scratch.** Winder's 478-run output from rework 4 stayed on Winder's disk.
3. **A simulator change can invalidate a submitted study without anyone noticing** (TRIG-12 → TRIG-14).
4. **Merge order is not dependency-aware.** I handle it through board dependencies.
5. **GUI requests:** none open.
6. **Disk:** 214 GB free on MSI. Winder is retired.

## Decisions taken for you

- **Drain:** HOLD-WRAPUP added to TRIG-14, STR-14 and TRIG-22. Holds stop lane picks only; audit and merge still run. No STOP file was created, and AUD-M and SUP keep running until both audits are done.
- **No threshold, check or test changed by me.** Roster untouched.

## Usage

- No session has failed on a usage limit, and I have paused no lane.
- MSI runs SUP and AUD-M only. CAD and TRIG were removed by the drain.
