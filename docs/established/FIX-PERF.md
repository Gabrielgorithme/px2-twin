# FIX-PERF: established (audit round 1 passed, 2026-12-10)

- test_perf.py red since FE-MOVE2 = load-sensitive PERF-1 input-burst race (late FE onReady -> frame hooks), not FE-MOVE2 data: 4x CPU throttle A/B main 3/2 hooks vs branch 1/1 (required 1), measured, docs/handoffs/FIX-PERF.md
- With FE colours off nothing on screen reads FE data (appearance, legend, panel, workstation contour all gate on S.feStressOn); FE arrivals then defer repaint to the FE-on toggle, read in code, px2_twin/web/3d/viewer.js onFeReady

## Superseded: do not use any more

- Spec suspect 'fine moving texture split 2 x 31.88 MB breaks a test_perf budget' -> ruled out: split files unreferenced, no size/frame budget failed; failing key was input_burst_coalescing (docs/handoffs/FIX-PERF.md)
