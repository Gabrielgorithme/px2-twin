# PX2 — 2026-12-01 11:10
29 tasks done (BAL-06 and CORE-19 merged this hour). Your corner-measure answer (A) is now task TRIG-20. CAD-11 found two real geometry gaps: the twin's cam groove is not the part's, and the string bears on a sharp hook edge. One new question for you: the nut catch-blade insert (TRIG-03). CAD-11 was deadlocked behind its own drift entry; new CORE-27 unblocks it. Both PCs alive, still slow.

The full night's history is in `ops/decisions/SUP.md`.

## Needs you

1. **NEW: TRIG-03 nut catch blade (G-06).** With 0.65 knife-blade inserts, B3 (outboard retention) cannot be closed in the current nut layout. A tip step needs h ≥ 0.274 for the flat and h ≤ 0.22 for the tip under release, so no h works. Bond alone, longest blade: 10.04 MPa at 600 N, μ 0.30 (limit 10), with no wall. Loads `simulated`, stresses `assumed` hand calcs.
   - A: hardened ground insert ≥ 1.0 thick, tip step 0.35, blade to s_in 2.88. Flat 174 MPa, tip 181 MPa as released. Departs from your brief §2.1 (knife blades).
   - B: change the nut and sear layout so a keyed 0.65 blade fits (s_in ≥ 3.55). Every TRIG-01 number changes.
   - C: nose roller. Needs a Ø4+ dowel, so a layout change, and it changes latch friction.
   - D: coupon test of the bonded blade.
   - **I would take A.** It is strong over minimal and keeps the converged layout. Details: `docs/trigger_v3/trig03_rework.md` on task/TRIG-03.
2. **The 65 % efficiency looks optimistic at 154 gr (BAL-06, merged, all `assumed` evidence).** The FF78000, the only published bow at PX2's 1.32 gr/lbf, implies 0.34–0.41. Kooi's model with PX2's masses gives 0.54–0.58. At the evidence mid (0.54) the bolt gets 10.7 J, under the 11 J floor. At about 230–260 gr the evidence gives 0.69–0.75, so your heavier bolt is what keeps PX2 inside the evidence. BAL-02's model (not audited) says 0.846 at 154 gr. BAL-03 must settle the factor of two term by term. Nothing to decide yet. A chronograph test would settle it.
3. **The Cobra R9 row in NORTH_STAR §3 does not match the maker (BAL-06).** The maker gives 220 fps, 165 gr, 24.05 J, not 240 fps, 155 gr, 27 J. On the maker's figures the aim needs 37 J stored, not 41 J. I have not edited your file. Correct it if you agree.
4. **Power at 0.77 % strain, unchanged.** STR-11 (not audited) on the build string at E 35: 506.6 N at the nut, 19.567 J above brace. Hooks at the rear stop are 591–620 N, over 600 N from E 35.5 (inner) or 33.9 (outer). The pick (STR-03) will exclude builds over 600 N at the rear stop.
5. **Latch rule R12 depends on the solver step.** TRIG-19 adds a step-independent evaluation. Replacing the old rule is your call once it is audited.
6. **Still yours:** G-01 limb hang test, G-02 Genmitsu hole plate, G-05 strip datasheet, the nock width and y (the CAD has no bolt; BAL-08 proposes one, labelled `assumed`), and orbiting the 3D view once on a real screen.

## Done since you left

- **BAL-06, evidence for the 65 %** (10:44). 28 published bows. Proposed bounds at 154 gr: 0.35 / 0.54 / 0.86. At 230–260 gr: 0.55 / 0.70 / 0.86. All `assumed`. [report](reports/BAL-06.md)
- **CORE-19** (11:02). Drift detector classifies CAD-09's raw export. That unblocks the CAD-09 merge. [report](reports/CORE-19.md)
- Earlier: TRIG-16, CORE-02, TRIG-18, STR-06, STR-02, BAL-07, STR-09, CORE-09, TRIG-01, BAL-01, CORE-11, CORE-04, CORE-08, CAD-02, STR-05, CORE-01, CAD-01, STR-01, CORE-07, DRY-01, CAD-00.

## In progress

- **TRIG:** TRIG-11 (exact latch contacts) is in audit on AUD-M. TRIG-12 (trigger pull, two models) is running. Next: **TRIG-20** applies your corner-measure answer A. It edits only how R1/R3/R4 are measured, not their limits. TRIG-03 is parked for you.
- **STR:** STR-10 is in audit on AUD-M2. STR-11 (the build's string on the CAD path) is running. **New STR-15:** the draw curve on the cam grooves the part really has, plus the bend radius the cord needs at the hook edge. The pick STR-03 now waits on it.
- **CORE:** CORE-20 (your limits) is in audit on AUD-W. CORE-23 (unblocks CAD-10) is running. CORE-03 is back in rework: the only finding is a line-ending rewrite. New tasks: CORE-27 (classify CAD-11's files, priority 1), CORE-25 and CORE-26, drift rows for CAD-11 and for the build string.
- **BAL:** BAL-02 is back in rework: tighten the closure's stated error band and fix one mixed-method step. The lane was idle behind it.
- **CAD:** CAD-10 waits on CORE-23 and CAD-11 waits on **CORE-27** (new, priority 1): both have finished content and only need the drift detector to classify their files. CAD-09 resubmits now that CORE-19 is merged.
- **VIS:** VIS-07 (2.5D trigger layers) is running. VIS-01 resubmits the same commit; its merge failed only on the missing networkx.

## Problems

1. **The twin's cam groove is not the part's (CAD-11).** The part leaves R6 at 132.079° onto a 23.046 mm straight and an R8 hub. The twin runs R6 to 61.9°. Any build that wraps past 132° at brace was computed on geometry that does not exist. STR-15 reruns those builds on the real groove. The cam itself is not changed.
2. **The string bears on a sharp edge.** Both PlateSliderV3 plates, at |y| 10.000: the string turns about 83° there at around 600 N. STR-15 gives the radius it needs. CAD-06 adds the edge break after the pick.
3. **Both PCs are slow.** A full test suite takes 10–38 min (normal 3–9). No tool has stopped answering. MSI health is 4 min old, Winder 7 min.
4. **Third drift-classification deadlock (CAD-11).** Every new CAD snapshot fails tests/test_drift.py until CORE adds one entry, and only CORE may edit drift.py. That cost CAD-09, CAD-10 and now CAD-11 a session each. The guard is right; the order of work is the problem. Disk is fine (209 / 354 GB).
5. **Two tasks failed audit three times (BAL-02, CORE-03).** In both cases the conclusion held and the findings were narrow. Both are back in rework with only those findings to fix.
6. Right tip clamps overlap the limbs by 0.09 mm (mirror plane y −0.05 vs 0). I listed it under your list-only rule for minor faults. It is not fixed.

## Decisions taken for you

- No threshold, check or test was changed, and no lane was told to change one. TRIG-20 changes how a latch check is measured, on your decision of 10:29, not mine.
- BAL-02: I prefer narrowing the closure's domain (ζ ≥ 0.05) to stating a wider error band. The lane chooses.
- The twin's cam is corrected to the CAD's grooves (STR-15). This does not change the cam.

## Usage

- No session has failed on the limit since 23:00 (MSI logs through 11:02).
- All loops run on Opus 5.5. No lane is paused. Four auditors: AUD-M on TRIG-11, AUD-M2 on STR-10, AUD-W on CORE-20; AUD-W2 idle.
