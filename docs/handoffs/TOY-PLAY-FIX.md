# TOY-PLAY-FIX: Play starts on the real twin server

## In plain words
Clicking Play did nothing because the server first had to compute the lever's tables (about 14 minutes of
calculation) inside the very request the page was waiting on, and every further click started the same 14 minutes
again, so the server stopped answering the rest of the page too. Now the server computes those tables once per build,
in a separate low-priority process, starting by itself as soon as the twin has loaded; a click shows "Play:
preparing…" at once (with how far the tables are), extra clicks join the same wait, the rest of the twin keeps
answering, and Play opens when the tables are there. The calculation itself is the same as before (5.5 to 14 minutes depending on how busy
the PC is); a faster version was tried and taken out again (see Decisions, rework 12-17). The Play link in More > Modes now reads "Play: drag the lever".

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
  still baked in the request: cocking 0.1 s); lifespan starts `warm_after` and stops the bakes. **Superseded by
  rework 12-18 below: every pack Play loads goes through `BAKER.ensure`.**
- Rework 12-18 (merge with main, TOY-TRIG): Play now loads five packs (cocking, lever, latch, trigger,
  trigger_loads). Their cold bakes, read from the packs' `manifest.bake_s` in the merge worktree cache (build
  `62fa0bd8…`): cocking 118 s, lever 338 s, latch 755 s, trigger 230 s, trigger_loads 76 s (measured): in a request,
  each would starve the server as the lever did. `BACKGROUND_PARTS` is all five; `DEPS` (latch→cocking,
  trigger_loads→trigger): a dependent part's request ensures its dependency first and answers 202 with
  `waiting_for`, so a pack is never baked twice at once by two children (at most 3 children run together:
  cocking, lever, trigger; under the 4-process cap). The child registers trigger_loads too. `mode.js` resolves the
  merge conflict keeping main's five fetches and TOY-TRIG's NOTE_SHOT, all through `getPack`; its 'preparing' line
  names every pack still baking, with the longest elapsed and expected times. `_drop_lock` tolerates the reaper and a
  request removing the lock at the same moment (a PermissionError seen once in the pause test). The shared test
  server (`conftest.py`) now waits for every pack in `BACKGROUND_PARTS`, not only the lever's.
- Rework 12-17: the twin's own build warm-ups come first. `warm_after` starts the bake only once no build has
  warmed for `QUIET_S` (15 s); while any build of the twin service warms, the bake's process tree is suspended
  (psutil) and resumed after, and the 202 says `paused: the twin is loading build … first`. A bake whose server is
  gone is resumed by the next server that finds its lock (never left suspended). `stop()` kills the whole tree (the
  venv's python.exe is a launcher whose interpreter would otherwise outlive it). "Ready" now means the pack can be
  opened (a just-renamed pack was once unreadable for a moment: PermissionError in a test).
- Rework 12-17: `px2_twin/sims/toy_dynamics/lever_model.py` is back to main's version (the held-force batching
  of the first attempt is out, see Decisions): this branch no longer changes anything under core/twin/sims/effort,
  so it does not change any build key.
- Rework 12-17: `px2_twin/web/3d/conftest.py` + `checks/headless_dump.py` `wait_toy_pack`: the shared test server
  waits, after its builds, until it serves the default build's lever pack (202 while the warm-up bake runs; 1800 s
  limit), as `warm_run` does for a cold solve, so the Play tests' page limits (120 s, 300 s, unchanged) cover the page
  and not a bake. With a warm pack the wait is one request.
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
| lever bake, build already warm | 827 s per Play click, in the request, repeated per click (Gabriel's server, 12-16) | one bake per build, in the background from warm-up: same code, 337 s / 446 s / 594 s / 825 s recorded in packs' `bake_s` (merge and this worktree caches, 12-16, PC load varying); the first click waits only for what is left of it | measured |
| draw_force sweeps per bake | 16 | 16 (the 12-16 batching to 4, bit-identical, 452 s, is reverted: it changed every build key) | measured (counted) |
| pack values | in-request `get_pack` | the child runs the same `get_pack` with the same code (main's lever_model): the same pack; the reverted batching had also shown 0 differences outside `bake_s`, `build_hash`, `elastic_check.t_fields_s` | by construction / measured (12-16) |
| first answer to `toy_pack?part=lever`, empty cache | the whole bake (827 s), one more bake per click | 202 in 169 ms, 1 bake for 7 requests (test) | measured |
| other endpoints during a bake | mechanism_geometry pending 240 s+ (Gabriel's server) | run 1 of the first-use test (fake CPU-bound bake 25 s): latch_geometry 0.02 s; mechanism_geometry 41 s on its first call of that server (not compared with a pre-bake call; the test now times both once before the click) | measured |
| cold p2_pick warm-up (shared test server), after a build-key change | - | 670 s wall (run_build from 52 s to 723 s), PC at 90-100 % CPU, lever bake beside it at below-normal priority (rework probe 12-17): over the fixture's 600 s, hence the revert and the pause | measured |

Rework 12-18, first-use test with all five packs baked by the fake (25 s each, two stages: cocking/lever/trigger,
then latch/trigger_loads): Play on 54.1 s after the click, 5 bakes for 2 clicks + 1 request; mechanism_geometry
23.43 s before the bake, 10.08 s during; latch_geometry 0.03 s / 0.01 s (measured).

Run 4 of the first-use test: mechanism_geometry 30.59 s before the bake, 24.97 s during it; latch_geometry 0.01 s / 0.16 s (measured).

Remaining cost (not acted on, see ideas): the bake itself (elastic_check's 12 shot simulations ~40 %, the 14 held draw_force sweeps ~25 %, measured by cProfile 12-16). Batching the sweeps (done and reverted, bit-identical) and running the shot simulations on 4 processes would bring it to about 3 min; both touch sims code and so belong in a task that changes the build key anyway.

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
- `px2_twin/sims/toy_dynamics/test_lever_model.py`: 28 passed on the batched code (12-16); since rework 12-17 the
  package is main's again, nothing to rerun.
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

Rework 12-17, rehearsal of the orchestrator's merge state (scratch worktree = this branch merged with main, its
cache = main's p2_sized / p2_pick builds copied from the merge tree, no lever pack): both builds warm from disk in
about 90 s (the step that failed twice); the server's warm-up bake started at 04:15:02 and wrote
`p2_sized_559229…_toy_lever` in 1066 s (below-normal priority, PC at 90-100 % CPU; measured), the fixture's
`wait_toy_pack` then let the tests run: `test_toy_shell.py` all passed except `test_toy_warm_starts_the_lever_bake_once`
(its 60 s window held the new 15 s quiet start: the quiet start now applies only to a service that reports warm
threads, as the real one does; it passed alone, and with the fix) - Play's first-use test: preparing at the click,
Play on after 44.7 s (fake bake 25 s), 1 bake for 2 clicks + 1 request, mechanism_geometry 33.43 s during the bake
vs 34.98 s before, latch_geometry 0.05 / 0.02 s; `test_toy_lever.py` 3 passed. A second race found under load (the
lock outliving the pack by up to the 1 s pause poll) is closed: a ready pack drops its bake's lock at once.

Final targeted run, rework 12-17 (this worktree, one pytest at a time, 05:04-05:36, PC loaded):
`tests/test_line_endings.py` 4 passed; `px2_twin/web/3d/test_toy_lever.py` 3 passed; `px2_twin/web/3d/test_toy_shell.py`
8 passed, 2 failed under load, then both passed alone: `test_play_first_use_from_empty_toy_cache` (in the loaded run
mechanism_geometry took 51.8 s, longer than the 25 s fake bake, so the check found the bake over; alone: Play on
after 48.6 s, 1 bake, mechanism_geometry 36.44 s during vs 35.61 s before, latch_geometry 0.04 / 0.03 s) and
`test_bake_yields_to_twin_warm_ups` (alone: passed; hardened anyway: the pause now also suspends a process of the tree
that appears during it, the venv launcher's interpreter, and resumes every one it held; the three bake unit tests
pass after it). The rehearsal worktree `C:/PX2work/scratch/tpf_merge` (detached, ~30 MB cache) is left for the
coordinator to remove.

Rework 12-18 (after `git merge main`), complete targeted list, one pytest at a time (01:38-02:08):
`tests/test_line_endings.py` 4 passed; `px2_twin/web/3d/test_toy_shell.py` 9 passed (new
`test_dependent_pack_waits_for_its_dependency` included); `px2_twin/web/3d/test_toy_lever.py` 3 passed.

Rework 12-18 (second `git merge main`, a3417c8b): one conflict in `viewer.js` `enterPlayOnce`, resolved keeping this
branch's `progress` callback; main's TOY-SHELL-FIX move of `renderNow`/`animFullUpdate` under `PX2V.toy` is the same
code this branch had cherry-picked. Main's `p2_sized.json` gained the 190 gr bolt (BOLT-190), so the default build's
hash changed and the browser tests start from a cold build and a cold lever pack. Targeted list, one pytest at a time
(05:05-06:54, PC at ~65 % CPU from other agents): `tests/test_line_endings.py` 4 passed;
`px2_twin/web/3d/test_toy_shell.py` first run: the shared server's 600 s build warm-up ran out on the cold build
(1 failed, 3 errors in setup); rerun alone 9 passed in 2693 s (most of it the cold build and lever bake);
`px2_twin/web/3d/test_toy_lever.py` 2 passed, `test_play_lever` failed only on its batch timing (0.267 ms/frame vs
the 0.2 ms target, PC loaded) and passed when rerun alone. This branch does not touch the lever physics code.

Rework 12-18 (third `git merge main`, 422cdfcd): one conflict in `toy/mode.js` `enterPlay`: main (TOY-SHOT) added a
sixth pack, `part=bolt_rail`, fetched with the plain `getJson`; resolved by loading it through this branch's `pk()`
(202 'preparing' wait and progress line) beside the other five. `bolt_rail` stays out of `BACKGROUND_PARTS`: its bake
reads only the warm build's stow_kinematics, 0.018 s and 0.024 s (`manifest.bake_s` of the two packs in
`scratch/twin_cache`, measured), so in the request it cannot starve the server. Targeted list after the merge, one pytest at a time
(09:05-09:33): `tests/test_line_endings.py` 4 passed; `px2_twin/web/3d/test_toy_shell.py` 9 passed in 502 s;
`px2_twin/web/3d/test_toy_lever.py` 3 passed in 1174 s.

Rework 12-18 (fourth `git merge main`, debaed8c): one conflict in `viewer.js` `enterPlayOnce`: main (TOY-LOADS) added
`liveEffort` and `effortOn` to the `enter({...})` options, this branch added `progress`; resolved by passing all three
(`toy/mode.js` merged cleanly and reads all three). Targeted list after the merge, one pytest at a time:
`tests/test_line_endings.py` 4 passed; `px2_twin/web/3d/test_toy_shell.py` 9 passed (10:56-11:26, 1780 s);
`px2_twin/web/3d/test_toy_lever.py` 2 passed, `test_play_lever` failed only on its batch timing (best of three batches 0.250 ms/frame vs the 0.2 ms target, runs 0.58/0.28/0.25 ms) with the PC loaded; rerun alone it failed again by 0.8 % (0.2017 ms, runs 0.47/0.20/0.30, after waiting 444 s for the browser lock held by another agent); a second rerun alone (11:50-11:57, CPU ~35 %) passed. The timed loop is `t.core.step`; the merge changes no core or lever file (only `toy/loads.js` and `toy/mode.js` under toy/).

Rework 12-18 afternoon (fifth `git merge main`, 680974d3): the orchestrator's 13:07 and 13:28 runs failed only on
`test_play_lever`'s batch timing (0.344 and 0.240 ms/frame vs 0.2). One conflict in `viewer.js` `enterPlayOnce`: main
(TOY-2D) changed `endLive` to also reset the 2D live hooks; resolved by keeping TOY-2D's `endLive` and this branch's
`progress`. Targeted list after the merge, one pytest at a time (14:29-14:50): `tests/test_line_endings.py` 4 passed;
`px2_twin/web/3d/test_toy_shell.py` 9 passed (610 s); `px2_twin/web/3d/test_toy_lever.py` 2 passed, `test_play_lever`
failed only on its batch timing: 0.672 ms/frame best of three (runs 1.26/0.67/1.34 ms), every other check of the test
passed before it. The timed loop is `t.core.step`; this branch changes no file it runs (diff vs main: toy/mode.js
pack loading and onTarget, viewer.js, server/toy_bake), and no bake of this branch ran during it (packs warm,
"toy packs warm: … 0 s"; no toy_bake process found). The coordinator (12-18 14:2x) classes that 0.2 ms check as main's
load-sensitive check and is landing a temporary exemption for it under a new task, PERF-LEVER; it was not on main at
14:50, so this branch was not reworked for it (threshold untouched, rule 6).

Rework 12-18 15:38 (sixth `git merge main`, 65f950d4: the coordinator's TEMPORARY PERF-LEVER exemption of
`test_play_lever`'s frame-time assert, DESIGN_LOCK 'TOY-LEVER frame-time exemption'; merged cleanly, no conflict,
this branch edits nothing of it). Targeted list, one pytest at a time (15:38-16:00): `tests/test_line_endings.py`
4 passed; `px2_twin/web/3d/test_toy_lever.py` 3 passed (batch 0.181 ms/frame best of 0.208/0.181/0.234 ms, within
the unchanged 0.2 ms target, measured; printed, not asserted under the exemption); `px2_twin/web/3d/test_toy_shell.py`
9 passed.

## Next steps
None for this task. Outside it (ideas only): find why `mechanism_geometry` takes ~30 s per call on this PC.

## Decisions
- **Rework 12-18 (third merge): TOY-SHOT's `bolt_rail` pack goes through Play's waiting loader but bakes in the
  request.** Alternative: add it to `BACKGROUND_PARTS` (a child process per bake, and the first-use test's fake bake
  would need a sixth source). Not needed: its bake is 0.02 s on a warm build (measured), and Play only starts on a warm
  build; routing it through `pk()` still shows 'preparing' and the error text if it ever answers 202 or 500.
- **Rework 12-18: all of Play's packs in the background, with dependencies.** The merge with main brought
  TOY-TRIG's three more packs fetched at Play entry; the first-use test then timed out at its 180 s Play wait
  because latch/trigger/trigger_loads (and a cold cocking) baked inside requests. The earlier decision "only the
  lever in the background, the others bake in under a second" is disproved by their recorded bake_s (76-755 s).
  Chosen: the same baker for every part, a dependent part waiting for its dependency's single bake. Alternatives:
  one child per build baking all parts in sequence (simpler locking, but 25 min instead of ~16 min and a new job
  shape); letting the dependent child bake its dependency itself (two children baking cocking at once). Test
  edits are to this task's own tests only: the first-use test now gives the fake a real pack per part and checks
  one bake per pack; the two lever-only baker tests pin `BACKGROUND_PARTS` to the lever; a new test checks the
  latch waits for cocking's single bake. No threshold or wait changed. The first targeted run after the merge
  also failed with "p2_sized did not warm" (cold build key `62fa0bd8…` in this worktree's cache); main's builds for
  the same key were copied from the merge worktree's cache (this branch changes no build key), as the orchestrator's
  shared pre-warmed cache would.
- **Rework 12-17: targeted tests failed after merging with main ('p2_pick did not warm', twice).** Cause, read
  from the merge tree's cache and reproduced: main's own build keys (p2_sized `559229…`, p2_pick `53856c…`) were
  cached there, but this branch's `lever_model.py` batching is under sims/, so the merged code had new keys
  (`bc38d6…`, `fa0467…`): every build cold. The shared test server warmed p2_sized (written 03:30), its warm-up
  started the lever bake at 03:33, and p2_pick's cold run_build did not finish in the fixture's 600 s (no p2_pick
  file was written; the kill left a `.baking` lock whose processes were gone, taken over by design). Probe on the
  same merged code: p2_pick's cold run_build 670 s wall with the PC at 90-100 % CPU (the progress text's "about
  70 s cold" is old). Chosen: (1) revert `lever_model.py` to main's, so this branch changes no build key and the
  merged tree finds main's cached builds; the bake is back to its old length (337-827 s), which no longer blocks
  anything now that it runs once in the background; (2) the bake yields to twin warm-ups (quiet start, suspended
  while a build warms) so it never competes with one; (3) the shared test server waits for the lever pack before
  the tests (new `wait_toy_pack`, 1800 s), since on a fresh build key the Play tests' 120 s / 300 s page waits
  could never cover a bake of minutes; those waits are unchanged. Alternatives: keep the batching and raise the
  600 s warm limit (an existing limit: not mine to change); keep the batching and only pause the bake (the cold
  p2_pick build alone is 670 s under load, still over 600 s); move the batching outside sims/ by monkeypatching the
  bake child (fragile copy of audited code).
- **Cold lever pack in the shared test server (rework 12-16 23:07; since rework 12-17 the shared server waits for
  it itself, `wait_toy_pack`).** The first rerun after the cherry-pick timed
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
- **Batching kept bit-identical (12-16; reverted in rework 12-17, see above)** rather than vectorising the lever simulations (that would move numbers within
  TOY-LEVER-REF's tolerance and need a fresh audit of the stored analyses).
