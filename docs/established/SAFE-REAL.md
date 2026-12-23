# SAFE-REAL: established (audit round 2 passed, 2026-12-23)

- Manual safety, Safe stop to break on today's CAD at 408 N, mu 0.05: 1.54 deg nominal, 0.68 deg with SAFE-NEW's hole and pocket stack, -0.90 deg with everything at its worst (break simulated 2D, stop computed from CAD, bands assumed); docs/safe_new/safe_real.json
- With one round R2.15 pocket centred at (6.308, 1.814) mm from the trigger pivot in TriggerLeft's part frame: 2.12 deg nominal, 1.26 deg on SAFE-NEW's stack, -0.49 deg everything worst at 408 N (same labels); docs/safe_new/safe_real.json
- Safety pocket too narrow for the bolt in 6.0 % of random builds at hole and pocket +-0.05 mm and 34 % at +-0.1 with today's R2.08; 0 % and 6.1 % with R2.15 (computed from CAD, bands assumed, 100 000 builds); docs/safe_new/safe_real.json

## Superseded: do not use any more

- SAFE-NEW / CAD-SAFE safety margin 1.73 deg nominal, 0.85 deg worst (break angle 2.80 deg, trigger before the 12-22 set)
- SAFE-REAL session 1: R2.08 safety pocket too narrow in 16 % of random builds at +-0.05 and 46 % at +-0.1 (interpolation error)
