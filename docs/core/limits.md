# Design targets and fail limits (CORE-02)

`LimitsSpec` (`px2_twin/core/schema.py`) holds two kinds of value.

| Name | Value | Kind | Row(s) | Status rule | Source, provenance |
|---|---|---|---|---|---|
| `hand_force_target` | 100 N | design target, **governs design** | `hand_force_target` (core_targets) | WARN above, never FAIL | NORTH_STAR sec. 4 default, assumed |
| `hand_force_limit_N` | 150 N | fail limit (unchanged) | `carriage_hand_force` (carriage_statics) | FAIL above | twin legacy limit |
| `limb_strain_target` | 1.0 % | design target, governs design | `limb_strain_target` (core_targets) | WARN above, never FAIL | NORTH_STAR sec. 4 default, assumed |
| `limb_strain_warn_pct` / `limb_strain_fail_pct` | 1.2 / 1.5 % | warn / fail (unchanged) | `draw_strain` (draw_force) | WARN / FAIL above | twin legacy limits |
| `lever.max_cad_angle_deg` | 135 deg | interference limit (unchanged) | `lever_full_draw_angle` (carriage_statics, full draw, WARN only, unchanged); **new** `lever_rear_stop_angle` (core_targets, rear stop) | new row FAILs above | Gabriel's "135 deg max", HANDOFF sec. 281; CAD_CHANGES_2026-11-29 sec. 6 |

A target is a `DesignTarget` (value, unit, provenance, source, note). It is replaced in one place: the
default in `schema.py`, or `limits.<name>.value` (and `source`, `provenance`) in a new dated preset.
The fail limits do not move with it.

## What the 135 deg protects

CAD_CHANGES_2026-11-29 sec. 6: at the rear stop (alpha 139.7 deg) the lever plates intersect HandleLeft and
HandleRight, 39 mm³ each, near the Line133/Line134 corner of HandleStock Sketch2 (B x −246…−256, z 8…15,
y 12.6…17). The clash starts at alpha ≈ 134.5 deg, which is Gabriel's "135 deg max". HANDOFF: "the lever has
priority; the handles adapt". The rear stop is the pose of largest opening in the cycle (rear pin nearest the
lever pivot), so the limit applies there. `px2_twin/core/targets.py` computes the angle with the same linkage
as carriage_statics (equal to 1e-9 deg at every sampled pose, `tests/test_targets.py`).

## Rows are computed by the core

`px2_twin/core/targets.py::target_checks` runs in `TwinEngine.run` after the sims, from their outputs, so no
sim file changes. A partial run (`targets=[...]`) gets only the rows its sims support.
