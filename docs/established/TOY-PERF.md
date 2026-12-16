# TOY-PERF: established (audit round 1 passed, 2026-12-16)

- Play session on the RTX 3060 Laptop GPU (D3D11, 1576x908, CPU 94-100 %): median 6.1 ms, p95 12.2 ms, 0.08 % of frames over 20 ms; GPU-synced moving frame 10.3 ms median; measured; docs/handoffs/perf_real/toy_perf_after_2026-12-16.json
- Draw calls in Play at 390x844: 265 (227 individual CAD part meshes), target 150 not reached without batching the static parts; simulated (SwiftShader count); docs/handoffs/TOY-PERF.md
- Play's limb and string vertices and normals through the fast path equal the Animator's full update exactly (0 mm, 0) at 5 lever angles; simulated; px2_twin/web/3d/test_toy_perf.py

## Superseded: do not use any more

- Play moving-frame p95 18.2 ms and GPU-synced frame time 32.8 ms (TOY-LEVER code) -> 12.2 ms and 10.3 ms (docs/handoffs/perf_real/toy_perf_{before,after}_2026-12-16.json)
