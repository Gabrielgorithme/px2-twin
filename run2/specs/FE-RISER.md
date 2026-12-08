# Spec for FE-RISER: CalculiX FE of the riser and the limb holders, mapped to the twin

Added 2026-12-08 by the coordinator for Run 3 (Gabriel: the goal is a full FE picture on every structural part of
the twin). Tier 3. Verification and twin FE fields only — **no CAD change**.

### Why
The riser and the parts that hold the limbs carry the whole bow load, and the twin has no stress on them.
`px2_twin/effort/rows_hand.json` (entry "Riser and limb pocket, limb retainers and their screws") left them out:
no snapshot gave the pocket walls. The CAD does, so FE can now give the first real numbers.

Parts (frame B, nodes as in the twin's `parts.json`):
- `RiserLeft#1`, `RiserRight#1`, `RiserClamp#1`
- `FrontLimbHolder` x2, `RearLimbHolder` x2
- `TopCylLimbRetainer` x3, `BottomCylLimbRetainer` x2

### Work
1. **Solve on Winder** with `tools/fe` (`where="winder"`, the default; how-to `docs/fe/CALCULIX.md`). Winder solves
   one job at a time: batch your cases with `checkpoint_solve`, never relaunch a solve that is cached, and keep each
   script under 3 GB.
2. **Geometry:** closed solids from the twin GLB where `closed=True` (`geometry={"part": ...}`), else from
   `C:\Users\gabri\OneDrive\PX2\STEP\PX2_2026-12-05_b.STEP` (gmsh OCC import), volume and alignment checked against
   the twin node before mapping. Assemble what shares load as one model with contact or ties (as FE-BOW did for the
   LimbClamp), and say which interfaces are bonded and which are contact.
3. **Loads from the existing sims, never re-derived:** the limb root reactions from `px2_twin/sims/draw_force`
   (`root.py`) at brace, full draw latched (E35 and E40) and the 154 gr shot peak; dry fire from
   `docs/handoffs/DRY-PAST.md`. Equilibrium within 1 %, two-density convergence on every quoted peak, sharp inside
   corners and screw threads in `not_converged`, never quoted as stresses.
4. **Mirror:** where the left and right parts are mirror images, solve one and map both with `mirror_y=True`, and
   check the mirror explicitly (volume, a few vertices).
5. **Fields:** `px2.fe_field` v1.1 for every listed node, `case_group` set, linear `scaling` on the effort channel
   the load follows. Register the studies in `data/fe_fields/manifest.d/FE-RISER.json` (not `manifest.json`), and
   check `python -m tools.fe export-all` is idempotent from the cache.

### Checks (no solving in tests)
- `docs/handoffs/FE-RISER.md`: a plain summary for Gabriel (which part is closest to its limit and why), a spot table
  with named allowables (material from the twin's `parts.json` / the CAD), the limb-root load path, `## Decisions`.
- `tests/test_fe_riser.py`: checks the committed results and fields without CalculiX (equilibrium, convergence or
  `not_converged`, `glb_sha256`, scaling block).
- All text files UTF-8 with LF endings. Do not edit any SolidWorks or CAD file.
