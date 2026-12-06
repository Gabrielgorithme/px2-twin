# FE-CCX: established (audit round 1 passed, 2026-12-06)

- MID-BR pick (7075 MidPlateV2, groove as drawn with fin trim), L1 cocking E40, both plates tied: 76.8-78.1 MPa vm peak (converged) and 102.7 MPa on the groove floor's sharp edge at h 0.075 mm, under MID-BR's 147.9 MPa design value (simulated; docs/fe/crosscheck/mid_br_pick_results.json, docs/handoffs/FE-CCX.md)
- Without the fin trim the knife-edge fin tip is singular: 109.7 -> 240 -> 357 MPa (front y held) / 404 MPa (free) as the mesh goes ~0.6 -> 0.185 -> 0.09 mm; MID-BR's 1.3 notch allowance does not bound it, so the fin trim must be machined (simulated; same files)
- tools/fe two-body twin geometry ('also') and fe.tie (mean-displacement *EQUATION): two tied bars share the load within 2 % on msi and Winder (simulated vs closed form; tools/fe/test_fe.py)

## Superseded: do not use any more

- FE-CCX handoff 'MID-BR has not picked, no pick to confirm' -> pick confirmed on L1 with the drawn groove (docs/handoffs/FE-CCX.md)
