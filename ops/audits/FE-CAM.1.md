# Audit FE-CAM #1 — PASS-WITH-NOTES
Run 2, 2026-12-08T20:20:37+01:00, branch `run2/FE-CAM`.

**Verdict: PASS-WITH-NOTES.** All three blockers from last round are fixed at HEAD and none of the notes below would change a pass/fail.

**1. H1 boss root refinement.** Every linear baseline peak now sits at an element size of 0.031–0.042 mm, and the two-density change is 3.2 % or less (post-root run +3.2 %, all others 0.5 % or less). Updated H1 boss root values:

| Case | H1 root (MPa) | Margin |
|---|---|---|
| 154 gr E35 | 498.3 | 1.01 |
| 154 gr E40 (c) | 724.5 | 0.69 |
| Dry fire EA 300 | 1365.3 | 0.37 |

**2. Fix candidates.**
- The R0.55 fillet fix was re-run on a finer mesh. It converged at 507.7 MPa (change −0.37 %, element size 0.032 mm at the peak, peak at part (−5.84, 13.24, −0.02)), about 3.5 mm from the sharp z = 0 corner.
- It runs on the same loads and the same post mesh as the baseline (post-mesh size 0.055 mm). Its post root is 474.6 MPa against 465.2 in the baseline, so the post root is no longer artificially lowered.
- It is now reported as **failing** (margin 0.99), not as a pass.
- The dry-fire fix (fixB) and the three earlier R0.55 / R9.0 attempts are listed under `not_converged` with indicative values only.
- The test now requires, for every candidate not on that list, a converged result with a change of 5 % or less and an element size of 0.05 mm or less at the peak. When no fix passes, it requires the smallest change to be converged and still over 503 MPa.
- The old "fix A passes" assertions were replaced by checks on whichever outcome is committed. That was needed because the earlier pass claim was false, and no threshold was relaxed.

**3. Loads and bore support.**
- The bore is now a true frictionless radial pin: only the radial direction is fixed on the bore. A small anti-rotation patch sits 25 mm out and the axial lock is a single point.
- Shot and dry-fire torque is reacted by a spin-up (inertia) body force.
- The string torque matches the sims' Mp + Ms to within 1.8 % of Mp. At latched the strings give −92 N·mm against Mp = −5204 N·mm, so the dead-end arc is now included.
- Moment equilibrium closes to 0.051 % or better in every case, and the anti-rotation patch carries at most 1.3 % of Mp.

**Hand check.** Going from an R0.2 to an R0.55 fillet cuts the H1 root stress by a factor of 0.70. The usual fillet scaling, (0.2/0.55)^0.35 ≈ 0.70, gives the same, so the result is plausible. The recorded facts match `results.json`: 507.74 MPa, margin 0.991, ratio 0.7008, and 367.7 MPa at 154 gr E35 with p2_pick loads (503 / 367.7 = 1.37).

I did not re-run the tests or re-solve anything.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Recorded fact 'No boss/fillet change keeping the cam functions survives DRY-PAST (b) EA300' rests on one single-mesh candidate (fixB, indicative) plus the 0.70 R0.55 ratio; the conclusion holds by a wide margin (1365 MPa needs a 0.37 reduction) but it is an inference, worth wording as such.",
    "fixA_154_E40_h1r055_fine ran at 349 k nodes and 12.45 GB peak memory on Winder; fine for the remote box, but the coarser step tube in decision 11 is the right direction for fixC.",
    "Baseline shot_154gr_E40_c records applied_vs_target 2.15 % (Fz -53 N) while the fix run records 0.0 %; the 2.5 % test bound is respected and stresses are unaffected materially, just inconsistent applied-load bookkeeping between the two runs.",
    "fixA_154_E40_h1r055 keeps converged=True with h_at_peak 0.10 in its own record; it is correctly listed under not_converged and the test skips it, but a reader of the candidate record alone could misread it."
  ],
  "summary": "Checked the three round-1 blockers against results.json, run_fe_cam.py, cam_loads.py and test_fe_cam.py: full H1 arc refined (h at peak 0.031-0.042 mm, change 3.2 % or less), R0.55 fix converged 507.7 MPa on the baseline post mesh and loads and reported as failing (margin 0.99), fixB and the other unconverged candidates flagged, true frictionless pin with moment equilibrium 0.051 % or better, and the test enforces convergence; fillet ratio 0.70 hand-checked. PASS-WITH-NOTES."
}
```
