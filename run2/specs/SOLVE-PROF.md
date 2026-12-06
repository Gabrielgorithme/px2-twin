# Spec for SOLVE-PROF: where do the 9 seconds of a never-seen shot setting go? (measure only)

Added 2026-12-06 by the coordinator. Related to the TWIN-GPU plan (`run2/specs/TWIN-GPU.md`, section 9), but it
touches none of its files and can run beside any of its tasks.

### Why
Gabriel's goal is about 15 FE parts shown live. After the TWIN-GPU tasks, playing, scrubbing, orbiting and going
back to a setting seen before are fast. One wait is left and it is the largest: a setting the twin has never solved
(for instance a bolt weight not asked for yet). Measured on 2026-12-06 through `POST /api/twin/timeline`, build
`p2_pick`, ring-down and smoothing on, two FE workers busy: **10.4 s** (287 gr) and **8.9 s** (288 gr); the same
request a second time: 51 ms. Nobody has looked at where that time goes. This task finds out and proposes; it
changes no behaviour.

### Work
1. A script `px2_twin/twin/checks/profile_new_setting.py` (run by hand, not in the merge suite): warms the build,
   then solves three never-cached settings with a private `TwinService(answer_dir=<temp>, disk_cache=False)` under
   `cProfile`, and writes `docs/handoffs/solve_profile.json` and a table: seconds per stage (shot re-run, cycle
   model, timeline with shapes, ring-down, smoothing, model dump and JSON text, anything above 3 %), with the
   function names. Say how loaded the PC was (other workers running) and repeat once when it is quieter if you can.
2. From the table, list the options with what each would give, in plain words and seconds, for instance: solve the
   neighbouring settings in the background after each request (the next bolt weights up and down), so the slider's
   next step is already there; reuse parts of the answer that do not depend on the changed parameter; a coarser
   first answer followed by the full one. Give a recommendation. Do not build any of them.
3. Check one thing while there: does the page ask for more than it shows (`include_shapes`, 372 samples, ring-down)?
   Report the size and time of each part of the answer.

### Do not
- Change the solver, the service, the API or the page. Leave no file in the real answer cache
  (`TwinService` with a temporary folder).
- Draw conclusions from one run on a loaded PC without saying so.

### Checks
- The stage times add up to the wall time within 10 %.
- The script leaves the answer cache folder unchanged (file list before and after).

### Output
`docs/handoffs/SOLVE-PROF.md`: the table, the options with seconds, the recommendation, what a follow-up task would
touch; `## Decisions`.
