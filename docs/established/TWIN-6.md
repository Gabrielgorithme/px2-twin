# TWIN-6: established (audit round 1 passed, 2026-12-04)

- POST /api/twin/timeline is the twin payload: /api/cycle's contract 1.2.0 timeline + shot/build/twin_request/cache; reference shots equal run_build + CycleModel exactly (simulated; px2_twin/twin/service.py, tests/test_twin_api.py)
- p2_pick 300 gr bolt at EA 300 kN: 37.993 m/s; 250 gr at EA 1200 kN: 42.145 m/s vs 41.177 at 300 (simulated, assumed inputs; docs/handoffs/TWIN-6.md)
- Twin API times: cached answer 0.12-0.14 s, new bolt mass 2.7-4.2 s, warm-up 14.2-15.0 s from the run_build cache (measured on the MSI; docs/handoffs/TWIN-6.md)
