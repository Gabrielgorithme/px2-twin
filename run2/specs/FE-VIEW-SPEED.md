# FE-VIEW-SPEED: the 3D view is as fast with stress colours on as before 14 December, with the same picture

## Why
`px2_twin/web/3d/test_fe_tex.py::test_fe_tex_browser_selftest` fails on main for one number only, `dmesh.sample_step_ratio` (1.152 to 1.166, limit
1.15). It is a real slowdown, not noise: found on 31 December by timing old versions on one PC.

## Inputs to use, not re-derive
Ratio measured 31 December, same PC, same measuring code (step without colours always 131 to 140 ms):
- `5b957c5ab` (14 December 02:06) 0.982; `a248a299d` (merge of TWIN-CLEAN-UI, 02:31) **2.343**; the same twin with the test file from before it 2.247.
- `a6b4ad552` (18 December, after the shader fix of PERF-FLAKE, `bca0cf963`) 1.170; main 1.152 to 1.166 in 9 readings.
- Ruled out: load, core type, this PC, the realistic look, the moving loads on the outer plates (`64282b8a5` came later).
- Tools and logs: `C:/PX2work/scratch/ratio` (`ab.py`, `sweep.py`, `ratio.txt`). Copy what you need to `C:/PX2work/scratch/FE-VIEW-SPEED/` and
  change the copy: the original stops when SolidWorks is open, and an idle SolidWorks is open during the run. Old versions go in a detached worktree
  inside that folder (`git worktree add --detach`), removed at the end.

## Lock lines
`run2/lock/1_core.md`, search `twin-look-2026-12-09`: the look is locked.

## Files
- Read: `docs/handoffs/TWIN-CLEAN-UI.md`, `docs/handoffs/PERF-FLAKE.md`, `git diff a248a299d^1 a248a299d -- px2_twin/web/3d`.
- Change: the cause in `px2_twin/web/3d/**` (code of the view), the handoff.
- Must not change: the 1.15 limit, how the ratio is measured (`fe_check.js`, `perf_check.js`, `test_fe_tex.py`), any stress field or number, the look.

## Numeric rules
`sample_step_ratio` <= 1.15, the test's own limit. Never raised, never measured another way.

## Steps
1. One reading of main first, to see that the PC gives the known 1.15 to 1.17 while other tasks run. Always compare versions measured close together.
2. Undo the merge's files (or groups of them) one at a time on a copy of today's main until the ratio falls. Name the lines that cost the time.
3. Fix that cause in the smallest way. Going back to the old interface is not a fix: every function of TWIN-CLEAN-UI stays.
4. Same picture: screenshots of the default view, stress colours on, and one moving frame, before and after, compared pixel by pixel.
5. Five readings before and five after on the final code, all listed, none left out.

## Done when
The acceptance lines hold and the handoff names the cause.

## Size and budget
- Size: 1.5 to 2 agent-hours.
- Test budget: 75 min: measuring is the task, a reading takes 2 to 5 min and about 20 are needed. One browser measurement at a time.
- Memory class: medium. needs_sw: none.
- Audit tier hint: automatic.

## Depends on
- none

## Out of scope; stop and park if
Other speed work on the view, new options, any visible change. Park if the only fix changes the picture or drops a function: say which, with the numbers.
