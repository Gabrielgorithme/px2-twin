# PLAY-CUSHIONS: in Play, the three cushion bodies move with the carriage as they do in the timeline

## Why
TOY-ACC (12-20) found Play leaves the rear, front and closer cushions at rest while the lever moves (up to 172 mm /
104 deg off) and listed it as exception E5 instead of fixing it (`docs/handoffs/TOY-ACC.md:56,129,162`). Audit
12-21, notes triage 2.4.

## Inputs to use, not re-derive
- Timeline placement: `px2_twin/core/cycle_smooth.py:230-250` (`CUSHIONS`, `cushion_poses`) and
  `px2_twin/core/cycle_adapters.py:1526-1547` (`_sm_cushions`). Play must give the same poses for the same carriage
  pose, not a new law.
- Exception table and agreement walk: `px2_twin/web/3d/test_toy_accuracy.py`, TOY-ACC handoff table (E5 row).

## Lock lines
DESIGN_LOCK "Gabriel's two rules" (look locked at `twin-look-2026-12-09`). This brings Play onto poses the timeline
already draws: no new look. If the coordinator reads it as a visual change, it ships behind an option, off by default.

## Files
- Read: above; Play's carriage/lever pose code (find it with `git grep -n "carriage" px2_twin/toy px2_twin/web`).
- Change: Play's pose code for the three cushion bodies; the E5 row of the exception table; `docs/handoffs/PLAY-CUSHIONS.md`.
- Must not change: `cycle_smooth.py` cushion law, any other exception row, any threshold.

## Steps
1. Find where Play poses the carriage; pose the cushions from it with the timeline's law. Output: the code path.
2. Per-frame table at the six E5 segments: Play vs timeline cushion pose, max difference (mm, deg).
3. Remove E5; run the agreement walk.

## Done when
E5 is gone from the exception table and the agreement walk passes; per-frame cushion difference within the walk's
existing pose tolerance.

## Size and budget
- Size: 1 agent-hour.
- Test budget: 20 min: `test_toy_accuracy.py` alone, then the Play tests it names once; one browser run at a time.
- Memory class: medium (browser test).
- needs_sw: none
- Audit tier hint: automatic (twin UI, records no number)

## Depends on
- none

## Out of scope; stop and park if
Other exceptions (E1, E9: TOY-ACC-PER-QUANTITY). If Play's carriage pose itself disagrees with the timeline beyond
tolerance, report it and stop: that is a different bug. Stop every server, close every tab.
