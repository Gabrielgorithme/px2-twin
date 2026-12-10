# Spec for FIX-PERF: main red on test_perf.py since FE-MOVE2

Written 2026-12-10 08:05 by the coordinator.

## What happened
- The background full suite found `px2_twin/web/3d/test_perf.py` failing on main 689eb1de24, both in its chunk and
  run alone. See `run2_state/MAIN_RED.md`.
- It passed on 8a1baf2c90. The only merge between the two is **FE-MOVE2** (c4f8b39e .. 689eb1de).
- FE-MOVE2 re-exported the moving mid-plate field as `moving_midplate_v5`, from field b7aa265e. It **split the fine
  moving texture into two files of 31.88 MB each** to meet the 50 MB file rule (`docs/handoffs/FE-MOVE2.md`).
- So a load-size, memory or frame budget in test_perf is the likely victim.

## Do
1. Run `python -m pytest -q -s px2_twin/web/3d/test_perf.py` alone, with the output written to a file. Name the
   failing test and its exact numbers against the budget.
2. Find the cause by number, comparing 8a1baf2c90 with main.
3. Fix it in code or data, **never by raising a budget or changing a check** (DESIGN_LOCK §1, §5). Likely routes:
   - load the fine moving texture lazily, only when the moving FE view needs it, as the lite/full split already does;
   - cut its size, e.g. float16 where FE-EXPORT's precision rule allows (prove it, as FE-EXPORT's
     `max_abs_err_vs_u_f16` check does);
   - stream the two halves instead of holding both.
4. Keep FE-MOVE2's accuracy: `tests/test_fe_move.py` and the slow-slide numbers stay unchanged.
5. Keep the twin's look unchanged (DESIGN_LOCK §1, look locked at tag `twin-look-2026-12-09`).
6. `test_fe_tex.py` is red on main for one known check only, `moving.hot_spot_ok` (FIX-FETEX, awaiting Gabriel).
   Don't touch it, and don't count it against you. Every other key of `test_fe_tex.py` must still pass.

## Acceptance
- `test_perf.py` passes in full on the branch, run alone, with the output quoted in the handoff.
- The cause is named with numbers. No budget, wait or check changed. `tests/test_fe_move.py` passes.
- `docs/handoffs/FIX-PERF.md` with `## Decisions`.
