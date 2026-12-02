# PX2 — 2026-12-02 01:50
51 tasks are done; STR-12 merged at 01:45. CAD-03 passed audit #4 and merges at the next pass (now one merge per tick). TRIG-03 (A7) is in audit. BAL-05's audit #2 overturned its walls-as-drawn answer (item 4). The board is frozen at your 01:42 request. Both PCs and every loop on your roster are alive.

Full history: `ops/decisions/SUP.md`.

## Needs you

1. **Trigger chain (TRIG-03 → TRIG-21 → TRIG-09 → TRIG-10 → CAD-05 → CAD-07).**
   - **TRIG-03: your option A (insert 1.0 / rebate 0.35 / tip 0.65) fails.** If the bond is lost, all 295 N of drag goes through the rebate root. 2D FE (converged to 0.6 %) gives 968 MPa at 517 N against 763.5 for fatigue, and 1124 MPa at 600 N against 1000 static (`simulated`, Sut 2000 `assumed`). A 0.10 root radius inside option A gives 787 / 913 MPa, and 517 N still fails.
     - (a) **A7:** 1.2 / 0.45 / 0.75 with root r 0.10. That is a 0.2 mm deeper pocket and a 0.75 tip. Root 742 / 861 MPa, a 3 % margin at 517 N; R9b flat 200.5 MPa (`simulated`). R9c, R5 and the latch runs are not done yet.
     - (b) A pin through the heel.
     - (c) Keep option A and let the bond carry the root as backup. That changes brief 2.1, which only you can do.
     - **What I did:** unparked it to run (a) through every check, with option A's numbers kept beside it. (b) runs only if A7 fails. Nothing is relaxed. Say "A" and "c" if you want option A back.
   - Still `assumed` until you have the stock: the insert grade and hardness.
   - **TRIG-03 (A7) resubmitted at 01:08 and is in audit (AUD-W2).**
   - **TRIG-14 (nut pivot, route (b)) passed audit #2 at 23:16, then bounced at merge on the CRLF line-ending test (its new `docs/trigger_v3/nut_pivot_*` files). Line endings only; TRIG is fixing it now.** From audit #1:
     - The closing push angle is not step-converged: 16.734 / 16.675 / 16.659 / 16.655 / 16.765° against a 16.70° limit as the step is refined (`simulated`).
     - So any push within 2° of its limit (5° as built) is now reported "not established". Route (b)'s dry push is 34–36°, far from that limit.
     - TRIG-19 (convergence) stays held. It is released only if the release package has a push near its limit.
   - **TRIG-12 (trigger pull, two models) is merged.**
   - CAD-12 (merged) read the saved CAD pose: nut and sear overlap by 0.014 mm (0.00098 mm²); the sear–trigger gap is 0.042 mm; there is no nut stop and no spring in the CAD; the nut-pivot screw tips end flush with the only tapped plate, 0 mm of thread engaged (read from CAD).
   - Open risks, unchanged: the nut insert bond is at 9.99 MPa against 10; MidPlate2 has 1.00 mm of wall at the nut-pivot screw; the CAD gives 6061-T6 where your spec says 7075 and 4140.
2. **Two CAD edits only you can make.** CAD-05 waits on CAD-03, which passed audit #4 at 01:30 (line endings fixed, no findings) and merges at the next merge pass.
   - (a) MirrorA. Cam: in MirrorComponent1 step 2, untick "create opposite hand" for the fasteners and the 6x25 dowel. Then repair Concentric1, 2, 4, 5, 6 and 7.
   - (b) Midarm stow relief: top edge at 4.0° to the pin line, relief ≥ 2.47 mm (STOW-01).
3. **Build pick (STR-03: CAD-10 ✓, CAD-11 ✓, STR-13, STR-15, then STR-04).**
   - **STR-13's answer: at 0.77 % strain, no build with the frozen cams reaches your 11 J floor** (`simulated`, E 35 `assumed`, η 0.65 `assumed`). STR-13 is in rework after audit #1, so these numbers are not audited.
     - Best inside CAD-10's envelope: 15.66 J stored, 10.18 J at the bolt. That is a 30 mm full-width strip at 497 N, on a bracket between the limbs at B(−140, ±60), but the string goes slack (0.5 N) at brace.
     - With 17 N of brace tension: 14.68 J stored (9.54 J) at B(−115, ±45). 25 mm limbs: 13.05 J.
     - The knob slot and a new ear give no valid 0.77 % build; the lowest non-slack strain is 0.842 %. What limits it is slack at brace, which comes from the cam's secondary profile, not from the anchor.
     - At 1.0 %: 24.71 J stored (body-plate bracket, 29.9 mm).
   - **Decision for you:** either keep 0.77 % and accept less than 11 J, or allow about 0.85–1.0 %. A cam change (STR-14) is the third way. I have not overruled your 0.77 %.
   - **STR-12 is merged:** hand force at the grip, whole draw, E 35 μ 0.2: 127.1 N (inner face 121.5) against your 120 N; 162.8 N at E 40 μ 0.3; 84.8 N at the rear stop (`simulated`, E and μ `assumed`). [report](reports/STR-12.md)
   - STR-13 is in rework. STR-15 is ready. STR-14 (cam proposal) is parked, see Later.
4. **Ballistics (BAL-03 ✓, BAL-11, BAL-04).**
   - BAL-11 (the missing losses) is running. BAL-03's η 0.869 is an upper estimate. The literature puts η at 0.54–0.58, which gives 10.7 J (`assumed`).
   - **BAL-05 (bolt on the rail), for your walls decision: audit #2 at 01:18 sent it back to rework** (`simulated`, μ `assumed`, not yet audited):
     - Walls cut below the string (cut at ≤ 23.3, following the floor slope): **holds**, confirmed by the auditor across the EA band (moves 0.01 mm). Saves 0.05–0.22 J; the bolt stays on the trough without the BoltSpring (rear lift ≤ 0.017 mm, nose 0.24–0.31 mm).
     - **Walls as drawn: the earlier "lifted 1.3–1.4 mm, stays between the walls" is wrong.** The code swapped the string's stiffness up and down. With the corrected law (auditor's run): μ_nock 0.02 lifts the tail 0.34–0.55 mm; **μ_nock 0.2–0.3 lifts it 4.8–8.9 mm, above the 1.84 mm walls**, and a B400 tang reaches 186 MPa static against 350 yield.
     - So the case for cutting the walls is stronger. The lane is reworking it now.
     - BAL-05 carries BAL-08's bolt code, so it merges only with or after BAL-08 (see Later) and CORE-37.
5. **TRIG-22 (rear carriage pin).** Its deps (STR-12, CORE-05) are merged; it starts in CORE after CORE-37. The hand estimate is 575–1169 MPa against 500 (`assumed`), and BAL-03's dry-fire pin load is 2818 N (`simulated`).

## Later

- **CORE follow-up, not boarded (your freeze):** CORE-37's request SUP-1796171618 asks for (1) folding the guarded `bolt` entry into CAD_INPUTS after BAL-08/BAL-05 merge, and (2) a DATA_INPUTS fingerprint, because `docs/strings/cad_string_path_metrics.json` moves bolt results without moving the validation flag. Now written in `docs/core/validation.md`. Say if you want it as a task.
- **BAL-08 (bolt design):** unparked to rework at 01:20 on your request SUP-1796167662, with the direction you gave (F6: forces, moments and hold-downs at EA 150/300/600 kN, no "never sees 600 N", keep Ø5). New **CORE-37** adds the `bolt` entry to the CAD_INPUTS registry that its test needs; CORE was idle.
- **STR-14 (cam proposal) parked after audit #4.** The moved primary post clears the cords only at the exact nominal string lengths: 1 mm of length error or about 1 mm of creep breaks the 1.0 mm minimum, and 1.5–3 mm puts the cord on the post (`simulated`). A second finding: the placement test does not catch a broken lobe check. The fix the audit asks for: hold the clearances over ±2 mm per string plus the creep the doc relies on, or state the string tolerance you would have to keep. It is not on your lists and STR-03 does not depend on it, so the wrap-up holds it. Say if you want it back as the cam route for the strain decision (item 3).
- **VIS-07** (layer view): parked after audit #4. The checks miss a part drawn 1 mm off. A CAD-12 note is added to it: draw the plate face after CAD-03.
- **Stowed height with slot play (STOW-01):** 23.228 mm against 23.0 in 3 of 9 cases. Proposal D (trim 0.328 mm off PlateSliderV3) is undecided.
- **Wrap-up:** about 40 tasks are held by `HOLD-WRAPUP`, plus new CORE-36, which commits the reviewer datasets so that TRIG-01 and TRIG-14 reproduce from a clean clone. Two of the held tasks carry a named risk: BAL-13 (solver step near brace) and TRIG-19 (see 1).
- **Cobra R9:** the maker gives 220 fps, 165 gr and 24.05 J, so the aim needs 37 J stored, not 41. NORTH_STAR is not edited.
- **STR-10:** the CAD limb root can push the nut force to 632–637.5 N at E 40, above 600 (`simulated`).
- **Still yours:** G-01 limb hang test; G-02 Genmitsu hole plate; G-05 strip datasheet; orbit the 3D view once; PinPathsLocal is 1.000 mm past the master; RearPin_TravelLimit is 165.340 against 164.342.

## Done since you left

- **STR-12** (01:45): carriage statics from brace to the rear stop on the hook plates; six new check rows; old outputs bit-identical on seven presets. Hand peak 127.1 N at E 35 μ 0.2 (`simulated`). [report](reports/STR-12.md)
- **CAD-13** (01:17): limb-root screw reversed, an M3x8 from the holder's outer face. The head seats on 6061 (16.2 mm²), the tip is 1.65–2.2 mm from the limb, and the cushion flat is 29.66 mm² (was 9.39). +0.847 g (`assumed`). [report](reports/CAD-13.md)
- **CAD-12** (00:50): third latch read, `2026-12-01_asbuilt_3.json`, 155/155 self-checks. Nut–sear overlap 0.014 mm in the saved pose; no nut stop and no springs in the CAD; pivot screw tips have 0 mm in the tapped plate. [report](reports/CAD-12.md)
- **TRIG-12** (23:37): trigger pull. The contact-constrained statics are kept; the energy residual is ≤ 0.002 % at μ 0–0.30 (`simulated`). [report](reports/TRIG-12.md)
- **CORE-05** (23:13): validation registry and aggregation gate (`data/validation.json`, `GET /api/validation`). carriage_statics and slider_beam show as unaudited. [report](reports/CORE-05.md)

- **CORE-29** (22:42): a test fails any tracked .py/.md/.json with CR line endings. 28 existing CRLF files are listed by lane as legacy. [report](reports/CORE-29.md)
- **CORE-28** (22:14): drift classification moved to `data/cad_snapshots/classification.json`, which the CAD lane owns. Drift output is byte-identical; the guard is unchanged. This ends the merge deadlocks. [report](reports/CORE-28.md)
- **Earlier today:** BAL-03, CAD-11, CAD-10, CORE-30, STOW-01, CORE-03, STR-10, TRIG-11, CORE-27, VIS-01, CORE-20, BAL-02, STR-11, CAD-09 and the others in the decisions log.

## In progress

- **TRIG:** TRIG-03 (A7) in audit #4 (AUD-W2, since 01:10). TRIG-14 is fixing CRLF line endings after its merge bounce.
- **STR:** STR-13 in rework after audit #1 (session since 00:08). STR-15 is ready; STR-14 is parked.
- **CORE:** CORE-37 (bolt registry entry) running; then TRIG-22. CORE-35 waits on TRIG-14.
- **CAD:** idle. CAD-03 audited, merges next pass.
- **BAL:** BAL-11 running; BAL-05 and BAL-08 in rework, queued behind it.
- **VIS:** idle, by the wrap-up.

## Problems

1. **Merges now go one per tick** (your 01:42 change to merge-audited), so CAD-03 waits one tick after STR-12. A merge test timeout now leaves the task audited instead of bouncing it.
2. **Merges bounced earlier on line endings as well as load.** TRIG-14 (audit passed) went back at 00:00 on CORE-29's CRLF test; CAD-03 went back at 00:23. No merge timed out since the 3600 s limit on MSI.
3. **Both PCs are CPU-bound.** The full suite takes about 43 min on Winder (STR-12 audit #4, 565 tests) with 13–15 python processes; auditors there run only package tests when several suites run at once. Roster idea for you, untouched: fewer concurrent full suites.
4. No supervisor tick ran between 22:45 and 01:17; the merge pass took the slot.
5. GUI requests: none open. gui-1796129982 and gui-1796129992 (CAD, 14:09) ended `failed` (outside the operator's remit); they are your item 2.
6. SolidWorks on MSI: no crash reported since 15:26. AUD-M2 is not on your roster, as expected.
7. Disk: 204 GB free on MSI, 359 GB on Winder.

## Decisions taken for you

- **Board frozen** (your 01:42 request): no task added this tick; CORE's follow-up request is in Later instead.
- **TRIG-03:** option A fails the root check, so the lane carries A7 through every check, with option A kept beside it for your pick. No rule changed.
- **Merge test timeout 1800 → 3600 s on MSI** (machine config, reversible).
- **CORE may edit `data/cad_snapshots/classification.json`** (shared with CAD).
- **TRIG-14: route (b)** (from 20:20, still in force).
- **CORE-37 is not held by the wrap-up:** it strictly blocks the merge of BAL-08, which you unparked.
- No threshold, check or test was changed, and no lane was told to change one. The roster is untouched.

## Usage

- No session has failed on a usage limit. No lane is paused.
- Auditors: AUD-W2 on TRIG-03; AUD-M and AUD-W idle.
- Waiting to merge: CAD-03. Waiting for audit: none queued.
- This tick closed 2 requests (your freeze, and CORE's follow-up, not boarded). None is left open.
