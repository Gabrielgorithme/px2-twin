# PERF-FLAKE: the twin's FE on/off speed check keeps failing merges (coordinator 12-15)

## Why
`px2_twin/web/3d/test_perf.py` asserts `same_run_ratios.fe_on_vs_off <= 1.15` (limit in perf_baseline.json, median of 30 interleaved steps after warm-up). Since 12-14 it has failed merges again and again: TWIN-FE-TIME 1.2999 (passed alone at 1.0904, earlier 1.1486, 1.1187), TOY-SHELL 1.1579 then 1.1784 (TOY-SHELL is an off-by-default mode). PROF-CLEAN audited a swing of 0.80-1.19 on this PC. A check that swings across its own limit blocks every twin merge while three workers share the CPU.

## Job
1. **Find out which it is**, on main alone, with the PC as it is (other workers running) and, if you can, once when quiet: run test_perf on main at least 5 times and record fe_on_vs_off each time. Also on the commit before TWIN-CLEAN-UI and before MAINRED-ANIM if the numbers suggest main itself has drifted up. Report the distribution.
2. **If main has drifted (a real slowdown):** find the commit and the cause, fix the code so FE-on costs what it did. Measured before/after.
3. **If it is noise:** make the measurement steadier without changing what it measures or its limit: for example more interleaved steps, several short blocks with the median of block medians, discarding blocks where the frame time of FE-off itself moved more than a set amount (a stated, fixed rule written before you measure), or pinning the headless browser's thread count. Show the new spread on this PC under load (at least 10 runs) and that a real 20 % FE-on slowdown (inject one on a scratch copy) still fails.
4. **Do not change 1.15 or any other limit in perf_baseline.json, and do not skip or mark the test flaky.** Limits are Gabriel's. If you conclude the limit itself cannot be met honestly on this PC, stop and write that up with the numbers for the coordinator.

## Handoff
docs/handoffs/PERF-FLAKE.md: the distribution before/after, cause, what changed in the test or the code (diff summary), and the injected-slowdown proof.

## Added 12-15 (coordinator)
Gabriel 12-15: "There's the run architect running some tests, might make things slower". Another Claude session (the run architect) sometimes runs its own test batches on this PC. Record, with each of your measurements, the CPU load and whether other heavy processes were running (python/pytest/msedge outside the run's workers), so outside load is not blamed on main. Also: TWIN-FE-TIME saw test_fe_tex_browser_selftest time out at merge (clean main needed 650-730 s under load against its 600 s wait). Look at that wait too, under the same rule: no limit on what is measured changes; a timeout that is only a wait for the page may be set from measured load, with the numbers shown.
