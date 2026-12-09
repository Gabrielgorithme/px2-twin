# Spec for FIX-FETEX: main is red on test_fe_tex.py since TWIN-COCK

Written 2026-12-09 18:25 by the coordinator.

## What happened
- The background full suite, run2's new mode since 17:41, found `px2_twin/web/3d/test_fe_tex.py` failing on main
  7345adb09e, both in its chunk and when run alone. See `run2_state/MAIN_RED.md`.
- The last green full suite was on 53aba6ef9d (GPU-MOVE).
- The only twin code change since is **TWIN-COCK** (57992ac7 / 5acac0c2). It changed:
  - `px2_twin/core/cycle_adapters.py`, `cycle_smooth.py`, `schema.py` and `drift.py`;
  - `sims/stow_kinematics/sim.py`;
  - `twin/build.py`;
  - `web/3d/animate.js`;
  - both partmaps (+230 lines each: new cushion parts);
  - the p2_pick builds and the gabriel_limits preset (`stow.arc_centre_x_B`).
- TWIN-COCK was merged with the quick suite (`-m 'not slow'`), so the slow FE-TEX tests did not run at its merge.
- The other commits in that range are run2 orchestrator files and the queue only.

## Do
1. Run `python -m pytest -q -s px2_twin/web/3d/test_fe_tex.py` on your branch, which is main. It takes about 10 min;
   write the output to a file. Name the test that fails and the exact key or assertion: for the browser self-test,
   the `fe_check` result keys that are false and their numbers.
2. Find the cause, and prove it by number. For example, the same test on 53aba6ef9d passes, or the new cushion parts
   or partmap rows change what FE-TEX maps or poses.
3. Fix the cause in the code, not in the test. Likely: the FE texture mapping or the twin vertex set now includes the
   new cushion meshes, or the new pose path changes a sample's timing.
   - If the failure is the known load-sensitive pair (`sample_step_ratio`, `fe_live.fallback_ok` with
     `fallback_scale_calls 0`) and it passes on an idle PC, show that with numbers on 53aba6ef9d vs main under the
     same load. Then say so plainly and stop with `needs_human` rather than change a wait or a threshold.
   - Never raise a timeout, lower a threshold or redefine a check (DESIGN_LOCK §5).
4. Keep TWIN-COCK's behaviour: the lever tucks fully, the dowels and cushions follow their slots, the cushions turn
   with the slot. `tests/test_twin_motion_check.py` and `tests/test_cycle_contract.py` stay green.

## Note
FE-EXPORT, running in parallel, separately fixes `live_u_peaks` speed on its new moving field, which only exists on its
own branch. Don't duplicate that work.

## Acceptance
- `test_fe_tex.py` passes in full on the branch, alone. Its output is quoted in the handoff, with `pass: true` and
  `sample_step_ratio` stated.
- The cause is named with the evidence. TWIN-COCK's checks still pass.
- `docs/handoffs/FIX-FETEX.md` with `## Decisions`.

## Addendum 2026-12-10 00:05 (coordinator): a second cause, from FE-EXPORT
Your first fix (the vectorised cushion poses) addresses the TWIN-COCK timeline cost. Since then FE-EXPORT merged
(19:42), and PERF-5 found a **second, deterministic** failure in the same browser self-test on main:
- `moving.hot_spot_ok` is false: a hot-spot diff of **1.066 mm against the 0.95 mm limit**, reproduced exactly twice.
- It comes from FE-EXPORT's 18:36 re-export of the moving field: final-CAD MidPlateV2, `moving_midplate_v3`
  (`docs/handoffs/FE-EXPORT.md`).
- Also find this one's cause by number and fix it in code or data: the mapping, the hot-spot sampling, or the
  exported field's vertex set. **Never move the 0.95 mm limit.** If the limit itself was set for the old field and
  is now physically wrong, stop with `needs_human` and give the numbers.
- PERF-5 and VIEW-MESH are held until this task merges, because they also run `test_fe_tex.py`. Your task is the
  top priority of the run.
- Acceptance is unchanged: `test_fe_tex.py` passes in full, alone, with `pass: true`.
