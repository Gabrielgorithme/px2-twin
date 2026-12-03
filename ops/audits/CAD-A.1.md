# Audit CAD-A #1 — PASS-WITH-NOTES
Run 2, 2026-12-03T15:25:09+01:00, branch `run2/CAD-A`.

I recommend merging CAD-A, but one number needs Gabriel's attention: with the R0.2 roots, the cam's primary post now yields a little at BAL-04's nominal dry fire. Verdict: PASS-WITH-NOTES.

**What I checked**
- **Stress numbers:** I re-ran `docs/cad/CAD-A/root_r02_checks.py` and it regenerated its JSON byte-identical. The root FE results are mesh-converged:
  - primary post 602.3 / 598.7 / 603.1 MPa per kN at h 0.3 / 0.2 / 0.15;
  - H1 boss 298.8 / 296.0 at h 0.3 / 0.2.
- **Hand checks:** 603.1 × 0.679 kN = 409.5 MPa at the 154 gr shot, a margin of 1.23 (1.07 at E 40). Narrowing the root from R0.25 to R0.2 raises the peak by 8–10 %, which fits stress-concentration scaling. These numbers are simulated from an assumed model, not measured.
- **CAD, opened read-only and not saved:**
  - LeftCam rebuilds with zero errors and is 7075-T6.
  - Volume is 5986.13 mm³ and mass 16.821 g at 2810 kg/m³.
  - Fillet_PostRoots is R0.2 on 2 edges.
  - The R4.0 post sits at (12.5805, 8.5594), the cable disc is R11, and the groove bottom is R9.5, running 140.75° to 344.86°.
  - The bearing bore is Ø10.
  - Sketch2, 3, 5 and 6 are fully defined with design-intent dimensions.
  - A. Cam has 19 mates and no errors.
- **Files:** the backup zip (13:31) is older than the LeftCam save (14:00). Nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed.
- **Load-pose finding:** recorded with numbers for CAD-A2, and the work split matches the coordinator's re-scope.

**Notes (none block)**
1. **Dry fire at nominal string stiffness (most important):** the post root reaches 517.7 MPa at EA 300 against 503 (margin 0.97). AS-SIZE had chosen its lug design so this case would pass (1.05), and its spec reserves "a part that cannot even take EA 300" for Gabriel. The queue line asks only for the shot and fatigue checks before drawing R0.2, then for the new limit to be stated, so this isn't a blocker. Gabriel should still see it clearly. The handoff's "Both roots pass" should say they pass the shot and 10⁵-shot fatigue checks, and the string-EA bench threshold is now 280 kN.
2. **H1 hole size:** it is Ø7.00 in the CAD (Sketch12 D1 = 7), not the Ø6.97 written in the acceptance and the documents. The builder didn't change it and it still meets the ≥ Ø6 fixture rule, so only the label is off.
3. **Unrecorded solver check:** the handoff says the AMG and Pardiso solvers agree at h 0.3 (298.82), but no output file records that comparison.
4. **PX2 assembly warnings:** two new warnings (LoadPrimaryString, LoadSecondaryString) because the string sketches still follow the old cam. PX2 wasn't saved, and CAD-A3 has to clear them.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "At R0.2 the primary post root yields at BAL-04's nominal dry fire (EA 300: 517.7 MPa vs 503, margin 0.97; was 1.05 at R0.25). The queue line authorises R0.2 on shots + 1e5 fatigue and asks only to state the new limit (280 / 210 kN at E 35 / E 40), so not blocking. AS-SIZE's spec makes 'cannot take EA 300' a Gabriel question: surface it to him with the string-EA bench test (threshold now 280 kN). Handoff 'Both roots pass' should read 'pass the shot and 1e5-shot rule'.",
    "H1 hole is Ø7.00 in CAD (Sketch12 D1 = 7 mm, unchanged by this branch), not Ø6.97 as the acceptance and docs label it; still meets the >= Ø6 fixture rule. Correct the label in established facts.",
    "Claim that AMG and Pardiso give 298.82 MPa/kN at h 0.3 for the H1 root is not recorded in cam_h1_fe_r02.json (only the AMG runs are); add the Pardiso h 0.3 run or drop the sentence.",
    "PX2 (Load) now shows two new rebuild warnings (LoadPrimaryString, LoadSecondaryString) that follow the old cam edges; PX2 was not saved. CAD-A3 must clear them."
  ],
  "summary": "Re-ran root_r02_checks.py (identical output), checked mesh convergence (603.1 / 296.0 MPa/kN, <1 % spread) and a hand margin at 154 gr; read LeftCam and A. Cam read-only in SolidWorks (0 errors, 7075-T6, 16.821 g, R0.2 roots, groove 140.75-344.86 deg, sketches fully defined, 19 mates clean); backup zip predates the edit. PASS-WITH-NOTES: the cam matches the pick; the post now yields slightly at nominal EA 300 dry fire, which Gabriel should see."
}
```
