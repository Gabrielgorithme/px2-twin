# Audit LIMB-ROOT #1 — PASS-WITH-NOTES
Run 2, 2026-12-11T16:25:10+01:00, branch `run2/LIMB-ROOT`.

**Verdict: PASS-WITH-NOTES.** The one blocker from round 1 is fixed, and nothing in the latest changes blocks.

**Round 1 blocker: compression-face strain under the crown.** It is no longer called a singularity or a mesh artefact.
- **Masking removed:** the twin field files mask nothing now (`regions: []`). Each root file has a `contact_strain` block that gives the finest-mesh value and flags it against 0.77 %.
- **Handoff updated:** the plain verdict now opens with "FLAG: … over 0.77 %". The handoff asks Gabriel whether the 0.77 % rule covers this contact squeeze, which is his call. Decision 7 is rewritten, and the old 0.72 % reading is withdrawn.
- **Numbers match the files:** the three facts to be recorded match `results.json["contact_strain"]` and `root_mesh3`:
  - full draw: −0.9919 % on the finest mesh, −0.9886 % by the hand estimate;
  - rear stop: −1.0218 % on the finest mesh, −1.0191 % by the hand estimate;
  - surface term: −0.004777 % per MPa.
- **Hand check of the surface term:** I derived it myself from the plane Airy stress function for a material stiffer along its surface. It doesn't depend on the shape of the pressure, and gives:
  - surface fibre stress σs = −λ1λ2·p = −√(E1/E2)·p = −1.972·p;
  - extra strain Δε = −(1.972 − 0.30)/35000 = −0.00478 % per MPa;
  - at the stable peak pressure of 64.4–64.6 MPa: −0.308 points;
  - with the bending part, −0.68 − 0.31 = −0.99 %. This matches the finest mesh within 0.3 %.
- **Protected files:** nothing changed under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or `docs/established/`.

**Notes (none block):**
1. **"Converged" really rests on the hand estimate.** The three-mesh FE sequence is not converging on its own: the increments grow (−0.064, then −0.085), and `results.json` records `observed_order: null`. The value still stands. The hand estimate uses the peak pressure, which doesn't move between meshes, and it is the physical limit the FE is approaching. The coarse meshes have too few elements through the thickness near the surface. The handoff should say plainly that the hand estimate carries the convergence, rather than call the mesh sequence converged.
2. **The R ≳ 140 mm crown remedy is rough.** It scales pressure as 1/√R from the plain R 40 result, and it is a CAD idea for Gabriel. It is correctly labelled `assumed` and not modelled.
3. **The material-range spread may be slightly too narrow.** The −0.96…−1.01 % range combines each material's hand-estimated surface term with the nominal bending part. Bending barely changes with material, so this is fine, but the spread is a little narrower than full re-solves would give.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Convergence of the -0.99 / -1.02 % compression-face value rests on the orthotropic half-plane estimate, not on the mesh sequence: the FE increments grow (-0.064 then -0.085, Richardson observed_order null in results.json). The value is credible because sigma_s = -sqrt(E1/E2) p is an exact surface result and p_max does not move between meshes. The handoff should say the analytic term carries the convergence rather than call the FE sequence converged.",
    "The 'R >= 140 mm' remedy is a rough 1/sqrt(R) scaling from the plain R40 result. It is correctly labelled assumed and not modelled, and it is Gabriel's CAD call.",
    "The material-range spread (-0.96..-1.01 / -0.99..-1.04 %) combines the hand-estimated surface term per material with the nominal bending part. Acceptable because bending barely depends on material, but slightly narrower than full re-solves would give."
  ],
  "summary": "Checked the rework diff since 96e783d8 against the round-1 blocker: the compression face under the crown is now reported as a real contact strain (-0.992 / -1.022 % finest mesh, -0.989 / -1.019 % hand estimate), unmasked in the twin fields and flagged against 0.77 % for Gabriel. I re-derived the orthotropic surface term (-sqrt(E1/E2) p, -0.00478 %/MPa) and found the numbers match results.json and the field files, with no protected files touched. Verdict PASS-WITH-NOTES."
}
```
