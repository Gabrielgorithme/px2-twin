# ALLOWABLE-7075: every 7075 part is judged at one yield (460 MPa) and one fatigue value (338 MPa)

## Why
Gabriel 12-21: "pick a realistic value and stick to it for the whole build". The repo judges 7075 at 503, 455, 460 and, for some plates, at 6061's 276.

## Inputs to use, not re-derive
- Value and sources: `docs/audit_next_run/material_7075.md` (section "Applying it"): 503 -> 460, 276 and 455 -> 460 on 7075 plates, fatigue 369.8 and 358.9 -> 338.
- Where (grep 12-21): `docs/e37_switch/verdicts.py`, `tools/fe/case.py:26`, `px2_twin/sims/carriage_statics/{plate_notch_fe,rear_stop_study}.py`, `px2_twin/effort/`, `data/fe_fields/**` metadata, and the tests that pin them (`tests/test_fe_{bow,cam,handle,dmesh}.py`, `px2_twin/web/3d/test_fe_tex.py`, `px2_twin/effort/test_*.py`, `px2_twin/twin/test_build.py:290`).
- Not 7075: RearLimbHolder, limb retainers, RiserClamp (6061-T6, 276 stays); the nut (hardened steel, frozen).

## Lock lines
`run2/lock/2_build.md` ("All plates 7075-T6"); `run2/lock/5_test_edits.md` ("Yes, if shown"); `run2/lock/3_trigger.md` (release block).

## Files
- Read: above
- Change: the files above, `docs/handoffs/ALLOWABLE-7075.md`
- Must not change: `frozen_*`, `cad_baseline`, `2026-11-29_baseline.json`; stresses (only allowables and u change); 6061 and steel allowables

## Numeric rules
- Ledger #24, real limit: 7075-T6 yield 460 MPa (one-off loads), fatigue 338 MPa (25 000 cycles)
- Ledger #23, design target: u <= 0.85 (u < 1 is the fail line)
- Ledger #26: cam margin >= 1.3

## Steps
1. List every place a 7075 allowable is written, with its material read from the CAD record, not from the old label. Output: table, old -> new.
2. Put the value in one place that the sims, effort rows and FE export read, and change the uses. Output: diff.
3. Re-record field metadata and pinned references by each test's own path. Output: old -> new for each.
4. List every row whose u crosses 0.85 or 1.0 in either direction. Output: table.

## Done when
No 7075 part is judged at 503, 455, 369.8, 358.9 or 276 outside frozen files and history; references shown old -> new; crossing rows listed.

## Size and budget
- Size: 2 agent-hours.
- Test budget: 30 min.
- Memory class: medium
- needs_sw: none
- Audit tier hint: full

## Depends on
- none

## Out of scope; stop and park if
A row goes from pass to fail (u over 1), or the cam falls under margin 1.3 in a row that passed before: finish the table, then park with it. Never adjust a stress to keep a verdict.
