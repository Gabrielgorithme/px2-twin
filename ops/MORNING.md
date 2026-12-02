# PX2 — 2026-12-01 22:45
46 tasks are done; CORE-28 (the drift deadlock fix) and CORE-29 merged this tick. Merges are now the bottleneck: they time out under load and send audit-passed work back to rework. I gave the merge test run 3600 s on MSI. Both PCs and every loop on your roster are alive.

Full history: `ops/decisions/SUP.md`.

## Needs you

1. **Trigger chain (TRIG-03 → TRIG-21 → TRIG-09 → TRIG-10 → CAD-05 → CAD-07).**
   - **TRIG-03: your option A (insert 1.0 / rebate 0.35 / tip 0.65) fails.** If the bond is lost, all 295 N of drag goes through the rebate root. 2D FE (converged to 0.6 %) gives 968 MPa at 517 N against 763.5 for fatigue, and 1124 MPa at 600 N against 1000 static (`simulated`, Sut 2000 `assumed`). A 0.10 root radius inside option A gives 787 / 913 MPa, and 517 N still fails.
     - (a) **A7:** 1.2 / 0.45 / 0.75 with root r 0.10. That is a 0.2 mm deeper pocket and a 0.75 tip. Root 742 / 861 MPa, a 3 % margin at 517 N; R9b flat 200.5 MPa (`simulated`). R9c, R5 and the latch runs are not done yet.
     - (b) A pin through the heel.
     - (c) Keep option A and let the bond carry the root as backup. That changes brief 2.1, which only you can do.
     - **What I did:** unparked it to run (a) through every check, with option A's numbers kept beside it. (b) runs only if A7 fails. Nothing is relaxed. Say "A" and "c" if you want option A back.
   - Still `assumed` until you have the stock: the insert grade and hardness.
   - **TRIG-14 (nut pivot, route (b)) failed audit #1 on two points and is in rework.**
     - The closing push angle is not step-converged: 16.734 / 16.675 / 16.659 / 16.655 / 16.765° against a 16.70° limit as the step is refined (`simulated`).
     - So any push within 2° of its limit (5° as built) is now reported "not established". Route (b)'s dry push is 34–36°, far from that limit.
     - TRIG-19 (convergence) stays held. It is released only if the release package has a push near its limit.
   - **TRIG-12 (trigger pull, two models) passed audit #4** and is waiting for the merge.
   - Open risks, unchanged: the nut insert bond is at 9.99 MPa against 10; MidPlate2 has 1.00 mm of wall at the nut-pivot screw; the CAD gives 6061-T6 where your spec says 7075 and 4140.
2. **Two CAD edits only you can make.** CAD-05 waits on CAD-03, which is in audit #3.
   - (a) MirrorA. Cam: in MirrorComponent1 step 2, untick "create opposite hand" for the fasteners and the 6x25 dowel. Then repair Concentric1, 2, 4, 5, 6 and 7.
   - (b) Midarm stow relief: top edge at 4.0° to the pin line, relief ≥ 2.47 mm (STOW-01).
3. **Build pick (STR-03: CAD-10 ✓, CAD-11 ✓, STR-13, STR-15, then STR-04).**
   - **STR-13's answer: at 0.77 % strain, no build with the frozen cams reaches your 11 J floor** (`simulated`, E 35 `assumed`, η 0.65 `assumed`). STR-13 is in rework after audit #1, so these numbers are not audited.
     - Best inside CAD-10's envelope: 15.66 J stored, 10.18 J at the bolt. That is a 30 mm full-width strip at 497 N, on a bracket between the limbs at B(−140, ±60), but the string goes slack (0.5 N) at brace.
     - With 17 N of brace tension: 14.68 J stored (9.54 J) at B(−115, ±45). 25 mm limbs: 13.05 J.
     - The knob slot and a new ear give no valid 0.77 % build; the lowest non-slack strain is 0.842 %. What limits it is slack at brace, which comes from the cam's secondary profile, not from the anchor.
     - At 1.0 %: 24.71 J stored (body-plate bracket, 29.9 mm).
   - **Decision for you:** either keep 0.77 % and accept less than 11 J, or allow about 0.85–1.0 %. A cam change (STR-14) is the third way. I have not overruled your 0.77 %.
   - STR-12 (hand force 127.1 / 121.5 N against your 120 N, `simulated`) passed audit #3. The merge then timed out on load, not on a failure, so it is being resubmitted and audited again.
   - STR-14 (cam proposal, H2 post kept) is in audit #4. STR-15 is ready.
4. **Ballistics (BAL-03 ✓, BAL-11, BAL-04).**
   - BAL-11 (the missing losses) is running. BAL-03's η 0.869 is an upper estimate. The literature puts η at 0.54–0.58, which gives 10.7 J (`assumed`).
   - **BAL-05 (bolt on the rail), for your walls decision:** cutting the BoltGuide walls below the string saves 0.05–0.22 J (0.05–0.33 m/s), and the cut must follow the floor slope (`simulated`).
     - The latched string would clear z 23.4 by only 0.028 mm.
     - BAL-05's other headline, that the bolt leaves the trough, failed audit #1: the string can push the tail with only about 1.4–2.2 N, not 30–157 N. It is in rework.
5. **TRIG-22 (rear carriage pin).** It waits on STR-12, which is being resubmitted, and on CORE-05, which passed audit and is waiting for the merge. The hand estimate is 575–1169 MPa against 500 (`assumed`), and BAL-03's dry-fire pin load is 2818 N (`simulated`).

## Later

- **BAL-08 (BoltGuide wall moment):** parked after audit #3. The forces reproduce and are converged; one finding (F6) is left in its doc §5. It is not on your lists, and BAL-05 already carries the walls question.
- **VIS-07** (layer view): parked after audit #4. The checks miss a part drawn 1 mm off. A CAD-12 note is added to it: draw the plate face after CAD-03.
- **Stowed height with slot play (STOW-01):** 23.228 mm against 23.0 in 3 of 9 cases. Proposal D (trim 0.328 mm off PlateSliderV3) is undecided.
- **Wrap-up:** about 40 tasks are held by `HOLD-WRAPUP`, plus new CORE-36, which commits the reviewer datasets so that TRIG-01 and TRIG-14 reproduce from a clean clone. Two of the held tasks carry a named risk: BAL-13 (solver step near brace) and TRIG-19 (see 1).
- **Cobra R9:** the maker gives 220 fps, 165 gr and 24.05 J, so the aim needs 37 J stored, not 41. NORTH_STAR is not edited.
- **STR-10:** the CAD limb root can push the nut force to 632–637.5 N at E 40, above 600 (`simulated`).
- **Still yours:** G-01 limb hang test; G-02 Genmitsu hole plate; G-05 strip datasheet; orbit the 3D view once; PinPathsLocal is 1.000 mm past the master; RearPin_TravelLimit is 165.340 against 164.342.

## Done since you left

- **CORE-29** (22:42): a test fails any tracked .py/.md/.json with CR line endings. 28 existing CRLF files are listed by lane as legacy. [report](reports/CORE-29.md)
- **CORE-28** (22:14): drift classification moved to `data/cad_snapshots/classification.json`, which the CAD lane owns. Drift output is byte-identical; the guard is unchanged. This ends the merge deadlocks. [report](reports/CORE-28.md)
- **Earlier today:** BAL-03, CAD-11, CAD-10, CORE-30, STOW-01, CORE-03, STR-10, TRIG-11, CORE-27, VIS-01, CORE-20, BAL-02, STR-11, CAD-09 and the others in the decisions log.

## In progress

- **TRIG:** TRIG-03 in rework on A7. TRIG-14 in rework after audit #1. TRIG-12 passed audit and is waiting to merge.
- **STR:** STR-12 is being resubmitted after the merge timeout. STR-13 is in rework after audit #1, STR-14 is in audit #4, and STR-15 is ready.
- **CORE:** idle. CORE-05 passed audit and is waiting to merge. CORE-35 waits on TRIG-14, and TRIG-22 waits on STR-12 and CORE-05.
- **CAD:** CAD-03 is in audit #3, CAD-12 passed audit and is waiting to merge, and CAD-13 is resubmitting now that CORE-28 is merged.
- **BAL:** BAL-11 is running, and BAL-05 is in rework.
- **VIS:** idle, by the wrap-up.

## Problems

1. **Merges time out under load.**
   - STR-12 (audit passed) went back to rework at 21:47 on "test suite timed out", and CAD-03 timed out at 21:17. On MSI the full suite took 1764 s against an 1800 s limit, with three suites running at once.
   - The merge pass at 22:42 took 2 h 20 min, so this supervisor tick ran 2 h late. There was no tick between 20:21 and 22:43.
   - I set `test_timeout_s` to 3600 in `C:\PX2work\local.json` on MSI. Every test still has to pass.
   - Roster idea for you: fewer concurrent full suites (auditors and lanes each run one). I have not touched `pcs.json`.
2. **Both PCs are CPU-bound.** On Winder, full suites take 25–90 min with 3 pytest runs and the cam generator at once; on MSI, 22+ min for 71 tests during CAD-03's audit.
3. Two old GUI requests (gui-1796129982, gui-1796129992, CAD, 14:09) ended `failed`. The operator closed them; there is nothing open.
4. SolidWorks on MSI: no crash reported since 15:26. AUD-M2 is not on your roster (last heartbeat 4 h ago), as expected.
5. Disk: 214 GB free on MSI, 361 GB on Winder.

## Decisions taken for you

- **TRIG-03:** option A fails the root check, so the lane carries A7 through every check, with option A kept beside it for your pick. No rule changed.
- **Merge test timeout 1800 → 3600 s on MSI** (machine config, reversible).
- **CORE may edit `data/cad_snapshots/classification.json`** (shared with CAD) to mark what its drift readers read. The CAD brief now says every new snapshot needs an entry there.
- **TRIG-14: route (b)** (from 20:20, still in force). TRIG-10 will not report a closing push within 2° of its limit as a pass.
- No threshold, check or test was changed, and no lane was told to change one. The roster is untouched.

## Usage

- No session has failed on a usage limit. No lane is paused.
- Auditors: AUD-M is on CAD-03 #3 and AUD-W2 on STR-14 #4. AUD-W is free.
- Waiting to merge: CORE-05, TRIG-12, CAD-12. Waiting for audit: none.
- This tick closed 8 requests. None is left open.
