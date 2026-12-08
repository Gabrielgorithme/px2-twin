# Spec for FE-LIMB: strain and stress fields on the four glass/epoxy limbs, mapped to the twin

Added 2026-12-08 by the coordinator for Run 3 (Gabriel: a full FE picture on every structural part of the twin).
Tier 3. Verification and twin fields only — **no CAD change**.

### Why
The limbs (`25mm Limb` x4, glass/epoxy 30 x 5) are the most loaded parts of the bow, and the twin checks them with
one number: `limb_strain` in `px2_twin/effort/rows.json` (surface strain, bending + membrane, against the 0.77 %
life limit). Gabriel should see where along each limb the strain sits, at every phase of the shot.

### Work
1. **Deflected shape from the existing sim, never re-derived:** the limb shapes and root/tip loads of
   `px2_twin/sims/draw_force` at brace, full draw latched (E35, E40), the 154 gr shot peak and dry fire
   (`docs/handoffs/DRY-PAST.md`). The limb is large-deflection: say whether a linear scaling is valid between two
   phases, and use `scaling.mode` `"none"` (baked per case) where it is not.
2. **Field:** surface strain in % (bending + membrane) and the matching fibre-direction stress, on the twin's limb
   vertices. A CalculiX model is welcome (orthotropic solid or shell, `tools/fe`, Winder, `checkpoint_solve`, under
   3 GB) and must then match the sim's tip load and deflection within 3 %; a beam field from the sim is acceptable if
   the handoff shows it is within the same 3 % of a CalculiX check at one case. The root clamp region and the
   R40 retainer crown contact go in `not_converged` unless converged.
3. **Fields:** v1.1 on all four limb nodes (`mirror_y` / `mirror_z` checked where used), `allowable_MPa` and
   `allowable_name` from the 0.77 % life strain and the limb's E (name both). If the viewer needs a strain unit
   rather than MPa, add it to the field format as a backward-compatible field and to its test.
   Register in `data/fe_fields/manifest.d/FE-LIMB.json`; `export-all` idempotent from the cache.

### Checks (no solving in tests)
- `docs/handoffs/FE-LIMB.md`: plain summary for Gabriel (peak strain per phase, where it sits, margin to 0.77 %),
  the comparison with `limb_strain`, `## Decisions`.
- `tests/test_fe_limb.py`: committed results and fields checked without solving.
- UTF-8, LF. Do not edit any SolidWorks or CAD file.
