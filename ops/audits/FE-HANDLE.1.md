# Audit FE-HANDLE #1 — PASS-WITH-NOTES
Run 2, 2026-12-09T06:05:37+01:00, branch `run2/FE-HANDLE`.

The branch holds up. I'm passing it with four notes, none of which would change a pass/fail, a margin by 5 % or more, or what gets built.

**What I checked:**
- **Protected files:** nothing under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or `tools/` changed. The only test change is the new `tests/test_fe_handle.py`, and it checks what the acceptance lines ask: equilibrium under 1 %, every quoted peak within 5 % between densities, field check ≤ 5 %, export-all idempotent.
- **Inputs:** the BOM row (`data/cad_exports/2026-12-07_p2/bom.csv`) gives 6061-T6 for both ArmSpacer and SliderBody_MidPlate2, so Sy 276 MPa is the right allowable. TRIG-FIX's handoff confirms each pivot pin is reamed through OutPlateV2, MidPlate2 and MidPlateV2, so the nominal thickness share of 1/3 holds and 0.5 per side is a real upper bound.
- **Latched pin forces:** I re-derived the signs in `latch_pin_forces`. Each one is the force a part puts on its pin, and the three add up to (517, 0) exactly.
- **Cocking load sign:** it is `-R_piv_vec × 0.5`, the same as FE-COCK (`fe_cock.py:215`).
- **Geometry:** the STEP bore centres are the averages of the two half-cylinders and match the twin centres. The plate is 3 mm thick (y 7.5 to 10.5), and the nut-pin bore wall is 2.0 mm from the front edge (x -182.49), as the handoff says.
- **Hand check on the governing number:** 465 N on a Ø3 × 3 mm bore gives 52 MPa bearing. Edge pull-out across the 2 mm ligament gives about 39 MPa. The FE's 130.9 MPa is a concentration of about 2.5 on the bearing stress, which is plausible for a pin-loaded lug with that edge.
- **600 N hard limit:** 0.474 × 1079.4 / 930.0 = 0.550, matching the handoff.
- **Convergence:** both STEP solves converged (-0.25 % and +0.34 %). Each STEP run reports the highest stress anywhere on the plate, so the twin field's 112.8 MPa outside the bores is ≤ 130.9 on the true shape.
- **Fields:** the per-field self-checks have 66 and 151 matching points with 0.03 % and 0.0 % maximum difference. The two MidPlate2 copies are exact mirrors.
- **Recorded facts:** all three match `docs/fe/handle/fe_handle_results.json` and are correctly labelled simulated.

**Notes:**
1. The latch-pin force balance leaves moments of up to about 1305 N·mm unbalanced, and the nut-pin force is 2.4 % under FE-TRIG's 953.4 N. Scaling to FE-TRIG's value would move u from 0.474 to about 0.486, which is not material.
2. ArmSpacer's 2.87 MPa is about 8 times a simple fixed-fixed beam estimate (about 0.35 MPa). It is probably local load and support effects on a short, deep bar. At u 0.01 it doesn't matter, but it is not explained.
3. The twin's MidPlate2 colour map shows the masked faceted-bore value of 152.6 MPa (u 0.55) at the nut bore, while 130.9 MPa is the quoted number. This follows the established masking convention, but Gabriel may read the colour map as the stress there.
4. The registered field covers only MidPlate2's latched case; the cocking field was left out because its self-check failed at -6.9 %. Registering it as `approximate` is correctly left to Gabriel.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Latch pin forces come from a force balance with unbalanced moments (sear -1305 N mm); nut-pin magnitude 930 N is 2.4 % under FE-TRIG's 953.4 N. Scaling to FE-TRIG would move MidPlate2 u from 0.474 to ~0.486: not material, but a later latch task could replace the force balance with the solved pin reactions.",
    "ArmSpacer 2.87 MPa is ~8x a fixed-fixed beam hand estimate (~0.35 MPa for a 9 mm span, 25x9 section), likely local patch/support effects on a short deep bar; immaterial at u 0.01 but unexplained in the handoff.",
    "The registered MidPlate2 latched twin field still colours the masked faceted nut bore at 152.6 MPa (u 0.55) while the quoted value is 130.9; consistent with the not_converged convention, but the viewer may suggest the higher number.",
    "MidPlate2 cocking field not registered (self-check -6.9 %); registering it as approximate is correctly left to Gabriel (decision 6)."
  ],
  "summary": "Checked the diff (no protected paths), BOM material/allowable, latch force-balance signs and sum, the cocking load sign against FE-COCK, STEP-to-twin alignment and bore/edge geometry, two-density results, field self-checks, manifest and tests, plus a bearing/pull-out hand check (52 MPa bearing, Kt~2.5 -> 131 MPa plausible) and the 600 N scaling (u 0.55). Recorded facts match fe_handle_results.json; verdict PASS-WITH-NOTES."
}
```
