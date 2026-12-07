# Audit FE-DMESH #1 — PASS-WITH-NOTES
Run 2, 2026-12-07T13:03:14+01:00, branch `run2/FE-DMESH`.

### Audit Summary — `run2/FE-DMESH` (Tier 3, Round 1)

**Scope verified:** Full branch diff against `main` (`aa5d5bcb`, 24 files; zero edits under `run2/`, `CLAUDE.md`, `.gitattributes`, `ops/`, or the forbidden viewer files `viewer.js`, `looks.js`, `effort.js`, `workstation.js`, `overlays.js`).

**Independent checks performed:**
- **Display mesh geometry & orientability** ([dmesh_944c0ad69b2c.json](file:///C:/PX2work/wt2/w2/data/fe_fields/SliderBody_MidPlateV2/dmesh_944c0ad69b2c.json), [dmesh_859c44da6b8b.json](file:///C:/PX2work/wt2/w2/data/fe_fields/MirrorSliderBody_MidPlateV2/dmesh_859c44da6b8b.json)): Verified SHA-256 content keys, vertex/triangle counts (`39,768` / `79,584` full; `9,924` / `19,896` lite), area (`13,159.87` vs `13,154.20 mm²`, `+0.0431 %`), outward signed volume (`+12,923.06 mm³` on both levels and both parts), exact 2-manifold orientability (`0` duplicate directed edges, `0` unmatched half-edges across all 4 index files), exact `y -> -y` mirror symmetry with byte-identical `.dmesh.vm.f16` / `.dmesh.u.f16`, longest full edge `1.982 mm` (`0 % > 10 mm`), and governing peak at corner node `1851` (`[-0.345, 6.690, 12.098] mm`, exact FE `110.851 MPa`, float16 `110.875 MPa`, `u = 0.24365`).
- **Surface proximity self-check & Decision 1** ([twin.py](file:///C:/PX2work/wt2/w2/tools/fe/twin.py#L355-L529)): Cross-checked `_point_to_mesh_distance` BVH against brute-force point-triangle distance over all twin triangles (exact match to 5+ decimal places). Confirmed `max_corner_dist = 1.765e-9 mm` (float64; `9.656e-6 mm` after float32) and verified the worst mid-side node (`0.5396 mm` at `[-184.72, 7.02, 3.57]`) is the exact straight midpoint (`offset = 0.0 mm`) of a `3.965 mm` chord whose corners both lie at `0.000 mm` on the twin surface. Decision 1 keeps the `0.1 mm` gate strict on all corners and curved/displaced mid-side nodes without distorting FE coordinates.
- **`not_converged` mirroring & idempotency** ([twin.py](file:///C:/PX2work/wt2/w2/tools/fe/twin.py#L810-L943)): Tested `map_to_twin` and `_is_up_to_date` with a `not_converged` ball on both original and `mirror_y=True` parts in a temporary directory; `dmesh_not_converged` resolves symmetrically (`1,581` identical local vertex indices, `y` negated) and detects radius changes.
- **Byte budget, viewer integration, and test integrity** ([fe_stress.js](file:///C:/PX2work/wt2/w2/px2_twin/web/3d/fe_stress.js), [fe_fields.py](file:///C:/PX2work/wt2/w2/px2_twin/twin/fe_fields.py), [fe_check.js](file:///C:/PX2work/wt2/w2/px2_twin/web/3d/ws_v/a/fe_check.js), [test_fe_tex.py](file:///C:/PX2work/wt2/w2/px2_twin/web/3d/test_fe_tex.py), [test_fe_dmesh.py](file:///C:/PX2work/wt2/w2/tests/test_fe_dmesh.py)): Independently verified `lite` vs `full` download size (`261,308 / 1,037,252 B = 25.19 % <= 30 %`), verified `viewer.js` (`state = {}` -> `restoreAll()`, shadow-swap detection) and `looks.js` (outlines stay on twin geometry), verified `animate.js` limb detection (`isDeformedPart`), verified no existing test or threshold was weakened, and verified all four decisions in [FE-DMESH.md](file:///C:/PX2work/wt2/w2/docs/handoffs/FE-DMESH.md) and documentation in [CALCULIX.md](file:///C:/PX2work/wt2/w2/docs/fe/CALCULIX.md#L81-L93).

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "px2_twin/web/3d/fe_stress.js (_schedulePrefetch): if a background prefetch request fails (e.g., 404/network error), finally() re-schedules _schedulePrefetch() with no failed-key tracking, which would retry the failing URL while FE mode is active; tracking failed keys (cleared on setCatalog) would avoid retry loops.",
    "tools/fe/twin.py (lines 785-807): superposition display-mesh basis tensors flip shear components [3, 4] (xy, yz) on mirror_y=True, whereas the pre-existing twin-mesh branch on line 792 does not, and dmesh_tensor_f16 is skipped if tensor_f16 is already set; worth aligning when GPU-2 is unparked.",
    "Recorded facts minor precision: Fact 3 cites px2_twin/web/3d/ws_v/a/fe_check.js (the check script) rather than docs/handoffs/FE-DMESH.md (where the measured run numbers 25.19 %, 1.056x, 1.192e-7 are recorded); Fact 2 quotes exact FE peak 110.85 MPa (stored as 110.875 MPa after float16 rounding in .dmesh.vm.f16, +0.02 %)."
  ],
  "summary": "Verified FE-DMESH exporter, self-checks, viewer swap/Range/pick/prefetch logic, docs, and all four decisions via diff review and independent Python checks (orientability, mirror symmetry, brute-force distances, byte ratio, not_converged mirroring). All acceptance criteria pass with no C1 blockers; PASS-WITH-NOTES."
}
```
