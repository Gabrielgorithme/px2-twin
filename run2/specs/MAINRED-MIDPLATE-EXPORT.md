# MAINRED-MIDPLATE-EXPORT: the mid-plate's moving stress file matches what the exporter writes today

## Why
Main is red since 12-22 on `tests/test_fe_move.py::test_real_midplate_moving_export_shared_urls_and_check_file`. ALLOWABLE-7075 changed 7075's yield from 455 to 460 MPa. The moving file's tolerance is a share of the allowable (`eps_MPa` 0.004259 -> 0.004306), so a fresh export keeps 19362 rows, not 19489, and gets another content key (`b02e68e24c81`, stored `dc49c374c7a8`). The task re-scaled the u fields but not this file. The stored file is slightly finer than needed: what the twin shows is right.

## Inputs to use, not re-derive
- The coordinator's comparison above (12-22, only `/scaling` differs); `docs/established/ALLOWABLE-7075.md`; `docs/established/CAD-RESYNC-1220.md`; `tools/fe/twin.py`; `fe_move_check_data`.

## Lock lines
DESIGN_LOCK "Tests: who may change what"; rule 2 (look locked); `lock/5_test_edits.md`.

## Files
- Change: `data/fe_fields/SliderBody_MidPlateV2/`, its mirror, their `mv_*` files, `_check/`, `docs/handoffs/MAINRED-MIDPLATE-EXPORT.md`
- Must not change: the test's assertions, the exporter's tolerance rule, any solve, other parts' fields

## Numeric rules
- Peak 134.77 MPa and u 0.293 stay (the pin 0.2962 -> 0.293 is already recorded by the coordinator, same stress over 460).

## Steps
1. Re-export the pair with the exporter as it is; no new solve. Output: keys and rows, old beside new; old files to `_archive/` only if a page or test still reads them, else replaced (repo size).
2. Regenerate `_check/moving_5samples`. Output: largest difference in u against the old one.
3. Which other moving fields a fresh export would rename for the same reason. Output: the list with MB; re-export none of them unless a test is red (their files are finer than needed), and say so in the handoff.
4. Whole `tests/test_fe_move.py` and `tests/test_fe_pick.py`. Output: pass.

## Done when
`tests/test_fe_move.py` passes whole on the branch and the drawn stress differs by no more than the exporter's own tolerance.

## Size and budget
- Size: 0.7 agent-hours.
- Test budget: 15 min.
- Memory class: light
- Audit tier hint: quick

## Depends on
- CAD-RESYNC-NEXT: it re-maps the fields onto the new meshes; same files.

## Out of scope; stop and park if
A fresh export changes the peak, or the difference is over the tolerance.
