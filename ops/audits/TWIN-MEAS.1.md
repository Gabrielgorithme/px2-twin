# Audit TWIN-MEAS #1 — PASS-WITH-NOTES
Run 2, 2026-12-10T03:45:43+01:00, branch `run2/TWIN-MEAS`.

**Verdict: PASS-WITH-NOTES.** Nothing blocks: no wrong part, no wrong number and nothing unsafe in the mechanism.

- **Measured labels change no results.** The presets still give E as 35.0 GPa; only its label changed from assumed to measured. That label feeds only the `draw_brace_tension` note and the provenance tables. It does not feed any calibration item, so no check changes its validation level. The builder's before/after comparison shows 0 differences across about 618k values. The rework commit only moves `measured_inputs` into the answer's `build` block and adds its digest to the request key, so that comparison still holds.
- **Tests.** I ran `test_twin_meas` and `test_twin_api`, the test the rework fixes: all 20 pass.
- **My own check of the main number.** A 3-point bend at 260 N over the 410 mm span, with I = 239 mm⁴ and c = 2.5 mm, gives 279 MPa. At 35.5 GPa that is 0.785 % strain, which matches the bench doc's 279 MPa and 0.78 %. The string figure also checks: 6700 ft/lb comes to 0.2221 g/m per strand.
- **Read-only paths.** Nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` was changed.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "first_damage is labelled measured as DESIGN_LOCK 2 directs, but the 0.78 % strain is derived from the measured 260 N load (the bench doc says so). The record's 'measured' text states this; keep it visible in the tooltip.",
    "The rework commit (b94618e8) did not rerun the before/after comparison. It only moves a label block into build and adds its digest to the request key, so no number can change; old cached answers will be recomputed once because the key changed.",
    "Presets were regenerated with carriage.arc_centre_x_B: null (the TWIN-COCK schema default). The build overrides it, so there is no effect; it only shows in the preset diff.",
    "The first-damage margin (0.78 / 0.77 = 1.01) is recorded as Gabriel's decision of 12-09 ('keep 0.77'). This branch does not change it."
  ],
  "summary": "Checked the diff and the rework delta. E_provenance feeds only a note and the provenance tables, so every value is unchanged (builder: 0 of ~618k numbers differ). test_twin_meas and test_twin_api pass (20). Hand check: 260 N, span 410, I 239 gives 279 MPa and 0.785 % at 35.5 GPa, matching the bench doc. No read-only path touched: PASS-WITH-NOTES."
}
```
