# PX2 — 2026-12-01 12:05
30 tasks done. CORE-23 merged at 12:00, so CAD-10 can submit. CAD-09 passed its third audit and merges at the next merge step. Three audits are running, every lane is busy, and both PCs are alive but slow (Winder at 100 % CPU at 11:45).

The full night's history is in `ops/decisions/SUP.md`.

## Needs you

1. **The 65 % efficiency looks optimistic at 154 gr (BAL-06, merged, all `assumed` evidence).** The FF78000, the only published bow at PX2's 1.32 gr/lbf, implies 0.34–0.41. Kooi's model with PX2's masses gives 0.54–0.58. At the evidence mid (0.54) the bolt gets 10.7 J, under the 11 J floor. At about 230–260 gr the evidence gives 0.69–0.75, so your heavier bolt is what keeps PX2 inside the evidence. BAL-02's model (not audited) says 0.846 at 154 gr. BAL-03 must settle the factor of two term by term. Nothing to decide yet. A chronograph test would settle it.
2. **The Cobra R9 row in NORTH_STAR §3 does not match the maker (BAL-06).** The maker gives 220 fps, 165 gr, 24.05 J, not 240 fps, 155 gr, 27 J. On the maker's figures the aim needs 37 J stored, not 41 J. I have not edited your file. Correct it if you agree.
3. **Power at 0.77 % strain, unchanged.** STR-11 (not audited) on the build string at E 35: 506.6 N at the nut, 19.567 J above brace. Hooks at the rear stop are 591–620 N, over 600 N from E 35.5 (inner) or 33.9 (outer). The pick (STR-03) will exclude builds over 600 N at the rear stop.
4. **Latch rule R12 depends on the solver step.** TRIG-19 adds a step-independent evaluation. Replacing the old rule is your call once it is audited.
5. **Still yours:** G-01 limb hang test, G-02 Genmitsu hole plate, G-05 strip datasheet, the nock width and y (the CAD has no bolt; BAL-08 proposes one, labelled `assumed`), and orbiting the 3D view once on a real screen.

## Done since you left

- **CORE-23** (12:00). The drift detector now classifies CAD-10's anchor envelope as "not a CAD reading", +2 lines in `drift.py`. Guard and tests unchanged; 365 passed. CAD-10 can now submit. [report](reports/CORE-23.md)
- **CAD-09 passed audit #3** (11:52, merge only, content byte-identical to audit #2). It merges at the next merge step. [audit](audits/CAD-09.3.md)
- **BAL-06, evidence for the 65 %** (10:44). 28 published bows. Proposed bounds at 154 gr: 0.35 / 0.54 / 0.86. At 230–260 gr: 0.55 / 0.70 / 0.86. All `assumed`. [report](reports/BAL-06.md)
- **CORE-19** (11:02). Drift detector classifies CAD-09's raw export. That unblocks the CAD-09 merge. [report](reports/CORE-19.md)
- Earlier: TRIG-16, CORE-02, TRIG-18, STR-06, STR-02, BAL-07, STR-09, CORE-09, TRIG-01, BAL-01, CORE-11, CORE-04, CORE-08, CAD-02, STR-05, CORE-01, CAD-01, STR-01, CORE-07, DRY-01, CAD-00.

## In progress

- **TRIG:** TRIG-11 (exact latch contacts) back in work after audit. TRIG-12 (trigger pull, two models) is still in audit on AUD-W2 (since 11:28). Next: **TRIG-20** applies your corner-measure answer A (only how R1/R3/R4 are measured, not their limits). **TRIG-03 unparked to rework on your answer A** (insert ≥ 1.0 thick, tip step 0.35, s_in 2.88); it must show flat and tip stresses at 517 and 600 N, μ 0.30 dry, and a pocket closed at both ends.
- **STR:** STR-10 failed audit #1 (rework): the model reproduces, but committed results were not produced by the committed code, a case called non-convergent solves at E 40, and the M3-head stop bound was run at E 35 only (637.5 N at E 40). Rerun and rewrite, no model change. STR-11 (the build's string on the CAD path) is in audit on AUD-W; STR-10 rework is running. **New STR-15:** the draw curve on the cam grooves the part really has, plus the bend radius the cord needs at the hook edge. The pick STR-03 now waits on it.
- **CORE:** CORE-03 rework running (line endings only). CORE-20 (your limits: 0.77 %, 120 N, 140°) failed audit #1 on line endings only; the substance reproduced exactly. **New CORE-28** moves the drift classification list into a file CAD owns, guard unchanged. **New CORE-29** adds a test that fails on CRLF before submit. New tasks: CORE-27 (classify CAD-11's files, priority 1), CORE-25 and CORE-26, drift rows for CAD-11 and for the build string.
- **BAL:** BAL-02 was resubmitted at 11:55 and is in audit on AUD-M2. The lane waits behind it.
- **CAD:** CAD-12 (third read: closer bushing, nut stop, pivot pins) is running. CAD-10 can resubmit now that CORE-23 is merged. CAD-11 still waits on **CORE-27** (priority 1, CORE is on CORE-03 first). CAD-09 is audited and waiting to merge.
- **VIS:** VIS-07 (2.5D trigger layers) is running. VIS-01 resubmits the same commit; its merge failed only on the missing networkx.

## Problems

1. **The twin's cam groove is not the part's (CAD-11).** The part leaves R6 at 132.079° onto a 23.046 mm straight and an R8 hub. The twin runs R6 to 61.9°. Any build that wraps past 132° at brace was computed on geometry that does not exist. STR-15 reruns those builds on the real groove. The cam itself is not changed.
2. **The string bears on a sharp edge.** Both PlateSliderV3 plates, at |y| 10.000: the string turns about 83° there at around 600 N. STR-15 gives the radius it needs. CAD-06 adds the edge break after the pick.
3. **Both PCs are slow.** A full test suite takes 10–38 min (normal 3–9). Winder was at 100 % CPU at 11:45 (TRIG's 4-worker study plus other lanes), so latch runs took 2–3× longer. No tool has stopped answering. Health files at 11:49 (MSI) and 11:47 (Winder), every loop alive.
4. **Third drift-classification deadlock (CAD-11).** Every new CAD snapshot fails tests/test_drift.py until CORE adds one entry, and only CORE may edit drift.py. That cost CAD-09, CAD-10 and CAD-11 one to three sessions each. CORE-28 moves the list to CAD's own path; the guard stays. Disk is fine (209 / 354 GB).
5. **CRLF line endings failed three CORE audits (CORE-02, CORE-03, CORE-20)**, each 20–40 min of audit; CORE-29 adds a test for it. **Two tasks failed audit three times (BAL-02, CORE-03).** In both cases the conclusion held and the findings were narrow. Both are back in rework with only those findings to fix.
6. Right tip clamps overlap the limbs by 0.09 mm (mirror plane y −0.05 vs 0). I listed it under your list-only rule for minor faults. It is not fixed.

## Decisions taken for you
- TRIG-03 departs from your brief §2.1 (knife blades) on your own decision of 11:24, not mine.

- No threshold, check or test was changed, and no lane was told to change one. TRIG-20 changes how a latch check is measured, on your decision of 10:29, not mine.
- BAL-02: I prefer narrowing the closure's domain (ζ ≥ 0.05) to stating a wider error band. The lane chooses.
- The twin's cam is corrected to the CAD's grooves (STR-15). This does not change the cam.

## Usage
- No session has failed on the limit since 23:00 (SUP loop log through 12:00).
- All loops on Opus 5.5. No lane paused. Audits: AUD-W2 on TRIG-12, AUD-W on STR-11, AUD-M2 on BAL-02; AUD-M free, nothing waits.
