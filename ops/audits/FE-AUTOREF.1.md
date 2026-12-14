# Audit FE-AUTOREF #1 — PASS-WITH-NOTES
Run 2, 2026-12-13T23:02:02+01:00, branch `run2/FE-AUTOREF`.

The round-1 blockers are fixed, and nothing in the newest changes would give a wrong number or an unsafe mechanism. Verdict: PASS-WITH-NOTES.

- **Sliver mask (blocker 2):** `_sliver_artifact` now masks a peak only when a flat element (quality below 0.1) is among the peak's own elements or within 2 local h. `test_adapt_sliver_artifact_rule` now includes the case that must not be masked: a well-shaped peak rising near a patch, with the flat element 0.64 mm away.
- **Edge 211 classification (blocker 1):** the 443.9 MPa spot is no longer called a sliver artifact. The "converged to 331.7 MPa" claim is withdrawn in the handoff, `docs/fe/CALCULIX.md` and `results.json`. The Winder rerun shows edge 211 falling at h_min (443.9 → 371.6 → 351.3 MPa), not rising. The new rule records it as `unresolved_at_h_min`, lists it under `not_converged` with its values, masks it (radius 0.74 mm, about 5 mm from the H1 root) and goes back to the H1 root. That fits the acceptance line "singular corners reported as not_converged".
- **Recorded facts, checked against `docs/fe/autoref/results.json`:**
  - Final key d53a10fee4cfaae6: 332.2 MPa at (−60.19, 71.25, 23.30), −1.03 % between h 0.109 and 0.055 mm.
  - −0.64 % against the hand run's 334.3 MPa, 0.50 mm away on the same root. The adaptive mesh reads 332.07 MPa at the hand peak's own place.
  - 9 rounds, 294.8 s summed over the rounds, largest round 90 421 nodes, 1.67 GB, against the hand run's 190 279 nodes and 3.93 GB.
  - The round table matches the handoff's sequence.
- **Protected files:** nothing changed under `run2/`, `CLAUDE.md`, `.gitattributes` or `ops/`. No limit or existing test expectation was changed. I did not re-run the targeted tests; the orchestrator had already passed them on HEAD.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "results.json adaptive.total_s for FE-1212 is 108.1 s while the handoff/fact quote 295 s; 295 s is the sum of the per-round total_s (294.8 s, 79.9 s in ccx). Consider recording which one is 'total' so a later reader does not see a mismatch.",
    "The unresolved_at_h_min rule masks any peak still moving >3 % at h_min without a geometric sharp-edge check. It is registered in not_converged with its values, so it is visible, but a later user must not read 332.2 MPa as the trial-13 part maximum while edge 211 stays unrounded (in this model it reads 351 MPa or more); FE-1212 adding the real tool radius there settles it.",
    "The hand reference 334.3 MPa is a single mesh (convergence not checked); the -0.6 % agreement is against an unconverged reference, though the adaptive pair itself converged at -1.03 %."
  ],
  "summary": "Checked the round-1 blockers (sliver mask now needs a flat element at the peak, with a test for the near-patch case that must not be masked; edge 211 reclassified and the 331.7 claim withdrawn) and the new unresolved_at_h_min mask, and matched every recorded FE-1212 number (332.2 MPa, -0.64 %, 9 rounds, 294.8 s, 90 421 nodes, 1.67 GB, keys) against results.json. No protected file or test expectation touched: PASS-WITH-NOTES."
}
```
