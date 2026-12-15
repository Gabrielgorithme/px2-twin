# Audit BOW-CAD #1 — PASS-WITH-NOTES
Run 2, 2026-12-15T02:07:33+01:00, branch `run2/BOW-CAD`.

I found no blockers on `run2/BOW-CAD`; the verdict is PASS-WITH-NOTES. The new delta since `d9d133db` is two files: a classification entry for the snapshot record, and decision 14 in the handoff.

- **Delta:** the new line in `classification.json` agrees with `data/cad_snapshots/2026-12-14_BOW-CAD.json`: bearing 3.096 g, Tensioner 55.56 g, LimbClamp 12.573 g, POM spacers 0.873 g, tip 72.89 g per side outside the 55–70 g band. The JSON is valid. `tests/test_drift.py` and `tests/test_drift_classification.py` all pass (150 tests). No file under `run2/`, `CLAUDE.md`, `.gitattributes` or `ops/` changed anywhere on the branch.
- **Hand check of the main result:** I re-derived the 25 000-cycle fatigue limits from the project's 7075 model (Basquin σf′ 1466, b −0.143, ka 0.838, R = 0, Su ≈ 572):
  - The fully reversed amplitude comes out at 261.5 MPa.
  - The Goodman limit comes out at 358.9 MPa and the SWT limit at 369.8 MPa. Both match the handoff.
  - The margin is 358.9 / 189.4 = 1.90. The governing 189.4 MPa tension is in `docs/bow_cad/clamp_r05_fe.json` under key `2f7fbe0c0d5ed9e8`.
- **Rest of the branch:** the round-1 audit at `d9d133db` already covered it (FE numbers, convergence, bearing, Tensioner, backup zips). Its notes still apply and are carried below.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Second mesh is h0.10 vs h0.12 (1.2x ratio, not a halving); the +2.9 % change is under the 5 % line but a weaker convergence evidence than a true halving. Acceptable for a 1.90 margin.",
    "Pin-end edge-bearing penalty contact pressure 1.7-2.1 GPa exceeds the 1162 MPa shakedown limit every shot (accepted in FE-BOW at 2289 MPa); inspect the bore floor for a growing mark after the first shots.",
    "Tensioner CAD strip (+326 mm3 over DRY-FIX's FE outline) rests on a containment argument labelled assumed; the Next-steps re-solve on the CAD STEP is the right follow-up.",
    "cad_sync reference not updated (guard refuses for multi-task changes and the tip-mass band); coordinator needs to schedule the re-validation.",
    "Delta (decision 14): classification entry matches the snapshot file's masses and values; test_drift + test_drift_classification pass (150 tests)."
  ],
  "summary": "Verified the delta (classification entry vs snapshot JSON, drift tests run and passing, no protected path touched) and re-derived the 25k-cycle Goodman 358.9 / SWT 369.8 MPa limits and the 1.90 margin against the 189.4 MPa in clamp_r05_fe.json. Earlier full-branch checks stand; PASS-WITH-NOTES."
}
```
