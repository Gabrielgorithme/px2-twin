# Audit FE-WTAIL #1 — PASS-WITH-NOTES
Run 2, 2026-12-10T08:48:55+01:00, branch `run2/FE-WTAIL`.

I'm passing FE-WTAIL with notes. I re-derived the RiserRight dry-fire peak, the margin and the mirror comparison from the cached solves, and all of them match the handoff.

- **RiserRight dry fire:** the cached solve `fe_cache/a5dae517d31dbcd2/result.json` gives a peak of 347.257 MPa at (-285.56, -24.38, 26.03). It converged, with a 0.05 % change between the last two passes, which matches the "+0.0 %" two-density claim.
- **Mirrored loads:** the applied force is (-3637.4, +1064.7, 0) N, which is RiserLeft's (-3637.4, -1064.7, 0) with the Y sign flipped. Forces balance to 1e-5 % against the 3790 N applied, and the two seat reactions are 2423 and 2454 N.
- **Hand check against Sy 503:** u = 347.26 / 503 = 0.690, so the margin is 1.45. The +4.1 % stiffness bound gives 361.5 MPa and a margin of 1.39. All match.
- **Mirror comparison, recomputed on my own:** I compared the new registered RiserRight field with the mirrored field on `main`, using the masks from both. I get 6,057 vertices compared, 7 of them more than 5 % off the peak, a p95 difference of 0.88 % of the peak and a maximum of 46.98 %. That is exactly what `right_vs_mirror.json` and the handoff say. The +0.17 % peak difference and the 0.064 mm gap also check out from the stored coordinates.
- **Recorded decisions:**
  - Registering the own solve rather than the mirror follows the rule FE-RISER2 froze, since the vertex rule fails.
  - Using a new cache key is justified: the old key had no result.
  - Neither choice changes a limit or a margin.
- **FE-MOVE2 rows:** frame 83 and the convergence rows on cached pair `f69554c6` are already filled in `docs/handoffs/FE-MOVE2.md` on `main`, so reporting them as done is correct.
- **Protected files:** nothing under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or `tests/` was changed, and no check was weakened.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "docs/fe/riser/results.json riser_RiserRightAsm_dry_fire_EA300_E40 carries \"mirror_of\": \"RiserLeft#1\" although it is an own solve (only the loads are mirrored); harmless metadata from riser_right_case, but could mislead a reader into thinking the field is mirrored.",
    "Registration edited the existing RiserRight dry-fire entry in manifest.d/FE-RISER2.json instead of adding manifest.d/FE-WTAIL.json; reasonable (avoids a duplicate entry for the same part/load case), the handoff says so.",
    "Field part_max rose 892 -> 1133 MPa at the bonded body-seat edge vertex (-306.08, -17.75); it is a masked support-model artefact like the left side's 892, not quoted. Worth a line in the spot table next to the left 892 row for symmetry.",
    "The '7 vertices' count is not stored in right_vs_mirror.json (only max/p95/n_above_half); I reproduced it independently (7 of 6057 over 5 % of the peak)."
  ],
  "summary": "Checked the cached solves a5dae517 / 508ec309 (peak 347.26 vs 346.66 MPa, converged 0.05 %, loads mirrored in Y, equilibrium 1e-5 %), hand-checked u 0.690 / margin 1.45 at Sy 503 and the E bound, and recomputed the field comparison myself (6057 vertices, 7 over 5 %, p95 0.88 %, max 46.98 %), matching every recorded fact. FE-MOVE2 rows are confirmed filled on main and no protected files were touched: PASS-WITH-NOTES."
}
```
