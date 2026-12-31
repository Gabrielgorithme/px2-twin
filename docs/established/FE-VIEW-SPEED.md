# FE-VIEW-SPEED: established (audit round 1 passed, 2026-12-31)

- dmesh.sample_step_ratio 1.065 median, 0.958 to 1.077 over 5 readings, limit 1.15, measured (SwiftShader, this PC), docs/handoffs/FE-VIEW-SPEED.md
- The 14 December jump to 2.343 was the setMesh line of va_look.js ending the FE mesh hold: 0.937 with that line repaired, measured, docs/handoffs/FE-VIEW-SPEED.md
- Vertex-cache (tipsify) order alone slows the FE step on this PC's software renderer: ratio 1.157 with, 1.07 without, measured, docs/handoffs/FE-VIEW-SPEED.md

## Superseded: do not use any more

- run2/specs/FE-VIEW-SPEED.md: FE-MOVE3 (64282b8a5) ruled out as a cause; it adds about 0.075 to the ratio
- run2/specs/FE-VIEW-SPEED.md: the drop from 2.3 to 1.17 credited to PERF-FLAKE's shader fix; it was TWIN-FE-TIME's setMesh repair (92d2bc5e2)
