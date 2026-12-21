# DRYFIRE-EA-LOAD: the dry-fire peak loads rest on the real cord's stiffness and a sourced allowance for fast loading

## Why
The lock judges a dry fire at a cord stiffness of EA 1200 kN; the build's cord is EA 222.5 kN, band 140-272 (rules ledger #28, 12-21). Gabriel decides the load case (G3) once the numbers exist.

## Inputs to use, not re-derive
- Cord band: `C:/PX2work/run2_state/STRING_EA_2026-12-10.md` (line 114; line 149: shot-rate stiffening "assumed up to +15 %", no source).
- True-peak method and old numbers: `docs/handoffs/DRY-LOADS.md` (A.2), `docs/dryfire/dry_loads_study.py`, `dry_loads.json`: Ts at the true peak is 1.88-1.91 x the crossing value.
- Known fault (TENSIONER-RESOLVE, 12-21): that past-brace path no longer runs on today's p2_sized; the limb polyline counts differ, and resampled it gives nonsense (axle 170 kN). Today's true-peak loads are therefore a scaled ratio.

## Lock lines
`run2/lock/2_build.md` (search "Dry fire"; "EA 1200"); DESIGN_LOCK "Precision".

## Files
- Read: above; `px2_twin/sims/shot_dynamics/past_brace.py`
- Change: `docs/dryfire/ea_load/` (new: script, JSON, sources), `docs/handoffs/DRYFIRE-EA-LOAD.md`; `past_brace.py` only if the fault is there, with its test
- Must not change: the lock; the twin's displayed dry-fire row; any limit

## Numeric rules
- Ledger #28, real limit: one dry fire, no yield and no fracture; its load case waits for Gabriel (G3)
- Ledger #13, real limit: step and half step agree

## Steps
1. Find published dynamic against static stiffness of HMPE (Dyneema / Spectra) at millisecond loading: at least two independent sources, link, quoted value, strain rate. Output: a factor with its band, labelled `assumed (sourced)`; "no source found" is a valid result.
2. Make the past-brace path run on today's p2_sized, or show why it cannot. Check: it reproduces DRY-LOADS' EA 222.5 row on the build it was made on. Output: cause and check.
3. Dry-fire Tp, Ts, axle and tip loads at EA 222.5, 272, 272 x factor and 1200, crossing and true peak, step against half step. Output: JSON and table.

## Done when
A sourced factor with its band (or a plain statement that none exists), and the four load rows from a path that runs on today's build.

## Size and budget
- Size: 1.5 agent-hours.
- Test budget: 20 min.
- Memory class: medium
- needs_sw: none
- Audit tier hint: full

## Depends on
- none

## Out of scope; stop and park if
The past-brace path cannot be repaired within the budget: deliver the factor and the scaled loads, labelled, and say so. Do not choose the load case: it is Gabriel's.
