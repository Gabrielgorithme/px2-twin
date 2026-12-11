# PERF-2: established (audit round 1 passed, 2026-12-11)

- Twin overlay stage setU.overlays median 0.3-0.4 ms/step after PERF-2 vs 3.8-4.1 ms at PERF-0 (-90..-93 %), same-run legacy vs pooled 5.81 -> 0.42 ms: measured, docs/handoffs/PERF-2.md
- renderer.info.memory.geometries moves 487..493 between samples with overlays on or off because animate.js rebuilds the string tubes each step; overlay groups hold a constant 8 geometries: measured, docs/handoffs/PERF-2.md
- Pooled force arrows reproduce the pre-PERF-2 arrows and labels exactly (61 arrows, 269 labels at 5 samples, max dev 0): measured, px2_twin/web/3d/ws_v/a/perf2_reference.json + docs/handoffs/PERF-2.md

## Superseded: do not use any more

- perf_baseline.json overlay_allocations_per_step ceiling 30.5/24.0/5.5 (PERF-5, rebuild every step) -> 0.1/0.5/0.5, observed 0/0/0 per step (docs/handoffs/PERF-2.md)
