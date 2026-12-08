# CAD-Z: established (audit round 2 passed, 2026-12-07)

- 2026-12-07_p2 Load visible mass 1990.4141 g SW vs 1988.5884 g composed STL (-0.0917 %), Preload 1990.4053 g vs 1988.6051 g (-0.0904 %), assumed, data/cad_exports/2026-12-07_p2/mass_properties_load.json
- 2026-12-07_p2 uses mass_properties_load.json (not mass_properties.json) so latest_cad_export() stays on 2026-11-30_v1 until a twin migration task, assumed, docs/handoffs/CAD-Z.md
- PlateMidarmV2-2 and PlateMidarmV2_M-1 clash with frozen NutV2-1 by 1.8867 mm3/side at rear_stop (-4.58 deg) blocking closing at +0.84 deg, simulated/CAD pose audit, data/cad_exports/2026-12-07_p2/pose_interference.json
