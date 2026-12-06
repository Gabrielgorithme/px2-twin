# Spec for FE-BOW: CalculiX FE of the Tensioner and LimbClamps on Winder, mapped to the twin

Added 2026-12-06 by the coordinator. Tier 3. Verification and twin FE fields only — **no CAD change**.

### Why
The twin needs 3D FE stress fields for the bow end's loaded 7075-T6 parts already covered in `px2_twin/effort/rows.json`:
- **Tensioner** (`Tensioner#1`, 7075-T6 `Sy 503 MPa`): re-designed in `TENS-ROOT2`, previously checked only with custom in-house FE (`Tensioner.step` has real CAD radii; the twin GLB is `closed=False`).
- **LimbClamp** (`LimbClamp#1`, `MirrorLimbClamp#1`, `LimbClamp_Lower#1`, `MirrorLimbClamp1_Lower#1`, 7075-T6 `Sy 503 MPa`): `FE-CCX` found that the AS-SIZE-FE 1.45 margin sits at a singular sharp corner at the Ø5 pin's blind end and that a one-way pin without realistic anti-tipping supports tips 44.8 mm (`docs/handoffs/FE-CCX.md` lines 17–23).

### Work
1. **Solve on Winder (`where="winder"`):** Winder is reached transparently from the sandbox via `tools/fe/ccx.py`'s queue runner (`_winder_queue`). Never hardcode `where="local"` except for <5 s local debug probes. Keep script memory ≤ 3 GB.
2. **Tensioner (`docs/fe/inputs/Tensioner.step`, placed in frame B to match `Tensioner#1` in the twin GLB):**
   - Check STEP volume and alignment against `Tensioner#1` in `px2_twin/web/3d/meshes/px2_2026-12-04/px2.glb`.
   - Solve with boundary conditions and cable-anchor loads from `docs/handoffs/TENS-ROOT2.md`, `BAL-04.md`, and `DRY-PAST.md` (`latched`, `154 gr shot_peak`, `dry_fire` E35/E40 / EA 300 & EA 1200).
   - Check equilibrium and two-density convergence (`converge=True`); list any unrounded sharp corners in `not_converged` instead of quoting singular stresses.
   - Export `Tensioner` field (`px2.fe_field` v1.1) onto `Tensioner#1` with `scaling` (`channel: "Ts_N"` or linear/nonlinear per case).
3. **LimbClamp (`docs/fe/inputs/LimbClamp.step` placed in frame B for `LimbClamp#1`, mirrored/transformed for `MirrorLimbClamp#1`, `LimbClamp_Lower#1`, `MirrorLimbClamp1_Lower#1`, or twin GLB where valid):**
   - Re-use/extend `docs/fe/crosscheck/limb_clamp.py` assumptions as needed: test **with realistic assembly anti-tipping support** (split face / limb seat reaction + bolt/spacer constraint documented clearly and labelled `assumed`) alongside the rigid-pin baseline, reporting equilibrium and max displacement.
   - Measure the blind-end pin bore corner at fine mesh and record it under `not_converged` if singular (never quote it as a finite margin).
   - Compare spot-by-spot against `px2_twin/effort/rows.json` (`clamp_N` channel, `7075-T6 Sy 503 MPa (rows.json)`).
   - Map `LimbClamp` fields (`px2.fe_field` v1.1) onto all four clamp nodes (`LimbClamp#1`, `MirrorLimbClamp#1`, `LimbClamp_Lower#1`, `MirrorLimbClamp1_Lower#1`), verifying peak & vertex alignment (`median_vertex_to_fe_mm` check).
4. **Repeatable export & registration:**
   - Register all exported fields in `data/fe_fields/manifest.json` (`px2.fe_manifest` v1.0) and verify `python -m tools.fe export-all` exports/skips cleanly and idempotently from `C:\PX2work\fe_cache` without re-solving.

### Checks (no solving in tests)
- `docs/handoffs/FE-BOW.md`: plain summary for Gabriel (does `Tensioner` pass with margin in 3D CalculiX? what does `LimbClamp` show with realistic anti-tipping supports?), spot-by-spot comparison table vs `rows.json`, `## Decisions`.
- `tests/test_fe_bow.py`: checks the committed results and `data/fe_fields/{Tensioner,LimbClamp,...}` JSON/`f16` files without invoking CalculiX (convergence or `not_converged` list, equilibrium within 1%, `glb_sha256` match, scaling metadata present and valid).
- All files UTF-8 with LF endings (`tests/test_line_endings.py`). **Do not edit any SolidWorks or CAD files.**
