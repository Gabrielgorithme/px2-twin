# Run 2 kit v2 — the architecture on one page (v2.1, audited & Windows-verified)

For whoever audits or launches this before the run. Originally written 2026-12-02 by Claude; hardened and Windows-verified (`31 / 31` self-tests passing) after pre-run efficiency & results audit. Raw Run 1 specs are preserved in `..\_archive_kit_v2_raw_specs\`.

## What it is

One Python process (`run2.py`, stdlib only, about 2,400 lines) on one PC. It starts headless agent sessions, one per piece of work (`claude -p`; the Antigravity CLI backend `agent_backend: "agy"` of 12-06/07 is kept in the code but unused since Run 3: `run2/AGY_PORT.md`), and does everything else itself in code: branches, serialized tests, CAD backups, audits' bookkeeping, merges, retries, circuit breakers, reports. There is no supervisor agent, no lanes, no request files, no board in git.

| Piece | Role |
|---|---|
| `QUEUE.json` | 19 tasks, frozen. Each: tier, mode, deps, optional `seed` (a Run 1 branch to continue), targeted tests, at most 5 acceptance lines, explicit `docs/handoffs/<ID>.md` producer/consumer pointers, and a pointer to its spec. |
| `specs\<ID>.md` | 16 small files: distilled live engineering constraints from Run 1's 477 kB board (`STR-03`, `TRIG-14`, `STR-08`, `TRIG-03`, `TRIG-CHK1`, `TRIG-CHK2` stripped of superseded/contradictory history and Run 1 boilerplate). |
| `DESIGN_LOCK.md` | Gabriel's decisions and the hard limits. The only place they live. |
| `CLAUDE_RUN2.md` | Becomes the repository's `CLAUDE.md`: rules every session reads (subagents restricted to heavy read-only `ops/` searches). |
| `prompts\builder.md`, `auditor.md` | One prompt per role, filled per task (`auditor.md` inspects `git diff main...HEAD` and `before_tip..HEAD` delta, skips redundant `{TESTS}` re-runs). |
| `selftest.py` | End-to-end tests of `run2.py` with stand-ins for `claude`, `agy` and the Antigravity app (T01-T55 on coord/agy, 12-06; the merge-speed tests add more). |

On disk at run time: `C:\PX2work\main` (the clone; `main` checked out), `C:\PX2work\wt2\w1`, `w2` (builder worktrees), `wt2\merge` (merge worktree), `wt2\hand_<ID>` (Gabriel's own tasks), `C:\PX2work\run2_state\` (state, logs, metrics, inbox, `STATUS.md`, `NEEDS_GABRIEL.md`; outside git).

## Life of a task

```
todo ──builder──> needs_audit ──auditor──> merge_queue ──merge + full suite──> done
  ^                    |  REWORK (round 1)        |  conflict / tests fail after merge
  └──── rework <───────┘<─────────────────────────┘
any step can end in needs_human (parked, with a card); merge_retry = tests timed out or main could not fast-forward
```

- **Priority dispatch:** `ready_now()` dispatches `merge_queue`/`merge_retry` -> `needs_audit` -> `rework` -> `todo`, breaking ties by transitive downstream fan-out so critical-path tasks (`STR-14`, `TRIG-23`) never wait behind leaf tasks.
- **Builder:** worktree prepared, branch `run2/<ID>` created from `main` (or from the task's `seed`), `before_tip` recorded, one session (prompts > 24 KB pass via temp file in `run2_state\logs\`). Leftover files are committed on the branch; missing `run2_result` JSON block or seeded no-op (`after_tip == before_tip`) triggers rework; `ops/` edits are blocked. Then the targeted tests (serialized behind `TEST_LOCK`).
- **Auditor** (Tier 2 and 3): a fresh session on the same branch, inspecting `git diff main...HEAD` and `before_tip..HEAD`, told to block only on a wrong part, a wrong number, an unsafe mechanism, a mislabelled/unproven fact, or a protected-path edit (`run2/`, `CLAUDE.md`, `.gitattributes`, `ops/`). Audit files (`ops/audits/<ID>.<n>.md`) and established facts (`docs/established/<ID>.md`) are committed **only in `wt2\merge` after merge tests pass**, never left stale on a branch that failed merge.
- **Merge:** in `wt2\merge`, merge the branch into `main`'s tip, run targeted tests + the **full suite on every merge** (`full_suite_every: 1`, serialized behind `TEST_LOCK`). Only if green does `main` fast-forward. The full suite runs as `suite_shards` (default 4) pytest processes at once, test files balanced by the seconds measured last time (`run2_state\suite_durations.json`, seeded from `run2/suite_durations_seed.json`); one BLAS thread each (`omp_threads` / shards, or `suite_shard_threads`); any shard failing or timing out fails the suite. `suite_shards: 1` is the old single process. Tests must not write shared fixed paths (use `tmp_path`): other test files run at the same time. `main` is never reset.
- **Merge train (`merge_train_max`, default 4; 1 = one task at a time):** the audited tasks waiting for the merge worktree are merged onto `main` together, each with its own `run2(<ID>)` merge commit, targeted tests and audit file, and the full suite runs **once** for all. Green: `main` fast-forwards past all of them. Red: the failing test files are rerun on main + first task, + second, ...; the first step that fails, and fails again when its failing tests are run alone (both test locks held, as `targeted_retry_alone` does; a pass there is logged as load-sensitive in `run2_state\load_sensitive.jsonl` and the search goes on, 12-17, T86), names the task, which alone goes back to rework (same note as before, plus one line saying it was found in a train); the others are tested again without it, at once and on their own: a task that arrived meanwhile is not added to that retest (12-17, T88). No clear culprit (flaky test, timeout): the first task is tested alone, as before. A task that conflicts with, or whose targeted tests fail on top of, a task ahead of it in the train is not judged: it waits and is judged against `main` in the next train, where it goes first (`MERGE_FRONT`, in the order the tasks were put off; 12-17, T87). **Docs-only tasks merge alone (12-17, T87):** a task whose branch changes only files under `docs/` or `.md` files outside `run2/` and `tests/` never rides in a train of code tasks; it gets its own train and takes the light path (the tests its files trigger, `light_merge_tests` below) even when its paths are not in `light_merge_paths` (a root `README.md`, a PNG under `docs/cards/`). The log says `light merge of <ID>: docs only (...)`. Statuses are unchanged (`merge_queue` / `merge_retry`); `live.json` gains `merge: {train, waiting, phase, since}`.
- **Light merge (`light_merge_paths`, default `["docs/**/*.md", "data/cad_snapshots/classification.json", "new:data/cad_snapshots/**"]`; `[]` = off):** when every branch of a train changes only files matching these globs (`**` crosses folders, `*` does not, `new:` = only files the branch adds), the full suite is replaced by: the tasks' own `tests`, `LIGHT_MERGE_ALWAYS` (`tests/test_line_endings.py`, `tests/test_twin_ui.py`), the `LIGHT_MERGE_READERS` of the folders changed (snapshot folder readers: `test_drift`, `test_drift_classification`, `test_twin_fixes`, `test_validation`), and every test file under `px2_twin/` or `tests/` whose text names a changed file. Built for SolidWorks tasks, whose branches only add a snapshot, its `classification.json` line and the docs. Editing an existing snapshot is never light (the sims read them by name). One train with any other path runs the full suite, exactly as before. The log says which path was taken and why (`light merge of ...` / `full suite for ...`); a failing light test sends the task to rework like the full suite ("light merge tests"). A light merge does not mark `main` green (`green_sha`), so the preflight still asks for a full suite. A test that starts reading one of these folders as a whole (glob, listing) must be added to `LIGHT_MERGE_READERS` in `run2.py`.
- **Shards by free memory (`suite_shards_max`, default 0 = fixed `suite_shards`):** when set, each full suite picks its number of processes. Free commit is the hard limit (MemoryError comes from it) and the only thing that takes the number below `suite_shards`: one shard per `suite_shard_commit_gb` (2) above `suite_commit_reserve_gb` (6). Free RAM (`suite_shard_ram_gb` (1) a shard above `suite_ram_reserve_gb` (1)) and idle cores are soft and only limit going above `suite_shards`, up to `suite_shards_max`: n = max(min(suite_shards, commit), min(max, commit, RAM, cores)), at least 1. The summary line gives the numbers and which limit decided. Fewer shards than `suite_shards` stretches `suite_timeout_s` in proportion.
- **The PC sets the spread (`suite_follow_machine`, 12-30; `run2/machine.py`):** a PC with at most 12 threads keeps every `suite_*` value of QUEUE.json. A larger one gets its own: up to half its threads as shards (limited by memory), one BLAS thread each, `suite_browser_shards` shards for the browser files, each with its own app server and browser (`PX2_BROWSER_SLOTS` opens the browser lock that far; `test_perf` and `test_toy_perf` still take the whole lock), longer background chunks (`full_bg_chunk_s`: with 480 s each long file is a chunk of its own on one shard), the toy packs baked by `suite_toy_jobs` processes before the shards when they are cold, and `nightly_spread` (the nightly-only tests in shards, then the two frame-time files alone). Same tests either way. `python run2/coord/bench_tests.py --save` on an idle PC measures the best numbers (5 to 10 min) into `run2_state/machine_tuning.json`, which counts only on that PC; delete it to undo. `python run2/machine.py` shows what this PC gets.
- **Twin caches per suite run (`suite_twin_cache` and `suite_fresh_builds`, default true):** each full suite gets its own empty temp folder for engine nodes (`PX2_TWIN_NODE_CACHE`, `px2_twin/core/node_cache.py`: `suite_twin_cache`) and for `run_build` results (`PX2_TWIN_CACHE_DIR`: `suite_fresh_builds`), shared by its shards and removed at the end: the same solve is computed once per suite, and never read from a result an older version of the code left in `scratch/twin_cache`. Test files that patch anything (`monkeypatch`, `mock`, `setattr`) never use the shared nodes (root `conftest.py`). Details and measurements: `docs/run2/FASTMERGE.md`.
- **Main is pre-warmed after each merge (12-17, T90).** When the suites read the persistent build cache (`suite_persist_builds` with `suite_fresh_builds`) and `suite_prewarm_builds` is set, every merge to `main` starts the same pre-warm (`prewarm_builds`, `TwinService().warm`) for main's new tip, in its own worktree `wt2\prewarm` (detached at that commit), writing `run2_state\twin_build_cache`, with its own throw-away node cache. It runs in the background at BELOW_NORMAL priority, at most one at a time (a merge during one leaves only main's newest tip to warm after it), and never holds the merge pool: nothing waits for it, its result is only logged (`twin pre-warm of main <sha>: ok in N s (...)`). build.py's key is unchanged: the next merge, or the browser tests' app server, simply finds main's builds on disk when its code did not change them. At the end of the run a pre-warm under way is stopped. `merge_prewarm: false` turns it off.
- **Targeted runs can share the pre-warmed builds (12-17, T94; off by default).** With `targeted_shared_builds: true` in the queue settings and the pre-warm on, a task's targeted tests (and their retry alone, and an unsharded merge suite) get `PX2_TWIN_CACHE_DIR=run2_state\twin_build_cache`, the folder the pre-warm fills and the sharded merge suite already reads, instead of their worktree's `scratch\twin_cache` (often cold in `wt2\merge`). A branch that leaves build.py's key unchanged then finds main's builds warm. Readers at once are safe: the key hashes the twin's code (core, twin, sims, effort) and inputs; build.py writes through a per-process temp file and `os.replace`; a `.claim` file makes one process compute a key while the others wait (at most 300 s, then they compute it themselves). Costs to know: a targeted run can wait up to 300 s on a build the BELOW_NORMAL pre-warm is computing; a targeted run killed mid-build leaves a claim that makes the next reader of that key wait 300 s once (claims over 1 h are pruned); and with the variable set, two timing asserts are skipped in the targeted gate as they already are in the merge suite (`tests/test_golden.py` slider_beam < 100 ms, `tests/test_twin_api.py` 30 s / 1 s), which is why it is off until the coordinator turns it on.
- **Gabriel's own tasks & re-runs:** `hand <ID>` gives him a worktree, `submit <ID>` sends his branch through the same audit and merge, `done <ID>` marks any task done without merging anything (for `mode: manual` tasks, or work already on `main`), `unblock <ID>` resumes parked tasks (returning audit outages to `needs_audit`), and `reopen <ID>` resets a finished task if upstream assumptions change.
- **SolidWorks tasks** (`needs_sw`) run only when started with `--cad`, one at a time, and are the only sessions given `--add-dir` to `C:\Users\gabri\OneDrive\PX2`. `run2.py` automatically zips CAD folders + root `.SLDASM`/`.SLDPRT`/`.SLDDRW` files to `_backups\` before every `needs_sw` builder, and **halts all remaining `needs_sw` tasks** if any CAD task parks (`needs_human`). The check for SolidWorks lock files (`~$*`, `cad_lock_files`) skips every folder whose name starts with `_archive` (12-17, T91): an archived lock file is not an open document. `CAD-Z` depends on `GAB-EDITS` and `BAL-04`; `CAD-E` runs last after `CAD-Z`.

## Run 3 (coord/run3, 12-08): long sessions, handovers, quick merges

Run 2's main waste was the hard kill at `task_timeout_s` (90 min) while an agent waited on a solve or a background
test, and the rework that followed it. Run 3 is all Claude (`agent_backend: "claude"`).

- **Budget, ceiling, stall.** `task_timeout_s` / `audit_timeout_s` are now the *budget* told to the agent (the
  prompt gives the minutes and the clock time it ends). The process is killed only at `task_ceiling_s` /
  `audit_ceiling_s` (3 h / 1.5 h), or after `stall_s` (45 min) with no sign of progress: no file changed in the
  worktree, no line added to the session transcript (`~/.claude/projects/*/<session>.jsonl`) and no background task
  output (`%TEMP%\claude\*\<session>\tasks`). While a file matching `busy_globs` exists (a request in the Winder
  queue `fe_cache\_winder_queue\req_*.json`) the session counts as busy: a long solve is never a stall.
- **Wrap-up instead of loss.** A stopped session is resumed (same Claude session id, `--resume`) with
  `prompts/wrapup.md` for `wrapup_timeout_s` (15 min): commit, write `## Next steps` in the handoff, answer with a
  result block. If the transcript already holds a result block (the agent answered, then waited on a background
  task), it is read from there and nothing is lost.
- **`continue` is a handover, not a failure.** A builder may answer `"status": "continue"` with `"next"` when the
  task needs another session; the next session is told to read `## Next steps`. A timeout or stall counts the same.
  Handovers do not count as pre-audit failures; after `max_continues` (3) in a row the task parks with the options
  "split it / narrow the acceptance / unblock for more sessions".
- **Per-task effort.** A task may set `effort` / `audit_effort` (`low` ... `max`), passed as `--effort`.
- **Quick merges (`merge_quick_marker`, `"not slow"`).** `tests/slow_tests.txt` (written by `tools/slow_tests.py`
  from a timed suite run's JUnit files, editable by hand) lists the slowest tests; the root `conftest.py` marks them
  `slow`. Affected merges and the non-periodic full suite run `-m "not slow"`; the task's own targeted tests, Tier 3
  trains and the periodic full suite (`full_suite_every`) run everything, and only that full run marks `main` green.
  A full run that fails first reruns the failing files on `main` alone: files already red there are not blamed on the
  train (the train merges if nothing else fails), and are written to `run2_state\MAIN_RED.md` and `main_red` in
  `state.json` until a green full run clears them. Runs with a marker keep their own file times (`suite_durations_quick.json`, seeded from `run2/suite_durations_quick_seed.json`) to split the quick runs.
- **Full suite in the background (`full_suite_background`, 12-09).** Measured 12-08/09: the periodic full suite took
  70 to 100 min a run (often one shard, for lack of free commit), blocked the train each time and filled about 12 of
  21 hours. With the setting on, no merge runs it: every merge is a quick one (`full_suite_every` and `-m` are
  ignored for gating). A thread runs the whole suite on `main` in `wt2\full`, in chunks of about `full_bg_chunk_s`
  (480) serial seconds of test files, longest first, each started only when no train, waiting task or test run
  needs the tests (TEST_LOCK free, nobody waiting for it): a merge waits at most one chunk. A failing file is run
  again alone (load-timed tests pass there and are logged as load-sensitive); red again, it marks main red
  (`MAIN IS RED ... background full suite`, `MAIN_RED.md` names the commits since `green_sha`). A file on the red list
  that passes again is taken off it. A cycle with nothing red sets `green_sha` and resets `merges_since_full`; a new
  cycle starts whenever main has moved. Progress in `live.json` (`full_bg`) and `state.json` (`full_bg`). A run
  without `--stay` ends only after the cycle of the last main. Selftests T69, T70.
  **Red first (12-10).** `state.json` keeps the main each red file was last judged on (`main_red_at`). When main has
  moved since, the next chunk of a cycle under way runs the red files alone on the new main before the walk goes on:
  a pass takes the file off the list (`background full suite: <file> green again on main <sha>`), a fail keeps it red,
  judged at the new main, and it is not run again until main moves again. A new cycle runs the red files first.
  (12-10: two red files fixed at 10:43 and 11:10 stayed listed until 20:47, the end of a 13.5 h cycle.) Selftests
  T71 to T73.
- **Faster passes (coord/faster, 12-15).** Measured 12-09 17:41 to 12-15 10:33 (136 h of run, 232 builder sessions,
  all transcripts): the model worked 38 of 218 builder hours, about 140 h were spent waiting on tests and background
  scripts; 67 of 232 builder passes were first passes; from a builder's end to its merge took a median of 56 min with
  the worker held. Five settings, all off by default, each with a selftest:
  - `targeted_retry_alone` (T74): a targeted test that fails or times out, before audit or at merge, is run again
    holding both test locks; only a second failure sends the task back (note "Failed twice"). A pass is logged in
    `run2_state\load_sensitive.jsonl`. Two load-timed browser tests (`test_fe_tex_browser_selftest`,
    `test_perf_harness_desktop_and_phone`) caused all 30 "targeted tests fail before audit" passes and at least 14
    of 25 merge failures of the week.
  - `merge_quick_budget_s` (T75): `tests/slow_tests.txt` dated from 12-08 and the quick runs had grown from about
    1300 s to about 7000 s of measured test time. Every sharded run now writes per-test seconds to
    `run2_state\test_durations.json` (`f`: a run with every test, `q`: a quick run; both are the whole JUnit time, so
    with the file's shared set-up on whichever test ran first; `fo` / `qo`: the test's own time, from the root
    `conftest.py`; on the row of a file, `fs` / `qs`: its shared set-up). A test counts with the smallest
    of its times, the set-up counts for the budget and for no test (M05: until 12-30 each test that paid the set-up was
    listed in turn, until its whole file was out). At most every `slow_refresh_s`, the slowest tests not in
    `tests/slow_tests.txt` are listed in `run2_state\slow_tests_auto.txt` until the rest fits the budget (never one
    under `slow_min_test_s`); the root `conftest.py` marks that list slow too (`PX2_SLOW_EXTRA`, set for every test
    run of the orchestrator). They still run in the background full suite and as a task's own targeted tests. The
    log says "slow list refreshed: ..." when it changes. A file out of the quick runs as a whole comes back only when
    its longest measured set-up (`cold`, its last 20) fits what the other files leave of the budget. A full round keeps
    on this PC, away from Winder and GitHub (they report no test times), about `slow_measure_here_s` seconds of files
    whose listed tests have no own time yet; a listed test never timed outside quick runs stays listed. `slow_never` lists node ids or files that must stay in the quick runs; to start over delete the two files.
  - `merge_frees_worker` (T76): a task that reaches `merge_queue` leaves its worker; the loop merges it from a merge
    pool ("Merging X (merge_queue), no worker held", `live.json` shows it with an empty `wt`) and the worker builds
    the next task. More builders then run beside the merge tests: watch memory, and turn it off if it starves.
  - `merge_skip_rerun_targeted` (T78): in a train of one task, the task's own whole test files, just run in full on
    that merge, are left out of the affected run (`LIGHT_MERGE_ALWAYS` files always run).
  - `cad_snapshot_tests` (T77): a branch that touches `data/cad_snapshots/` or `data/cad_exports/` gets these tests
    with its targeted tests before audit. Also T77: a file a builder wrote under `facts_dir` is put back as on main
    in one commit on its branch, with no builder pass (four merge failures of `test_twin_ui.py` in the week).
  The builder prompt (rule 5) and `CLAUDE.md` now tell builders to iterate on single tests or `-m "not slow"`, to run
  the full targeted list once at the end, one pytest at a time, and to rerun a load-timed failure alone first.
  Handovers were 83 of 232 passes (median 14 min before the first edit of the next session): with a 90 min budget
  and tests filling it, raise `task_timeout_s` (150 min suggested, ceiling 180).
- **Progress-aware test deadlines (`progress_timeout`, coord/progress-timeout 12-15; off by default).** At a
  deadline the run itself puts on a test run (targeted tests, the retry alone, affected / quick / full suite shards and
  their collection, the browser flake retry, the background suite's collection, the twin pre-warm) the process tree
  (pytest and its children, headless browsers included) is watched instead of killed: CPU time up by
  `progress_timeout_cpu_s` (5) or any new output within `progress_timeout_idle_s` (180) moves the deadline by
  `progress_timeout_slice_s` (300), logged `timeout extended: <what> still progressing (cpu +X s, output +Y B), now
  T s of <cap>`, up to `progress_timeout_max_factor` (2.0) x the original budget; nothing for the whole window is a
  real timeout (`hung: no CPU or output for N s`), and reaching the cap is one too. A test run that finished only
  thanks to an extension is added to `run2_state\load_sensitive.jsonl` (`first: "timeout"`, `extended_s`, `rc`); its
  verdict is its own. Tests' own waits, `merge_quick_budget_s` and the slow lists are untouched. Sessions keep their
  own `task_ceiling_s` / `stall_s`. Selftests T80 to T83.
- **Leftover processes are killed after a clean exit too (12-17, T92; was known gap 2).** While a process the run starts (sessions, test runs, pre-warms: `run_proc`) is running, the run notes its descendants by parent links, as `taskkill /T` finds them (0.5 s and 3 s after the start, then every 15 s; psutil). When it ends, normally or not, what is still alive of that tree (a process seen in it, same pid and start time, or a child of the root or of one of those, alive or exited, never a reused pid) is killed, each process alone after checking its pid and start time (`taskkill /T` took 37 s a call on the busy PC), and logged `... killed what was left of its tree: msedge.exe 1234, ...`. Only that tree: nothing outside it, and never SolidWorks (`SLDWORKS.exe`) or anything below it. Limit: a process started through a parent that lived less than about half a second and was never seen is not found (a Windows job object was tried: the venv's `python.exe` launcher takes its children out of it). Needs psutil (the px2-twin venv has it); without it nothing changes. Timeouts and stops still kill the tree with `taskkill /T /F` first, as before.
- **FE studies in `data/fe_fields/manifest.d/<TASK>.json`** so parallel FE tasks never edit one manifest
  (`tools.fe.manifest_entries`; a part and load case registered twice is refused).

## Sessions, hooks, audit tiers and questions (run audit 12-21, package P-C; selftests C01 to C05)

- **Rework resumes the builder's own session.** After a REWORK verdict, targeted tests that fail after "ready", a
  missing result block, a protected-file revert or a hidden CAD refusal, the next builder pass runs
  `claude --resume <its session>` in the same worktree with a short "Rework — <ID>" message (why, the notes, fix and
  answer), instead of a cold start (median 13 min to the first edit). Fresh session instead, logged
  `fresh builder session, not a resume (why)`, when: the pass lands in another worktree, the transcript is gone, its
  context is above `resume_max_context` (240k), or the note changed since (a handover, an unblock, a reopen). A
  resume that fails is tried once and replaced by a fresh session. `continue` handovers and needs_human answers
  still start fresh. `builder_resume: false` turns it off. Metrics rows carry `purpose`: build / rework / wrapup / audit.
- **Worker hooks** (`run2/hooks/`, passed with `--settings run2_state/worker_settings.json`, `worker_hooks: false`
  turns them off; they fail open). `pytest_budget.py`: a session's pytest time is capped at `test_budget_min` (20;
  a task's own `test_budget_min` wins; 0 = no cap; a resumed session gets the budget again on top of what it used);
  a builder may not run its whole targeted list (two or more files; run2 runs it after "ready"). Each refusal tells
  the agent to run the single tests of the files it changed. `protect_paths.py`: no Edit/Write under
  `protected_paths`, `facts_dir` or `frozen_paths` (globs, default `**/frozen_*`, `**/cad_baseline*`,
  `**/2026-11-29_baseline.json`, `docs/ballistics/**/*_frozen_2026_11_29*`), with the rule named. `frozen_paths`
  are also checked after the session like `protected_paths` (kept apart so a QUEUE.json `protected_paths` keeps them).
  Background pytest runs and shell writes are not seen by the hooks.
- **`CLAUDE_CODE_PROMPT_CACHE_TTL=1h`** is set for every session (`prompt_cache_ttl`, "" = Claude Code's default).
  Every session also gets `PX2_TEST_TERSE=1` (short pytest output), needs_sw sessions `SWMCP_SESSION_TAG=<ID>` (the
  SolidWorks MCP call log), and a session on Winder's read-only lane (`session_env` `WINDER_SW_READ_ONLY=1`) gets
  `--disallowed-tools <local_sw_mcp>` (`mcp__solidworks`): it cannot reach this PC's SolidWorks.
- **No test started near the ceiling (TRIG-INSERT 12-21).** The pytest hook refuses a new run when less than
  `long_test_guard_min` (15) minutes are left before the session's ceiling, and a resumed builder is told its stop
  time, the last time to start a test file, and the targeted tests already passed on its commit. (Chosen over letting
  a test outlive the ceiling: simpler, and the session ends on time.)
- **Pre-audit targeted runs leave out `pre_audit_marker` ("not nightly").**
- **Pass with a minor fix (Gabriel 12-21).** An auditor commit on a PASS / PASS-WITH-NOTES is kept when it is a minor
  text fix (`auditor_fix_check`): at most `audit_text_fix_lines` (10) added and removed lines, only in .md/.txt/.rst
  files or comment lines of code, or a test file of the task's list renamed as is (then the targeted tests run once
  more before the merge); never a protected, frozen or `facts_dir` path, an added or deleted file. Logged and counted
  in `metrics.jsonl` as role `audit_text_fix`. Any other auditor commit is set aside (`refs/run2-kept/<ID>-auditN`)
  and the verdict becomes REWORK, with a blocker that points at the kept commit.
- **Escalated again:** the earlier answer file moves to `questions/archive/` so it cannot answer the new question.
- **Guards before merge.** `test_weakening_flags`: a skip / xfail / deselect added, a tolerance or assert bound
  whose number changed, an assert removed in test files. It never blocks: the flags go to the auditor's prompt
  (`{GUARD_FLAGS}`, appended when the template has no slot), force the full audit tier, and for Tier 1 go to
  `FOLLOW_UPS.md`. `hidden_cad_refusal`: a `data/cad_sync/pending/` file deleted, moved or closed by hand, or a
  refusing cad_sync record left in `audit_out/` or `scratch/` during the session sends the task back (not merged).
  A needs_sw session after which a file listed in `run2/frozen_cad.json` (NutV2; read live) has another SHA-256 parks the task.
- **Audit tiers (`audit_tiers`, off by default; the lead's measured trial).** A Tier 2 task whose changed files all
  match `audit_auto_paths` (twin UI js/css/html, docs .md, tests, run2/coord), that records no facts, adds no number
  with a unit to a .md file, is not needs_sw and has no guard flag, merges on its tests with no auditor
  (`audit_verdict: SKIPPED-AUTO`). Anything else, Tier 3 and a spec field `"audit": "full"` get the full audit.
  **Re-audit skip (`reaudit_skip`, on):** after a PASS, a branch that since only merged main cleanly or changed
  `reaudit_skip_paths` (tests, tools minus `reaudit_never_paths`), with the same facts and no new guard flag, keeps
  its passed audit; never after a reopen. Every skip is logged `audit skipped (...)` and appended to
  `run2_state/audit_skips.jsonl`, so the pilot can count escapes.
- **Audit notes by severity.** A note is `{"severity": "follow_up" | "info", "text": "..."}` (a plain string counts
  as follow_up). Follow-ups go to `run2_state/FOLLOW_UPS.md` (`- [ ] `ID` (time, audit round N note): text`), which
  the coordinator's watch reports; info notes stay in the audit text (`ops/audits/<ID>.N.md`). Nothing goes to
  IDEAS.md from audits any more (builder ideas still do).
- **Metrics** (`metrics.jsonl`): tokens are whole-session totals from `modelUsage` (or summed from the transcript for
  a killed session): `tok_in`, `tok_cache_r`, `tok_cache_w`, `tok_out`; `turns` = API replies in the transcript
  (`turns_cli` = claude's num_turns, last process turn only), `tool_calls`, `subagents`, `test_s` (pytest seconds the
  hook timed). Optional result-block fields `test_minutes` and `subagents` are kept in state as `reported`.
  `run2.py scorecard [--last N]` prints the baseline's headline numbers for the last N finished tasks.
- **Prompt fields** run2 fills: `{LOCK_LINES}` (the spec's `## Lock lines`: each `run2/lock/<file>.md` with a search
  term in backticks or quotes becomes the matching decision-log lines; default "None beyond the standing rules"),
  `{TEST_BUDGET_MIN}`, `{GUARD_FLAGS}` (auditor).

### Questions to Gabriel (`escalate --option --picture`, the asker's protocol)

`run2.py escalate <ID> --note "<question in his template>" --option "<recommended> (Recommended)" --option "<other>"
[--option ...] [--picture <png>]` (2 to 4 options, recommended first; the picture is copied beside the question). For
a parked task it writes `run2_state/questions/<ID>.json` and, as before, marks the card for Gabriel:

```json
{"id": "TRIG-X", "status": "open", "asked_at": "2026-12-21T12:00:00+01:00",
 "question": "Are you okay for changing part X and dowel Y, for purpose Z?",
 "options": ["Yes, ... (Recommended)", "No, ..."], "recommended": 0,
 "picture": "C:\\PX2work\\run2_state\\questions\\TRIG-X.png", "card": {"question": "...", "recommendation": "..."},
 "answer_file": "C:\\PX2work\\run2_state\\questions\\TRIG-X.answer.json"}
```

The asker (or the dashboard's Answer button) writes the answer file, whole (write a `.tmp` and rename), then runs
`run2.py answer <ID>` (`run2.py answer --all` applies every waiting answer):

```json
{"id": "TRIG-X", "option": 0, "text": "optional free text, verbatim", "answered_at": "2026-12-21T12:01:00+01:00", "by": "gabriel"}
```

`option` is the index in `options` (null for a free-text answer). The recommended option becomes the unblock note
verbatim (`Gabriel decision: <option> (<text>)`) and the question's status becomes `applied`. Any other answer sets
`needs_coordinator` and logs `QUESTION_ANSWERED <ID>: not the recommended option ...` for the coordinator to apply.
Both events go to `run2_state/questions.jsonl` (asked / answered, with times).

## Changing the plan while the run is live (coord/flex, 12-03)

No restart is needed to change the queue or to take a task by hand:

- **Queue hot reload.** The live run re-reads `QUEUE.json` when the file changes (it waits until the file has been still for 2 s). It checks it like at startup (fields, duplicate ids, unknown deps, **dependency cycles**, seeds of new tasks); an invalid file is reported in `STATUS.md` ("The last change was refused") and in `live.json`, and the run keeps the queue it had. A valid file is adopted: new tasks appear, and the title/spec/acceptance/deps/mode/tier/model of every task that is **not running** change. A running task keeps the definition its session started with and takes the new one when the session ends. `settings` changes still need a restart, except `workers_live`.
- **Live worker count (`workers_live`, coord/liveworkers 12-15; absent = the `--workers` / `max_workers` count of the start, fixed as before).** When set in `settings`, it is the number of builder slots, re-read at every reload and clamped to 1..6 (a value that is not a whole number is a refused change). Raising starts the next tasks at once in new worktrees `wt2\w<i>`, made like the others at their first task; lowering never stops a session: nothing is dispatched until fewer sessions run than the new count, and then only to `w1`..`wN`. Merges from the merge pool (`merge_frees_worker`) hold no slot. The log says `workers now N (was M)`; `live.json` `workers` is the current count. Selftest T79.
- **Small snags (RUN-SMOOTH 12-23; all count from the next restart).** `merge_gather_s` (default 120, 0 = off): a train leaves once its oldest task has waited this long, so tasks that become ready together share one test run; never when one is urgent, the train is full, its first task is docs only, or no other task is being tested, audited or queued to merge. `sw_start_again_s` (default 240, 0 = off): a second wait for a SolidWorks that did not answer within `sw_start_timeout_s`, before the task is parked. The test files that failed the last merge run of a task sent back go first, alone; the whole set still has to pass. At a start, slots `w<i>` still on a `run2/` branch commit what is uncommitted there and let go of it; a slot whose session is still alive, or whose files cannot be committed, keeps its branch and the log says so. `needs_sw` changed to `none` on a running task frees the SolidWorks lane at the reload. `start_run.ps1` holds the number of the shell that started it (`coord/hold_parent.ps1`), so a Git Bash `timeout` or `kill` elsewhere cannot reach the run through a reused number (the likely 12-23 08:48 death). Selftests T121 to T132.
- **Hold / release.** A hold or release for a task that is not in QUEUE.json yet is kept until it arrives (7 days at most). `run2.py hold <ID> --note "why"` keeps a task from being dispatched (its status does not change; a running session is not touched); `run2.py release <ID>` lets it go. Held tasks are listed in `STATUS.md` and are not counted as asks in `NEEDS_GABRIEL.md`.
- **Built outside the run (`hand`).** `run2.py hand <ID> --note "coordinator agent: <what>"` prepares `wt2\hand_<ID>` (branch `run2/<ID>`) and gives the task the status `hand`: visible in `STATUS.md` and the dashboard, never dispatched (any mode, `auto` included), and a `needs_sw` task in `hand` reserves SolidWorks only while it can really be built: its deps are done and its branch is checked out (so a hand task never blocks what it waits for: no deadlock). `run2.py submit <ID>` then sends the branch to audit and merge as before; it checks everything first (not running, not done, commits ahead of `main`, nothing uncommitted) and frees the worktree last, so a refused submit changes nothing. `hand` refuses a task that is running or done. At startup, a `todo`/`rework` task whose branch is checked out in its `wt2\hand_<ID>` is marked `hand` automatically (built by hand before this version); a `done` or `needs_human` task is never switched.
- **The run waits for hand-built tasks.** It no longer stops when nothing is ready while a task is in `hand` (its `submit` is coming); `run --stay` keeps it alive in every idle case until `run2.py stop`. When it goes idle it notifies once ("nothing more can run without you"), and again only if the picture changes.
- **Inbox commands wait instead of being dropped:** an order for a task the live run does not know yet (added to `QUEUE.json` after it started) is applied after the reload that brings the task; an order for a running task (`done`, `unblock`, ...) is applied when its session ends (`hold`/`release` apply at once). Waiting orders are listed in `STATUS.md`. A waiting order is dropped after 24 h, or when its task is still not in the queue read after the order was given: moved to `inbox\dropped\` and logged in `inbox_dropped.log`.
- **SolidWorks is free while a task only merges.** A `needs_sw` task holds SolidWorks while it is built and audited (the auditor checks the CAD), not while its merge runs the tests: the next SolidWorks task may start. A merge that fails sends the task back to rework, and it takes SolidWorks again only when it is dispatched again; two SolidWorks builders never overlap.
- **A malformed `QUEUE.json` never stops the live run:** any error while reading or checking it is a refused change.
- **`run2_state\live.json`** (written every loop) says what the run is doing: pid, workers, `--cad`, running tasks with their worktree and start time, who holds SolidWorks and what halts it, the queue in use and the last refused change, waiting inbox orders. The dashboard reads it.

## New run (Gabriel 12-21: finished tasks are history)

`python run2/run2.py new-run --name "Run 4" [--old-name "Run 3"] [--apply]`, on a stopped run only (refused while
run.lock is held; dry run without `--apply`). It moves every task of QUEUE.json to `run2/queue_archive/<old>.json`,
leaves QUEUE.json with its settings, a `"run": {"name", "started"}` header and no task, and moves the per-task state
(state.json's tasks, questions/, cards/, STATUS.md, NEEDS_GABRIEL.md, FOLLOW_UPS.md, MAIN_RED.md, pending inbox
orders) to `run2_state/_archive/<old>/`. Nothing is deleted. A dep on an archived id counts as done (run2 moves it to
`deps_archived`); an unknown id is still an error, and a new task may not reuse an archived id. metrics.jsonl and the
logs keep going: this run's rows are those at or after `run.started`; live.json carries `run`.

## Scheduling (audit 12-21: the run was bound by its dependency chain)

### QUEUE.json task fields for scheduling (all optional; `run2/coord/queue_lint.py` checks a queue)

| Field | Values (default) | What it does |
|---|---|---|
| `est_h` | agent-hours expected, >= 0 (0) | When `priority` is not set, the task's critical-path hours are computed: its `est_h` plus the longest chain of `est_h` of the tasks waiting on it. So a queue with estimates orders itself. |
| `priority` | hours of critical-path work behind the task, a number >= 0 (from `est_h`, else 0) | Overrides the computed hours. First in the dispatch order (then stage: merge, audit, rework, new; then tasks downstream; then file order). In the merge queue a task with a priority or with tasks depending on it goes first and **alone** (no heavy car can slow it or throw it out). Set the order with `priority`; keep `hold` for real conflicts (81 holds in Run 3 left workers idle 46 worker-hours). |
| `needs_sw` | `none` / `read` / `draft` / `edit`, or the older `false` / `true` (`none`) | `edit` (= `true`): edits Gabriel's CAD, this PC's SolidWorks only, one task at a time, CAD backup first. `read`: reads the CAD and saves nothing: it gets **Winder's SolidWorks** (one task at a time, through `coord/winder_sw.py job-copy` / `fetch`, `WINDER_SW_READ_ONLY=1` in its environment) when Winder is reachable (the tunnel's local address `winder_sw_addr`) and not marked away (`winder_away_file`, the FE runner's), else this PC's lane with a read-only note. Gabriel 12-21: read-only checks on Winder yes; edits and saves on this PC only. `draft` (Gabriel 12-22): edits COPIES of his parts on Winder's SolidWorks, only there (code `winder_down` while it is not reachable), `WINDER_SW_DRAFT=<ID>` in its environment; an `edit` task that depends on it then replays the change in his CAD on this PC. A parked `read` task halts no other SolidWorks task (it changed nothing); a parked `edit` task halts them all, as before. `none` and `edit` are read as `false` / `true` at load. |
| `mem_class` | `light` / `medium` / `browser` / `sw` / `heavy`, or `l` / `m` / `h` (none) | `heavy` = a peak over 3 GB (FE solve, twin build, browser campaign). Only `heavy` is gated today: never two at once, and dispatched only when free commit is at least `mem_heavy_commit_gb` (6). The log says `memory wait: <ID> waits, ...` once; `live.json` `gate`. |
| `test_budget_min` | minutes of pytest a session may spend, > 0 | Read by the session hook (`run2.py` session launch). |
| `stop_above_u` | a utilisation > 0, e.g. `0.85` (none) | The spec's stop line (pilot 12-21: TENSIONER-RESOLVE was to park above u 0.85 and ended `ready` at 1.02). The builder prompt asks for `"worst_u"` in the closing block (its highest reported u, the top of a range); above the line, or without the number, the task parks with a coordinator card instead of going to audit. `unblock` then sends it on to the audit, `reopen` back to the builder. |
| `tests_new` | list of test file paths (none) | Test files that the task or one of its deps creates. Every other path in `tests` (the part before `::`; options such as `--deselect=` skipped) must exist in main: `queue_lint.py` reports `tests_missing` as an error, and the run parks a `todo` task with a coordinator card naming the path instead of building it (TRIG-INSERT 12-21: two test files that were functions in other files cost 30 min, found 4 h 40 after queueing). |
| `dep_reason` | `{"DEP-ID": "why"}` | Why a dependency is real when the two tasks share no path in `spec` / `tests` and use no SolidWorks; `queue_lint.py` asks for it (46 % of Run 3's dependency edges shared no file). |

`queue_lint.py` reports only open tasks (not done in `state.json`; `--all` for every task), so a finished queue is quiet. It also warns when a CAD-editing task has no resync task after it (queue the resync with the edit: 11 were added mid-run) and when a task with a priority has nothing waiting on it.

### Status `testing` and the SolidWorks lane

After a build the task's status is `testing` while the run's targeted tests run. `testing` is outside `SW_PHASES`: with `sw_free_during_tests` (on), the next SolidWorks task may build while they run (Run 3 held the lane about 15 h with no session in it). A `needs_sw` task that passed its tests is not audited in the same dispatch: it goes back to the loop as `needs_audit` and is audited when a lane is free (two SolidWorks sessions never overlap). A run stopped during `testing` restarts the task as `rework` with a note to run the tests once and finish.

### Log lines and live.json fields for the next audit

- `ID: old -> new` on every status or hold change (`update_task`); a task that turns `done` is no longer held.
- `wN free after ID (status)` when a slot frees; `idle wN, ...: deps 3 (A, B, C); held 1 (H); ...` once per change while slots sit free. Codes: `deps`, `dep_merge` (its deps only wait to merge), `held`, `sw_busy`, `sw_halted`, `no_cad`, `manual`, `hand`, `parked`, `retry_after`, `memory`.
- `ID: merge lock taken after N s` (the merge-lock wait); `memory wait: ...`; `Dispatching ID (status) -> wN (SolidWorks on Winder, read-only)`.
- `wN: k process(es) left in the slot after ID killed: ...`: `sweep_slots` (on) kills what still runs with its working folder in a slot its task has left (SolidWorks, the coordinator's toolkit, Claude processes and the 8791 showcase server spared).
- `live.json`: `idle_workers` (`[{wt, why}]`, why in nothing-ready, dependency, solidworks, memory, merge, held, stopped), `gate` (`{reason: memory|stopped|"", since}`), `active[ID].waiting_for` (`merge` while a merge waits for the merge worktree), `active[ID].sw_lane`, `sw.winder_by`, `sw.testing`, `idle` (the codes above by task), `settings.run_number`.

## Every loop has a cap

| What | Cap, then `needs_human` |
|---|---|
| Builder attempts in a row that do not reach the audit (tests fail, no commit, missing block, protected file touched) | 3 |
| Handovers in a row (`continue`, timeout or stall, wrapped up) | `max_continues` (3) |
| Audit rounds ending in REWORK | 2 |
| Test failures after merging with `main` | 2 (does not consume an audit round) |
| Merge conflicts sent back to the builder | 2 (does not consume an audit round) |
| Merge retries for a timeout or a `main` that will not fast-forward | 4, 10 minutes apart |
| Crash / non-limit dead sessions: retried with a doubling wait, never counted as a verdict | 6 |
| Usage / rate-limit outages: shared cooldown across workers, never counted as crash or verdict | up to 5 hours (`18000 s`) |
| Global circuit breakers (`QUEUE.json` `settings`) | `max_cost_usd` (700 in QUEUE.json; code default 0 = off; summed over all of `metrics.jsonl`, all runs; 0 = off in Run 3), `max_denials_abort: 3` consecutive sessions with permission denials |

## Who decides what

- **Scope:** only Gabriel adds or drops a task. A builder that finds its task no longer needed reports `not_needed` and the task parks.
- **A picture with every builder question (Gabriel 12-17).** A `needs_human` or `not_needed` builder commits one simple PNG of the issue, `docs/cards/<ID>_<short>.png` (screenshot with an arrow, FE plot crop with the limit, outline overlay, or value-vs-limit chart), and names it in `"picture"`, or says why not in `"picture_missing"`. At park, `run2.py` copies it to `run2_state\cards\` and the card's `"picture"` becomes that copy's path (it survives the worktree moving on), so the coordinator can send it to Gabriel. Cards the orchestrator makes itself (merge failures, caps, outages) have no picture.
- **A card reaches Gabriel only once the coordinator escalates it (Gabriel 12-17: "If it's not relevant I shouldn't see it"; T93).** Every `needs_human` card (a builder's question, a test or merge failure, a cap, an outage) is first the coordinator's: `NEEDS_GABRIEL.md` lists it as `## <ID> — with the coordinator`, the run sends no notification, and the dashboard shows such cards only as one neutral line ("2 cards with the coordinator"), out of the Needs Gabriel section, its count, title badge and browser alerts. `run2.py escalate <ID> --note "<plain question>"` (an inbox order like `hold` / `unblock`; the note is required) marks the card `"for": "gabriel"`, with `gabriel_question` (the note) and `escalated_at`, and the PC notification goes out then; `NEEDS_GABRIEL.md` shows `## <ID> — needs you (escalated by the coordinator)` and the dashboard shows the card, with the note as its question. An escalate for a task that is not parked is dropped and logged (`inbox_dropped.log`). The answer (`unblock`, `done`, `reopen`) clears the card, so a later park starts with the coordinator again; a card's own `for` / `gabriel_question` / `escalated_at` keys are removed at park, so a builder cannot escalate itself.
- **Cards from failing tests are readable (12-17, T89).** A card the orchestrator makes from test output (tests fail at merge twice, merge timeouts, builder attempts capped on failing tests) no longer carries the last 900 characters of pytest output. Its `recommendation` reads `Failing tests (N): <ids from pytest's FAILED / ERROR lines>. Cause: <first E line, or the run's own timeout note>. Run: <the run's summary line>`; the fields `failing_tests`, `cause` and `log` (the whole output: `run2_state\logs\tests_failed_*.txt`, `suite_failed_*.txt`, which a failing sharded run now writes too, or `card_<ID>_*.txt`) carry the rest; the options are `unblock (send back to merge)` (`unblock (another builder attempt)` before the audit), `rework`, `done as is`. The builder's rework note keeps the full tail. Other orchestrator cards (git, worktree, SolidWorks) are unchanged.
- **Rules:** a branch that changes `run2/`, `CLAUDE.md`, `.gitattributes`, or `ops/` is not merged. One test edit is authorised, in `DESIGN_LOCK.md` section 5.
- **Models:** default is `settings.model` (`claude-opus-5-5`). A task may name a cheaper `model` / `audit_model` (e.g. `claude-sonnet-5-5`) for its first build and first audit; any rework or round 2 runs on the default. On `agent_backend: "agy"` these names are mapped by `agy_cli_models` (Gabriel 12-06: Opus -> `gemini-pro-orchestrator-neon`, Sonnet -> `gemini-4-hydrogen-high`); the names in the queue stay, so switching back is one setting.
- **Unused setting:** `handoff_dir` is read by nothing (handoffs are always `docs/handoffs/<ID>.md`).

## What the self-test proves (Windows 11, Python 3.12, `px2-twin` venv: 40 / 40 on 2026-12-03, coord/flex)

T01 merge · T02 rejected work never reaches `main` · T03 a task starts from its merged deps · T04, T05 uncommitted or absent work · T06 failing tests capped · T07 park, unblock, rerun · T08 restart after a kill audits the right branch · T09 commands while live (`msvcrt` lock), single run · T10 `main` never reset · T11 timeout kills the process tree (`taskkill /T /F`) · T12, T13 outages are not verdicts · T14 seeded task · T15 protected files · T16 red `main` stops the run · T17 broken queue refused · T18 merge conflict · T19 SolidWorks gating · T20 Gabriel's own task · T21 `not_needed` · T22 cheaper model once · T23 established facts · T24 auditor's own commits set aside · T25 `unblock` after audit outage retries auditor directly · T26 seeded branch diffs `main...HEAD` and catches no-op · T27 `ops/` protected and audit committed only on green merge · T28 missing `run2_result` block triggers rework · T29 parked `needs_sw` halts subsequent `needs_sw` tasks without halting twin tasks · T30 `reopen` re-runs a `done` task · T31 critical-path priority and Tier 2 full-suite gate. · T32 the live run re-reads `QUEUE.json`, refuses a cycle and keeps going, keeps an order for a task it does not know yet, never changes a running task's definition · T33 `hold` / `release` while live · T34 a task built by a coordinator agent (`hand` while live) shows as `hand`, is never dispatched, keeps the run alive, then `submit` audits and merges it · T35 a hand worktree from before is recognised at startup; a cycle is refused at startup. · T36 a SolidWorks task that is only merging frees SolidWorks; two SolidWorks builders never overlap · T37 a malformed `QUEUE.json` (a list as an id or a dep) is refused and the live run goes on · T38 a refused `submit` changes nothing (no commit, or the task is running); `submit` of a done task is refused · T39 startup never switches a `done` or `needs_human` task to `hand` (card and SolidWorks halt kept); an order for a task not in the queue is dropped and logged · T40 two hand-built SolidWorks tasks in a chain never deadlock.

## Remaining known gaps

1. **No real `claude` or SolidWorks MCP session has run under v2 yet:** Step 2 of `..\RUN2_SETUP_BRIEF.md` (the 2-task rehearsal + read-only SolidWorks MCP ping) tests live `claude.exe` and SolidWorks MCP before starting the full run.
2. **Twin's validation registry (`data/validation.json`)** is not updated automatically at merge; run `python -m px2_twin.core.validation record` afterwards (all `ops/audits/<ID>.<n>.md` files are committed cleanly).
3. **Push failure is only logged:** work stays safe locally until the next successful push.
4. **Two strict acceptance checks in `QUEUE.json`** (`TRIG-CHK1` R8 trigger pull `15–30 N` vs `36–39 N` pre-check; `TRIG-22` new iglidur cushion / `1.43 mm` wall) are intentionally kept strict per Gabriel and will park for his sign-off when reached.
5. **Independence of audits** is bounded (same model family, same repo); independent checks are the pytest suite, hand estimates, and physical measurements.
