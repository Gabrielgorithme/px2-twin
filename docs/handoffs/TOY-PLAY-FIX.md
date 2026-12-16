# TOY-PLAY-FIX: Play starts on the real twin server

## In plain words
Clicking Play did nothing because the server first had to compute the lever's tables (about 14 minutes of
calculation) inside the very request the page was waiting on, and every further click started the same 14 minutes
again, so the server stopped answering the rest of the page too. Now the server computes those tables once per build,
in a separate low-priority process, starting by itself as soon as the twin has loaded; a click shows "Play:
preparing…" at once (with how far the tables are), extra clicks join the same wait, the rest of the twin keeps
answering, and Play opens when the tables are there. The calculation itself is now about 7.5 minutes instead of
about 10-14, with the same numbers to the last bit. The Play link in More > Modes now reads "Play: drag the lever".

## What changed
- `px2_twin/api/toy_bake.py` (new): `ToyBaker`. A request for `part=lever` whose pack is not on disk starts ONE
  child process (`python -m px2_twin.api.toy_bake <build> lever <path>`, below-normal priority on Windows) that runs
  `toy_pack.get_pack` unchanged, and answers 202 `{status: "baking", elapsed_s, expected_s, retry_after_s, by}`;
  further requests get the same 202 and start nothing (an in-process lock, plus a lock file
  `<pack>.baking` beside the pack against a second server on the same cache, stale after its process is gone).
  A failed bake answers 500 with the end of its log once; the next request tries again. `warm_after` starts the
  default build's lever bake at server start once the twin build is warm (`PX2_TWIN_WARM=0` or `PX2_TOY_WARM=0`
  turn it off); the bake stops with the server. The module is outside core/twin/sims/effort on purpose: it is not in
  the build's code fingerprint.
- `px2_twin/api/server.py`: `/api/twin/toy_pack?part=lever` goes through `BAKER.ensure` (other parts unchanged,
  still baked in the request: cocking 0.1 s); lifespan starts `warm_after` and stops the bakes.
- `px2_twin/sims/toy_dynamics/lever_model.py`: the bake's held-force references are batched. Why it took ~14 min:
  a cProfile of the old bake on this PC (cold build key, so it includes the build:
  2419 s under the profiler) splits into the build `run_build` 899 s (once per code change; at the server it is
  already warm), `elastic_check` 705 s (12 runs of shot_dynamics' `simulate`, 577 s), the 7 held checks 482 s
  (14 draw_force sweeps for 20 points each, 393 s: every `solve_at_string_x` call re-runs the whole draw_force sweep,
  its memo being off because `cam_polylines` is passed), the table rows 162 s (2 sweeps plus 3 mu x 3 senses of
  carriage statics per row) and the lever simulations (sweeps, torture, release band). `_probe_string` now keeps its results per rear-pin x in the bake's ctx (`probe_memo`), and
  `prefetch_statics` asks draw_force once for all angles of the 2 (stability) and 5 (invariance) held checks:
  3 sweeps per bake instead of 15. draw_force marches each probe on its own from the sweep's nearest solved point
  (`draw_force/sim.py` `_solve_raw` step 5), so a probe's bits do not depend on the batch: checked, see below.
- `px2_twin/web/3d/viewer.js`: `enterPlay` is single-flight (a second click while Play prepares joins the first) and
  shows `#toy-preparing` ("Play: preparing…", then the server's progress), removed when Play is on; a failure stays
  as "Play: could not start: …" until clicked. Nothing is shown before a click.
- `px2_twin/web/3d/toy/mode.js`: `getPack` asks again on 202 (every `retry_after_s`), reports progress, gives up with
  a clear error after 30 min or twice the expected bake time; a pointer target that is not a finite angle is dropped.
- `px2_twin/web/3d/ws_v/a/index.html`: the More > Modes link reads "Play: drag the lever", its title says what
  Play does and that the first use per build waits for the lever tables (the stale "step 2: geometry only" is gone).
  `#tl-play` untouched; the default page is unchanged (the menu is closed by default).

## Numbers
| | before | after | label |
|---|---|---|---|
| lever bake, build already warm | 827 s (Gabriel's server, 12-16); about 630 s on this PC (after + the 12 sweeps saved, 15 s each) | 452 s (this PC, loaded: a second bake running beside it) | measured / estimated / measured |
| draw_force sweeps per bake | 16 (2 tables + 14 held) | 4 (2 tables + 1 stability + 1 invariance); probe time 98 s | measured (counted) |
| pack values | `p2_sized_131f5760…_toy_lever` (old code) | `p2_sized_45e8e2aa…_toy_lever` (new code) | 0 differences outside `bake_s`, `build_hash`, `elastic_check.t_fields_s` (every table, constant and stored analysis, compared value by value: scratch script, `json` equality) |
| first answer to `toy_pack?part=lever`, empty cache | the whole bake (827 s), one more bake per click | 202 in 169 ms, 1 bake for 7 requests (test) | measured |
| other endpoints during a bake | mechanism_geometry pending 240 s+ (Gabriel's server) | run 1 of the first-use test (fake CPU-bound bake 25 s): latch_geometry 0.02 s; mechanism_geometry 41 s on its first call of that server (not compared with a pre-bake call; the test now times both once before the click) | measured |

Run 4 of the first-use test: mechanism_geometry 30.59 s before the bake, 24.97 s during it; latch_geometry 0.01 s / 0.16 s (measured).

Remaining cost (not acted on, see ideas): `elastic_check`'s 12 shot simulations (~40 % of the bake) and the
lever simulations are independent and could run on the 4 cores; that would cut the bake to about 3 min with the same
bits, but it is a larger change to audited code than this task needs once the bake no longer blocks anything.

## The one-off NaN lever (12-16, port 8799)
Not reproduced (the report was one-off; the first-use test enters Play from an empty cache and steps the lever
through 40 frames: every angle finite, no "NaN" in the strip). Read from the code, the lever's state can only become
NaN through the hand's target: the step (`lever.js` `leverStep`), the tables and the presets are finite for every
finite input (the angle is clamped to the stops, every division is by an inertia or a non-zero angle difference), and
"· hand" in the chip says the lever was held. A held target comes from the pointer only (`input.js` `targetFrom` →
`onTarget`), and `Math.min/Math.max` pass a NaN straight through the clamp to the stops. The pointer's ray is NaN when
the canvas measures zero (the cursor's normalised position divides by the canvas width). The other route found: a
second Play click while the first one waited (Gabriel clicked repeatedly because nothing showed) started a second
Play on the same scene (`viewer.js` `enterPlay` only checked `toy.on`, set at the end of the wait): two cores, two
frame loops and two drag handlers on one lever, the drawn state alternating between them. Both are closed: a
pointer target that is not finite is dropped (`mode.js` onTarget), and Play is entered once (single-flight
`enterPlay`; the test clicks twice and finds one strip, one bake). Which of the two it was on 12-16 cannot be told
after the fact.

## Tests
- `tests/test_line_endings.py` + the static toy tests: pass.
- `px2_twin/sims/toy_dynamics/test_lever_model.py` (package changed): 28 passed (on the new-code pack).
- `px2_twin/web/3d/test_toy_lever.py`: 3 passed.
- `px2_twin/web/3d/test_toy_shell.py`: `test_lever_pack_baked_once_in_background` and
  `test_toy_warm_starts_the_lever_bake_once` pass (202 in 69-169 ms, 1 bake for 7 requests).
  `test_default_unchanged_and_play_mode` FAILS, pre-existing: it asserts Play adds only `toy` and `applyLive` to
  PX2V, while TOY-PERF (c9589943, on main) added `renderNow` and `animFullUpdate`; this branch does not touch those
  lines, and the test is not mine to edit (rule 6).
  `test_play_first_use_from_empty_toy_cache`: run 1 passed every check up to the endpoint timing (preparing shown at
  the click, 1 bake for 2 clicks + 1 request, Play on after 76.5 s, finite lever over 40 frames, one strip) and
  failed on mechanism_geometry 41 s (first call); runs 2 and 3 timed out on the second server's page READY (300 s,
  PC loaded: browser-lock waits of 256-313 s). Run 4 (build's timeline answers copied) passed every check (Play on after 40.8 s, fake bake 25 s, 1 bake) except
  the old 10 s limit: mechanism_geometry took 30.59 s BEFORE the bake and 24.97 s during it (latch_geometry 0.01 / 0.16 s),
  so that endpoint is slow on its own, not slowed by the bake. The check is now 'within 2x its own pre-bake time + 10 s'
  (run 4's numbers pass it).
  Run 5 (12-16 21:30, alone, PC at ~67 % CPU from other agents): PASSED. Play on after 41.5 s (fake bake 25.0 s),
  1 bake for 2 clicks + 1 request; mechanism_geometry 32.85 s before the bake and 31.22 s during it, latch_geometry
  0.02 s / 0.02 s (measured). The bake does not slow the other endpoints; mechanism_geometry's ~30 s is its own
  cost on this PC with or without a bake (twin service, not touched here).
- Final targeted run (12-16, one pytest at a time): `tests/test_line_endings.py` 4 passed;
  `px2_twin/web/3d/test_toy_lever.py` 3 passed; `px2_twin/web/3d/test_toy_shell.py` 6 passed, 1 failed
  (`test_default_unchanged_and_play_mode`, pre-existing on main as above).

Rework run (12-16 23:28-23:42, after the TOY-SHELL-FIX cherry-pick and the lever pack baked once), one pytest at a
time: `tests/test_line_endings.py` 4 passed; `px2_twin/web/3d/test_toy_lever.py` 3 passed;
`px2_twin/web/3d/test_toy_shell.py` 7 passed (test_default_unchanged_and_play_mode included).

## Next steps
None for this task. Outside it (ideas only): find why `mechanism_geometry` takes ~30 s per call on this PC.

## Decisions
- **Cold lever pack in the shared test server (rework 12-16 23:07).** The first rerun after the cherry-pick timed
  out at test_toy_shell's 120 s Play wait (line 143): this worktree's cache had no `p2_sized_45e8e2aa…_toy_lever`
  pack, the server's warm-up started the bake at 23:03 and the click came during it (the page said 'preparing', as
  designed). The wait is not changed (Gabriel's). The pack was baked once with `python -m px2_twin.api.toy_bake
  p2_sized lever <pack_path>` and the test rerun. On any cache whose build key is new (a change under
  core/twin/sims/effort), the first Play still waits for one bake (~7.5 min here; 624 s measured at 23:09-23:20 with the PC at ~88 % CPU); the server starts it at warm-up. The
  pack it wrote differs from the 19:14 one only in `bake_s`, `build_hash`, `elastic_check.t_fields_s` (checked).
- **Main's red test_toy_shell.py (rework 12-16 22:40).** The targeted test failed at "Play only adds PX2V.toy and
  applyLive" on main too (TOY-PERF's `renderNow`/`animFullUpdate` on PX2V). TOY-SHELL-FIX already fixed it on its
  unmerged branch (dcb49604: the hooks move under `PX2V.toy`, test_toy_perf call sites renamed, no test_toy_shell edit);
  this branch cherry-picks that commit (one conflict in enterPlay, resolved keeping `progress`), so both merge the same
  lines. Alternative, waiting for TOY-SHELL-FIX's merge, leaves this branch red.
- **Ideas not acted on:** run elastic_check's 12 shot simulations and the lever simulations on 4 processes (bake ~3 min, same bits); serve the browser only tables + constants (~40 kB of the 520 kB pack).
- **Background child process, not a thread.** The bake is pure Python: in a thread it holds the interpreter lock and
  slows every other request of the server (the reported starvation). A child process at below-normal priority leaves
  the server's interpreter alone. Alternatives: a thread with a lock (simpler, still starves), bake at warm-up only
  (a request before the warm-up ends would still block).
- **Only the lever part in the background.** Cocking, latch and trigger packs bake in well under a second to a few
  seconds and existing checks (trigger_model_checks) read them in one request; they stay as they were.
- **Warm-up after the twin build.** The lever bake's elastic check needs the build (`run_build`); starting it after
  the twin's warm means it reads the build from disk instead of building it a second time in parallel.
- **Test stand-in for the bake** (`checks/fake_toy_bake.py`, via `PX2_TOY_BAKE_CHILD`): the real bake takes minutes;
  the stand-in keeps one core busy for a set time, as the real one does, and then writes a pack the real bake wrote.
  The first-use browser test runs its own server on a copy of the build cache with no toy pack in it.
- **Batching kept bit-identical** rather than vectorising the lever simulations (that would move numbers within
  TOY-LEVER-REF's tolerance and need a fresh audit of the stored analyses).
