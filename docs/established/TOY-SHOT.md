# TOY-SHOT: established (audit round 1 passed, 2026-12-18)

- Dry-fire shot pack (p2_sized, EA 222.5 kN): last stored record 7.010 ms, the model's end event 7.0195 ms; Play replays to the last record, no extrapolation (simulated; audit_out/toy_shot_report.json, docs/handoffs/TOY-SHOT.md)
- Play shot frames draw a constant scene: 273 draw calls, 267k triangles, GPU geometries flat at 514 over whole shots (measured, headless SwiftShader; docs/handoffs/TOY-SHOT.md Status)

## Superseded: do not use any more

- Handoff hypothesis 'a per-frame GPU allocation not disposed causes the dry-fire stall' is replaced by: no allocation grows; single software-GL draws block 1-144 s on a CPU-saturated PC (measured); the tests queue the draw (docs/handoffs/TOY-SHOT.md decision 11)
