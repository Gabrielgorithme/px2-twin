# TWIN-9: established (audit round 1 passed, 2026-12-04)

- Viewer shot mode: HUD exit speed at 300 gr equals POST /api/twin/timeline shot.row.v_bolt_mps exactly, 37.993 m/s (simulated; px2_twin/web/3d/test_shot.py, docs/handoffs/TWIN-9.md)
- GET /api/twin/run_info gives run_build's checks of p2_pick (53: 48 pass, 5 warn, 0 fail) and the bolt design data (B154/B250/B400) the viewer draws (simulated checks, assumed dimensions; px2_twin/twin/service.py)
- The dry-fire payload's v_nock_mps is 0.0 at every sample (it is the timeline's v_bolt_mps with no bolt); the nock's own speed is not exported by shot_dynamics.timeline (derived from payload; docs/handoffs/TWIN-9.md Decisions 3)
