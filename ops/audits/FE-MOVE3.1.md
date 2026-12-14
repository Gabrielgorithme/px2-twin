# Audit FE-MOVE3 #1 — PASS-WITH-NOTES
Run 2, 2026-12-14T14:52:33+01:00, branch `run2/FE-MOVE3`.

I've finished checking the round-1 blocker against the new commits. It is fixed, and the verdict is pass with notes.

- **Limb modulus now stated and the design case checked.** The main branch's `run2/DESIGN_LOCK.md` (line 80, commit 1b243bf4) now sets the design case at E 37 GPa (Gabriel 12-14), replacing E40. The handoff's Result now leads with E37: 278.0 MPa, u 1.007, front slot rear end, sample 94 latch/close. It is recorded as a failing spot, report only, with no resize, and handed to PLATE-FIX. The E40 case (300.6 MPa, u 1.089, samples 92–96 exceed) and the twin's E35 case (263.0 MPa, u 0.953, labelled as the twin's timeline) are kept beside it. The old "Under u < 1" sentence is gone.
- **The numbers are in the files the handoff names.** In `docs/fe/fe_move/move3.json`, `cycle_E37` and `cycle_E40` hold sample 94 at 278.0 MPa / u 1.0071 (E37) and 300.5 MPa / u 1.0888 (E40). The CalculiX values are 278.0 / 300.6 MPa, and mu 0 gives u 1.0285 / 1.1119. Exceeding samples are [94, 95] at E37 and [92–96] at E40. All of it is labelled `simulated`.
- **Hand check.** Linear scaling of the converged peak: 263.0 × 37/35 = 278.0 MPa and × 40/35 = 300.6 MPa; u 0.953 × 37/35 = 1.007 and × 40/35 = 1.089. Holding the pose fixed and scaling the forces linearly is the same basis FE-COCK used for E40. The derived-share figure fits the stiffness split: 0.567 × 1.007 ≈ 0.571, which leaves a small contribution from the pivot load at that spot, as the handoff describes.
- **Nothing weakened.** The latest commits touch only `move3.json`, the new script `move3_e40.py` and the handoff. No test, threshold or check changed. Over the whole branch, nothing under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or `docs/established/` was touched. As instructed, I did not re-run the targeted tests.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "docs/fe/fe_move/move3_e40.py now also produces the E37 results (cycle_E37), so its name undersells it; consider a rename or a header line.",
    "In move3.json, cycle_E37.peak_E37_derived_share and cycle_E40.peak_E40_derived_share hold the full sample-94 record, bound share included, the same as the bound peak. That is correct because both peaks fall on the same sample, but a reader could take the bound u (1.007) for the derived one. The derived values sit under E37_derived_share / E40_derived_share.",
    "The colours in the twin show the E35 timeline; the handoff says so. The E37 design-case failing spot (u 1.007, inside the +2 % mesh uncertainty but over the u > 1 rule) goes to PLATE-FIX, as recorded."
  ],
  "summary": "Round-2 check of the round-1 blocker: the handoff now states the limb modulus, gives the E37 design case (DESIGN_LOCK 12-14, on main) and E40 as failing spots (u 1.007 / 1.089, derived share 0.571 / 0.617), and drops the 'Under u < 1' sentence. All values match move3.json and a hand check of the 37/35 and 40/35 linear scaling; no test, threshold or protected file changed. PASS-WITH-NOTES."
}
```
