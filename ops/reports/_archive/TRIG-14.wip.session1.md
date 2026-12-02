# TRIG-14 wip (session 1, 2026-12-01 ~18:40)

Done and committed on task/TRIG-14:
- `trigger_v3.py`: generator option `nut_base` ("sim" default = committed v3 unchanged, bit-identical; "cad_nutv2" =
  CAD NutV2 outline kept where the CAD has it, pivot from nut_pivot_B).
- `docs/trigger_v3/nut_pivot_cases.py` (designs asbuilt16 / asbuilt17 / legacy17 / v3a16 / v3b16 / v3c17, 600 N by
  replacing the draw_force hook force handed to latch_contact), `nut_pivot_study.py` (sets main, tband, chord,
  lattice, step; resumable jsonl), `nut_pivot_tables.py`, `nut_pivot_figures.py`, `sear_tail_section.py`,
  `nut_pivot_neighbours.py` (+json), `nut_pivot_bore_walls.py` (+json), `nut_pivot_asbuilt_spec.json`.

Running / next:
- Study output `audit_out/trig14/runs.jsonl` (git-ignored). Resume: `python docs/trigger_v3/nut_pivot_study.py
  audit_out/trig14/runs.jsonl 4 <set>` for set in main, tband, chord, lattice, step (skips rows already there).
- Then: tables -> `docs/trigger_v3/nut_pivot_tables.md`; figures; `sear_tail_section.py runs.jsonl
  docs/trigger_v3/nut_pivot_sear_tail.json`; write `docs/trigger_v3/nut_pivot.md`; request to CORE for a dated
  as-built preset (CAD outlines + bore 16 together, spec in docs/trigger_v3/nut_pivot_asbuilt_spec.json); own tests;
  full suite; report; submit.

Numbers so far (simulated): v3a16 reproduces TRIG-11 (nominal mu .15 break 3.759, R4 0.318, pull 27.14). v3b16 arm
8.971 vs 8.5, pull 28.42 (mu .15, 517), 32.38 at 600 N (R8 fail). As-built16 mu .15 517: captured, break 0.0, hold
+36.6 deg, ns contact on the sear chamfer vertex B(-190.233, 16.95) (0.0005 mm from the corner), st on the trigger
R0.25 corner; legacy closer bushing into NutV2 0.199 mm. Bore walls: MidPlate2 1.00 mm at z 16, 0.06 at z 17.
