# Spec for FE-RISER-MAT: the riser bodies in 7075-T6

Added 2026-12-09 by the coordinator. FE-RISER found the dry-fire slot end of RiserLeft at 344.7 MPa (converged,
`simulated`), against 6061-T6 yield 276 MPa: margin 0.80. Gabriel, after hearing it, in his own words: **"In this
case I'll make it 7075"**. FE-RISER had already passed its audit with 6061-T6, so this task applies the material change
on top of it.

### Scope
- **RiserLeft#1 and RiserRight#1** (the riser bodies) become **7075-T6, Sy 503 MPa**. This is the value the repo
  already uses for 7075-T6 (FE-CAM, TRIG).
- The retainers, the limb holders and RiserClamp stay 6061-T6. They pass with margin.

### Work
1. **Stiffness effect.** E changes from 68.9 to 71.7 GPa for the riser bodies only, inside a fused assembly that also
   holds 6061 parts.
   - Estimate how much the quoted riser-body stresses move: a re-solve of the slot-end submodel with the new E if it
     fits under about 3 GB on the MSI, otherwise a bounded estimate.
   - If the change is inside FE-RISER's convergence band, keep the existing solves and state it.
   - No 12 GB or 2 h+ solves.
2. **Re-quote every riser-body spot, field and allowable against 503 MPa:**
   - the manifest.d entries (the twin's u uses the allowable);
   - the results json;
   - the handoff's spot table;
   - FE-RISER's established facts. Supersede them; don't erase history.
3. **The test exemption.** If no riser spot fails any more (slot end about 345 / 503, margin about 1.46), remove the
   failing-spot exemption FE-RISER added to `test_every_solve_in_equilibrium_and_quoted_peaks_converged`, so u < 1 holds
   for every quoted solve again. The global dry-fire record stays held back.
4. **The CAD keeps 6061-T6 for now.** Write "7075-T6, Gabriel 12-09; CAD material to change at the next CAD pass"
   where the material is quoted. Do not edit SolidWorks.

### Acceptance
- Every riser-body allowable is 503 MPa, quoted with Gabriel's words. The stiffness effect is stated with its number.
- The twin's riser-body fields read their new u. Every other field is byte-identical. `export-all` run twice
  exports 0 the second time.
- If nothing fails, the exemption is removed. If something still fails, it is stated plainly with its number.
- `docs/handoffs/FE-RISER-MAT.md` with `## Decisions`.
