# PERF-FE3: established (audit round 1 passed, 2026-12-12)

- FE-on gate dmesh.sample_step_ratio with back-face culling: median 0.955 on main (5 runs, spread 0.056), simulated, docs/handoffs/PERF-FE3.md
- Same gate with LIMB-ROOT-TWIN's patches + culling: median 0.960 (5 runs, spread 0.048), simulated, docs/handoffs/PERF-FE3.md

## Superseded: do not use any more

- FE-on gate ratio 1.105-1.153 (seven LIMB-ROOT-TWIN runs, no cull) -> 0.926-0.974 with culling (docs/handoffs/PERF-FE3.md)
