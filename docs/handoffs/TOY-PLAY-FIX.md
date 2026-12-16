# TOY-PLAY-FIX: Play starts on the real twin server

## In plain words
Clicking Play did nothing because the server first had to compute the lever's tables (about 14 minutes of
calculation) inside the very request the page was waiting on, and every further click started the same 14 minutes
again, so the server stopped answering the rest of the page too. Now the server computes those tables once per build,
in a separate low-priority process, starting by itself as soon as the twin has loaded; a click shows "Play:
preparing…" at once (with how far the tables are), extra clicks join the same wait, the rest of the twin keeps
answering, and Play opens when the tables are there. The calculation itself is now about BAKE_AFTER instead of
BAKE_BEFORE, with the same numbers to the last bit. The Play link in More > Modes now reads "Play: drag the lever".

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
  PROFILE_LINE. `_probe_string` now keeps its results per rear-pin x in the bake's ctx (`probe_memo`), and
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
NUMBERS

## The one-off NaN lever (12-16, port 8799)
NAN

## Tests
TESTS

## Decisions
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
