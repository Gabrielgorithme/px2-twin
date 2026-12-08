# FE-BOW: established (audit round 2 passed, 2026-12-07)

- Tensioner#1 154 gr E40 shot peak 436.0 MPa S-root (margin 1.15 vs 7075-T6 Sy 503 MPa) and plastic hinge collapse (~2575-3209 N) below EA 1200 dry fire, simulated, docs/handoffs/FE-BOW.md
- LimbClamp 3-body anti-tipping contact assembly (assumed supports) 0.2980 mm max displacement, 100.00 % pin load, 184.61 MPa tension wall (margin 2.72), blind-end bore corner singular (628.5-818.3 MPa), simulated, docs/handoffs/FE-BOW.md
- 9 twin FE fields registered in data/fe_fields/manifest.json (MidPlateV2 px2.fe_dmesh v1.0 + Tensioner#1 & 4 LimbClamp v1.1 fields) with idempotent cache-only export-all, simulated, data/fe_fields/manifest.json

## Superseded: do not use any more

- Untipped 44.8 mm LimbClamp displacement and AS-SIZE 1.45 blind-corner margin in FE-CCX -> 0.2980 mm (3-body anti-tipping assembly, 184.61 MPa converged tension wall) with blind-end bore corner masked under not_converged (docs/handoffs/FE-BOW.md)
- Active Tensioner AS-SIZE hand stress rows in rows.json (171.4 MPa at 1829.8 N) -> superseded by 3D CalculiX S-root/wing peaks (436.0 / 432.7 MPa at 1829.8 N, docs/handoffs/FE-BOW.md)
