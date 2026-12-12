# Audit SHOT-FLEX #1 — PASS-WITH-NOTES
Run 2, 2026-12-12T04:35:08+01:00, branch `run2/SHOT-FLEX`.

The branch passes with notes: no blockers. Every governing number reproduces, and only docs were added.

- **Scope:** the branch adds 6 files, all under `docs/` (study scripts, results, run log, handoff). Nothing changed under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or twin code.
- **Inputs are current:** `E_shot` 14.3936 J, latched x −183.135, EA 222.5 kN and dt 0.5 µs are identical in every `p2_sized` run_build cache, including the newest (12-11 21:56). The BAL-03 speeds 48.470 / 39.939 / 32.364 m/s match STR-MODEL's established figures. No shot-dynamics code has changed since 12-09, so the builder's choice to read the cached file (Decision 2) is sound.
- **Independent re-solve (154 gr, EA 222.5):**
  - All four losses: η 0.78346, 11.277 J, 47.541 m/s. This matches the handoff exactly.
  - At half the time step (0.25 µs) it gives the same η, so the governing number is converged.
  - Flex only: η 0.81325, modes 321 / 1016 / 2164 / 3866 Hz, as reported.
- **Mutation check:** with the n_F constraint removed, a 38 Hz rigid mode appears and η falls to 0.44. The constraint is therefore what keeps the flex loss small, and it rests on a first-order argument about the cam's moments.
- **Hand checks:** these all agree with the handoff.
  - Floor: η 11 / 14.394 = 0.7642 and 46.95 m/s at 9.979 g (154 gr).
  - 0.7835 × 14.394 = 11.28 J.
  - Single terms sum to −0.0315; together they cost −0.0309.
  - Assumed terms: central −0.045, worst −0.120. They are the same as `efficiency_gap` §3c minus its tip row, so nothing was invented.
  - Best estimate 0.739, which is 10.64 J and 46.17 m/s.
  - Chronograph band: at 45.5 m/s the shortfall is 0.67 J.
- **Builder's facts:** the numbers they want recorded match the files and are labelled correctly (simulated, assumed). No test or threshold was touched, and the floor check is not relaxed.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "The small flex loss (-0.0012) depends on the single constraint v_axle·n_F = 0, i.e. the first-order argument that the cam's moments balance. With the constraint removed, a 38 Hz mode takes eta to 0.44 (auditor mutation). The handoff should say plainly that the result holds only while the cam stays near its static angle, and that the assumed 'cam off its static angle' term (-0.005, worst -0.020) is what covers a breakdown of that argument.",
    "The best-estimate band '0.66-0.80 (9.6-11.4 J)' in the verdict does not say where its upper end comes from: 0.80 x 14.394 is 11.5 J, and the section 3 table tops out at the simulated 0.784. State how the upper bound is made, or use the table's own range.",
    "Section 3 takes flex + three losses (0.7840) as its 'simulated' column, while the verdict and Decision 3 take BAL-11 all four (0.7835) as central. The difference is 0.0005, well inside rounding, but quote one figure consistently."
  ],
  "summary": "Checked the diff (docs only, no protected paths), checked the cached inputs against every p2_sized run_build cache, re-solved 154 gr / EA 222.5 (all four losses 0.78346 / 11.277 J, identical at dt halved; flex modes 321 Hz, delta -0.00116) and did a constraint-removal mutation. Hand-checked the floor (0.7642, 46.95 m/s), the KE values, the term sums and the chronograph bands: all consistent, facts labelled correctly. PASS-WITH-NOTES."
}
```
