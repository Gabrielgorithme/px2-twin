# PERF-LEVER: make test_play_lever's frame-time check reliable under load, then remove its TEMPORARY exemption (coordinator 12-18)

## Why
`px2_twin/web/3d/test_toy_lever.py::test_play_lever` asserted `phys["msPerFrame"] <= PHYS_MS_TARGET` (0.2 ms of physics
per held 60 Hz frame: best of three batches of 600 frames, timer around each batch). On the loaded PC (three workers,
merge suite, background twin pre-warm and bakes) it failed in about 21 logs across several tasks at 0.21-0.44 ms, while
quiet runs give 0.165-0.196 ms (TOY-LATCH handoff). The run tool's "rerun alone" retry was not alone: other agents held
the shared browser for 379-444 s during it. It blocked TOY-PLAY-FIX, whose branch does not touch the test.

On 12-18 the coordinator approved a TEMPORARY exemption under Gabriel's 12-16 temporary-measures rule
(`run2/DESIGN_LOCK.md`): the value is still measured, printed and put in the report next to the unchanged 0.2 ms target,
but not asserted. The comment marked `TEMPORARY ... PERF-LEVER` in the test says what to put back. This task owns it.

## Job
1. **Measure first.** Run `test_play_lever` on main at least 5 times under the run's normal load and, if you can, once
   when quiet. Record each `msPerFrame` and its three batches, the CPU load, and whether a twin pre-warm, a pack bake,
   another headless browser or a merge suite was running at that moment. Say whether the slow values are interference
   or a real slowdown of `core.step` on main (if real: find the commit, fix the code, before/after numbers).
2. **Make the measurement steady without changing what it measures or the 0.2 ms target.** For example: more, shorter
   batches and the minimum or median of them under a rule fixed before you measure; skip timing while a background
   bake or pre-warm of the same server runs (wait for it, bounded); time in an isolated page or worker so the frame loop
   and other tabs do not share the thread; or make the "run alone" retry really alone. Show at least 10 runs under load,
   all within 0.2 ms, and that an injected 25 % slowdown of the step (scratch copy only) still fails.
3. **Remove the exemption:** put the assert back (`assert phys["msPerFrame"] <= PHYS_MS_TARGET, phys`), delete the
   TEMPORARY comment and the `phys_ms_check` report key, and the 12-18 "TOY-LEVER frame-time exemption" bullet in
   `run2/DESIGN_LOCK.md` is then out of date: say so in the handoff for the coordinator (run2/ is read-only to you).
4. **The 0.2 ms number is Gabriel's.** Do not change `PHYS_MS_TARGET`, do not skip the test or mark it flaky. If you
   conclude 0.2 ms cannot be met honestly on this PC under load, stop with `needs_human` and the numbers (with one
   simple picture, the distribution against the target), and leave the exemption in place.

## Handoff
`docs/handoffs/PERF-LEVER.md`: the distribution before/after with the load at each run, the cause, what changed in the
test (diff summary), the injected-slowdown proof, and that no TEMPORARY PERF-LEVER label remains.
