# FE-TEX: established (audit round 1 passed, 2026-12-06)

- px2.fe_field v1.1 schema (case_group, allowable_name, scaling, not_converged) and data/fe_fields/manifest.json + python -m tools.fe export-all pipeline (documented, docs/fe/CALCULIX.md)
- MidPlateV2 & MirrorSliderBody_MidPlateV2 7075-T6 (455 MPa assumed) MID-BR L1 pick field exported from a1c13faeb28921f8: governing peak 108.0 MPa (u 0.2374, -2.55 % vs FE 110.85 MPa, simulated; data/fe_fields/SliderBody_MidPlateV2/L1_cocking_MID_BR_pick_7075.json)
- Read-only /api/fe_fields and live /api/fe_fields/scale scaling contract with nonlinear, past-yield, ratio-drift, and glb_sha256 staleness guards (simulated, px2_twin/twin/fe_fields.py)

## Superseded: do not use any more

- data/fe_fields/SliderBody_MidPlateV2/L1_cocking_string_x_-138_64_as_drawn.* (6061-T6 276 MPa, old case, archived to _archive/) -> L1_cocking_MID_BR_pick_7075.* (7075-T6 455 MPa, MID-BR pick point, v1.1 with linear scaling and mirror part)
- docs/fe/CALCULIX.md MidPlateV2 example material 6061-T6 -> 7075-T6
