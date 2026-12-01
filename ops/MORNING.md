# PX2 — 2026-12-01 20:20
44 tasks are done; CAD-10, CAD-11 and BAL-03 merged this tick, and CAD-13 bounced at merge on the known drift deadlock, which CORE-28 fixes. I picked trigger v3 route (b) for the nut pivot. Both PCs and every loop on your roster are alive.

Full history: `ops/decisions/SUP.md`.

## Needs you

1. **Trigger chain (TRIG-03 → TRIG-21 → TRIG-09 → TRIG-10 → CAD-05 → CAD-07).**
   - TRIG-03 is running rework 4 on your 17:22 answers: ground, pre-hardened insert, no heat treatment, option A 1.0 / 0.35 / 0.65. If it fails again, it gets split.
   - **Your input when you have the stock:** its grade and hardness. Until then they are `assumed`.
   - **Nut pivot (TRIG-14, in audit).** As built, the latch does not hold: hold angle +36.6° (self-opening), break 0°. The sear's chamfer vertex sits on the nut shelf, the trigger v1 pattern (`simulated`).
     - **I picked route (b):** v3 re-derived on the CAD NutV2 outline about the as-built bore at z 16.0.
     - Route (a) was the committed candidate. It is the forbidden mix: a new pivot with the simulator's nut.
     - Route (c) moves the bore to z 17. That leaves MidPlate2 a 0.06 mm wall and drops the dry closing push to 14–16°, against 34–36° for (b).
     - Cost of (b): R8 fails at 600 N with μ 0.15, at 31.05–32.38 N against 30 (`simulated`). TRIG-04 has to fix this by design; the 30 N line stays.
     - New CORE-35 writes the as-built and route (b) presets. TRIG-02, -04 and -05 now run on them.
   - Open risks (`simulated`):
     - The nut insert bond is at 9.99 MPa against 10 (A4, 6.4 mm wide); 6.6 mm gives 9.69.
     - MidPlate2 has only 1.00 mm of wall around the nut-pivot screw hole (R2.5 end arc). CAD-05 must grow it (e.g. R3.5 gives 2.0 mm) or say why it cannot.
     - The CAD gives NutV2, the sear and the triggers 6061-T6. Your spec is 7075 for the nut and 4140 for the sear.
   - TRIG-12 is in rework 4, its one unpark.
2. **Two CAD edits only you can make.** CAD-05 waits on CAD-03, which is in audit #2.
   - (a) MirrorA. Cam: in MirrorComponent1 step 2, untick "create opposite hand" for the fasteners and the 6x25 dowel. Then repair Concentric1, 2, 4, 5, 6 and 7.
   - (b) Midarm stow relief: top edge at 4.0° to the pin line, relief ≥ 2.47 mm (STOW-01). CAD-15 is held by the wrap-up.
3. **Build pick (STR-03: CAD-10 ✓, CAD-11 ✓, STR-13, STR-15, then STR-04).**
   - CAD-10 and CAD-11 are merged.
   - STR-13 (best build inside CAD-10's envelope) is running. It searches your 0.77 % family first, slowly: about 2 solves/min on a loaded Winder.
   - STR-15 (draw curve on the real grooves) is ready. CAD-11 found that the twin's R6 runs to 61.9°, but the part's primary groove leaves R6 at 132.079° onto a 23.046 mm straight. The cable's R5 is seated only to 148.80°.
   - **Hand force:** 127.1 N outer and 121.5 N inner, string on the hooks, against your 120 N (`simulated`). STR-12 holds this result. It passed audit #3 and was not merged this tick; the next merge pass retries it.
   - **Cam proposal (STR-14):** failed audit #3 on one point. Both variants removed the H2 boss, which is the post for the **primary** string's end eye (CAD-02's own string read). I unparked it once, with that fix only; it runs after STR-13 and STR-15. Variant E reaches > 600 N at the rear stop at E 40.
   - Open question: is your 0.77 % at full draw (as I read it) or at the rear stop (0.82–0.83 % there)?
4. **Ballistics (BAL-03 ✓, BAL-11, BAL-04).**
   - BAL-03 (time-domain model) is merged. All values below are `simulated` upper estimates, with no limb modes, hysteresis or bore friction.
     - **154 gr:** 58.4 m/s, η 0.869, Tp 1114 N per half, pin 1951 N.
     - **Dry fire at brace:** Tp 1612 N, pin 2818 N, clamp 2036 N.
     - **400 gr at high cord stiffness:** a release snap loads the pin to 1173 N, twice fix-list #14's 590 N.
   - BAL-11 (the missing losses) is running. The literature puts η at 0.54–0.58, which gives 10.7 J, under your 11 J floor (`assumed`).
   - BAL-08 (BoltGuide walls) is in audit. My proposal stands: cut the walls below the string.
5. **TRIG-22 (rear carriage pin), now in CORE.** It waits on STR-12 and CORE-05, which have both passed audit and are not merged yet. CORE-35 runs before it because it sits on chain (1). The hand estimate is 575–1169 MPa against 500 (`assumed`). Add to that BAL-03's dry-fire pin load of 2818 N (`simulated`).

## Later

- **Stowed height with slot play (STOW-01):** 23.228 mm against 23.0 in 3 of 9 cases. Proposal D (trim 0.328 mm off PlateSliderV3) is not decided; its jaw strength is not checked.
- **VIS-07** (layer view): parked after audit #4. The view is right; the checks miss a part drawn 1 mm off. To resume, unpark it to rework (checks only).
- **Wrap-up:** about 40 tasks are held by `HOLD-WRAPUP`. Two carry a named risk:
  - BAL-13: BAL-03's peaks move with the solver step near brace.
  - TRIG-19: latch rule R12 depends on the solver step.
- **Cobra R9:** the maker gives 220 fps, 165 gr and 24.05 J, so the aim needs 37 J stored, not 41. NORTH_STAR is not edited.
- **STR-10:** the CAD limb root can push the nut force at E 40 to 632–637.5 N, above 600 (`simulated`).
- **Still yours:**
  - G-01 limb hang test, G-02 Genmitsu hole plate, G-05 strip datasheet.
  - Orbit the 3D view once.
  - PinPathsLocal is 1.000 mm past the master.
  - RearPin_TravelLimit is 165.340 against 164.342.

## Done since you left

- **BAL-03** (19:49): time-domain shot model; 154 gr at 58.4 m/s, η 0.869 upper estimate (`simulated`). [report](reports/BAL-03.md)
- **CAD-11** (19:20): read of the groove ends and the hook edge.
  - Primary guided length 108.264 mm against the twin's 71.083.
  - Seated cord centre C(−2.656, 18.669).
  - [report](reports/CAD-11.md)
- **CAD-10** (18:59): cable-anchor envelope; new post point at B(−170.5, ±31.0). [report](reports/CAD-10.md)
- **Earlier today:** CORE-30, STOW-01, CORE-03, STR-10, TRIG-11, CORE-27, VIS-01, CORE-20, BAL-02, STR-11, CAD-09 and the others in the decisions log.

## In progress

- **TRIG:**
  - TRIG-03 is running (rework 4).
  - TRIG-14 is waiting for audit.
  - TRIG-12 is in rework.
  - TRIG-20 is ready.
- **STR:**
  - STR-13 is running.
  - STR-12 has passed audit and is waiting to merge.
  - STR-15 is ready; STR-14 is in rework.
- **CORE:**
  - CORE-28 (drift classification moved to a CAD-owned file) is running.
  - CORE-29 is in audit. CORE-05 has passed audit and is waiting to merge.
  - Then CORE-35, then TRIG-22.
- **CAD:**
  - CAD-12 is waiting for audit, and CAD-03 is in audit #2.
  - CAD-13 passed audit, then bounced at merge on the drift test. It now waits on CORE-28 and only has to merge main and resubmit.
- **BAL:** BAL-11 is running, and BAL-08 is waiting for audit.
- **VIS:** idle, by the wrap-up.

## Problems

1. **Drift-classification deadlock, sixth time (CAD-13).** It passed audit and failed at merge because its snapshot is not classified in CORE's file. CORE-28, which is running, ends this kind of failure.
2. **Winder is CPU-bound.** About 40 python processes run at once. STR-13's solves are at about 2/min against 60/min this morning, and full suites take 35–40+ min.
3. **STR-12 and CORE-05 passed audit but were not merged this tick.** Their merge log does not say why; the next pass retries them.
4. **SolidWorks on MSI:** no crash since 15:26.
5. AUD-M2 is not on your roster, and its last heartbeat was 93 min ago, as expected.
6. Disk: 216 GB free on MSI, 361 GB on Winder.
7. GUI requests: none open.

## Decisions taken for you

- **TRIG-14: route (b)** (you delegated this). It is reversible: routes (a) and (c) stay as generator parameters on the branch. R8 at 600 N with μ 0.15 is left failing for TRIG-04 to fix by design.
- **CORE-35 added** (priority 1, ahead of TRIG-22). It writes the presets that TRIG-02, -04 and -05 need on chain (1).
- **STR-14 unparked once** after audit #3, with a narrow fix. The answer was already in CAD-02's snapshot.
- **CAD-13 now waits on CORE-28** instead of failing the merge again.
- No threshold, check or test was changed, and no lane was told to change one. The roster is untouched.

## Usage

- No session failure on a usage limit has been seen. No lane is paused, and the roster is untouched (it is yours).
- Auditors:
  - AUD-M is on CAD-03, AUD-W on CORE-29, and AUD-W2 is free after STR-14.
  - Three tasks wait for audit: TRIG-14, CAD-12 and BAL-08.
- This tick closed 5 requests. One is left open: SUP-1796150718, the CAD.md classification line, which waits for CORE-28's merge.
