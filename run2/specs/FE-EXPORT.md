# Spec for FE-EXPORT: every FE study on the final mesh set, and the twin's FE picture complete

Added 2026-12-08 by the coordinator for Run 3. Tier 2. Twin data and exporter only — **no CAD change, no new solve
unless a part's geometry changed**.

### Why
The FE fields on main were mapped onto `px2_2026-12-04`. TWIN-EXP2 brings `px2_2026-12-07_final`, the complete CAD.
Its audit noted that `SliderBody_MidPlateV2` still projects the pre-stow-groove study `a1c13faeb28921f8`
(max vertex-to-FE 0.682 mm) while the post-stow-groove `next_cad_fe_key` `d1c49d1a973acd20` is already cached, and
FE-BOW found `Tensioner` STEP and the old GLB apart by up to 7.55 mm at the wing (the GLB predates CAD-A3).

### Work
1. Run `python -m tools.fe export-all --mesh-set px2_2026-12-07_final` over `manifest.json` and every
   `manifest.d/*.json` on main; dmesh (FE boundary surface, FE-DMESH) for every part.
2. `SliderBody_MidPlateV2` (both sides) switched to `d1c49d1a973acd20`.
3. `Tensioner` and the four `LimbClamp` nodes: check vertex-to-FE on the final GLB. Within 0.5 mm: re-map only.
   Above: the CAD changed since the study, so re-solve on the current STEP with FE-BOW's set-up (same loads, same
   checks, `tools/fe`, Winder) and update its manifest entry and `docs/handoffs/FE-BOW.md` numbers in a new section.
4. Every field on the final set: `stale` false, `glb_sha256` matching, `max_vertex_to_fe_mm` listed per part.
5. A list in the handoff of every structural part of the twin with its field (study, cases) or the reason it has
   none, so the FE picture's coverage is visible in one table.

### Checks
- `docs/handoffs/FE-EXPORT.md` with the coverage table and `## Decisions`.
- `tests/test_fe_export.py`: every manifest entry has a non-stale field on the default mesh set (no solving).
- UTF-8, LF. Do not edit any SolidWorks or CAD file.
