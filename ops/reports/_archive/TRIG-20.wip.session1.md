# TRIG-20 wip (session 1, 2026-12-02)

Done (committed on task/TRIG-20):
- sim.py: `_ExactST.flat_distance`, per-frame `corner_true_*`, `_worst_true_corner`, `_corner_measure`; the check and
  `corner_R*` read the true-feature measure where the spec has features, vertex otherwise; `corner_measure_*` and
  `corner_vertex_*` outputs. Limits/window untouched.
- tests: `test_trig20.py` (new, passes); `test_trig11.py` one comment line only (assertions unchanged, pass).
- facet study k 1/2/4/8 on 24 pairs: `audit_out/trig20/facet_true_worst.json` — spread 0; 0 status changes.
- docs/trigger_v3/corner_measure.md sections 0-2.

Next:
1. Band: `python docs/trigger_v3/band_corner.py run audit_out/trig20/band_true.jsonl 4 0.05,0.15,0.30 "" 0` (resumable,
   ~16 s/run at 4 workers). Then `... near audit_out/trig20/band_true.jsonl` -> cases; rerun those with vertex:
   `... run audit_out/trig20/band_vertex.jsonl 4 0.05,0.15,0.30 "" 1 <cases>`; then
   `... summary audit_out/trig20/band_true.jsonl audit_out/trig20/band_summary.md audit_out/trig20/band_vertex.jsonl`.
2. corner_measure.md section 3 (band, oil), report ops/reports/TRIG-20.md, package tests (`audit_out/trig20/pkg_tests.txt`), submit.
