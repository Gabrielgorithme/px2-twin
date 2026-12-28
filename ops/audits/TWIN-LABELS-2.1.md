# Audit TWIN-LABELS-2 #1 — PASS-WITH-NOTES
Run 2, 2026-12-28T03:41:00+01:00, branch `run2/TWIN-LABELS-2`.

The work holds up: no live note still calls the measured limb modulus assumed, and no computed number changed.

- **Rebuild:** I rebuilt p2_sized from scratch on the branch and compared all 239,293 values with the build the shared cache held. Only the label texts, one worktree path and the run timings differ.
- **Page answers:** three freshly solved answers (190, 220 and 250 gr) no longer contain "limb E assumed". The limb stress fields served for p2_sized don't call the modulus assumed either.
- **Energy row:** I checked its numbers by hand:
  - The limbs hold 15.94 J at release and 1.05 J at rest, so 14.89 J is above rest.
  - My estimate of the string stretch is 2·Σ T²L/2EA, with 196 N over 230 mm, 563 N over 167 mm and EA 170 kN. Less the stretch already there at rest, that gives 0.355 J.
  - The total is 15.24 J, which matches the shot energy the note gives.
- **Not verified:** the page test `test_ranges.py` with its new assertions. My run hit a 560 s limit with no result while another test suite was running on the PC. That also put me over the 5-minute pytest allowance. I stopped the Edge browser my run had left open.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Run px2_twin/web/3d/test_ranges.py once on a quiet PC with warm p2_sized and p2_pick caches: its new energy-row assertions have never been seen passing. The builder's two runs and the auditor's one (560 s limit, PC loaded by another suite) all ended without a result. The numbers the note reads were checked directly in the solved page answers (rest 1.05 J, shot 15.24 J), but not the page click itself."},
    {"severity": "follow_up", "text": "At merge, credit this audit in data/validation.json for shot_energy (python -m px2_twin.core.validation record --task TWIN-LABELS-2 --commit <audited sha>). shot_energy/sim.py changed in text only, and the handoff expects tests/test_validation.py::test_real_shot_energy_mesh_edit_drops_the_flag to fail until then."},
    {"severity": "info", "text": "limb_E_label hard-codes the 12-09 bench-test wording for any build marked measured at exactly 35 GPa. A later calibration that also gives 35.0 would cite the 25 x 5 blank wrongly. The draw_force note already uses the same rule."}
  ],
  "summary": "Rebuilt p2_sized from scratch on the branch: 239,293 values compared with the shared cached build, only label texts, one worktree path and timings differ; three fresh page answers contain no 'limb E assumed'. Hand check: 15.94 - 1.05 = 14.89 J in the limbs plus about 0.35 J string stretch = 15.24 J, so the recorded fact holds. The page test timed out without a result (noted). Pass with notes."
}
```
