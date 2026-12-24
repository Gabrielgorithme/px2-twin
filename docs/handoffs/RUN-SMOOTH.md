# RUN-SMOOTH: two snags fixed on the branch, eight ready as a patch the coordinator must land

## Result (session 1, 2026-12-23/24)
Status: ready for the branch part. **The eight `run2/` snags are NOT fixed on main yet.**
The spec asks for changes in `run2/`, but `run2/` is in `protected_paths`: the edit hook refuses it and a merge
sends the branch back. I did not work around that. Those steps were built and tested on a copy and are here as
`docs/handoffs/_log/RUN-SMOOTH_run2.patch`, for the coordinator to review and land.
- On this branch: step 5 (`tools/cad_rehearse.py`) and step 10 (`tests/test_fe_move.py`).
- In the patch: steps 1, 2, 3, 4, 6, 7, 8, 9, with selftests T121 to T129.
- Selftest of the patched copy: one whole pass gave **145 of 147**; the other two (T64, T75) passed when run again
  alone. So there is no single all-green run yet: see "Selftest" and run it whole before landing.
- After landing, all of it counts from the run's **next restart**; the live run was not touched.
Check first: step 3 in the patch (`merge_train`): red files go first, and a pass there still runs the whole set.

## Numbers
| Step | What changes | Where | Test | On the old code |
|---|---|---|---|---|
| 1 | Second wait (`sw_start_again_s` 240 s) before parking; restarted only if SLDWORKS.exe is gone, never killed again | patch | T121 | fails |
| 2 | A train waits up to `merge_gather_s` 120 s, counted from its oldest task; not when one is urgent, the train is full or the first is docs only | patch | T122 | fails |
| 3 | The files that failed a task's last merge run go first, alone | patch | T123 | fails |
| 4 | At a start, slots on a `run2/` branch commit leftovers and let go | patch | T124 | fails |
| 5 | Winder away: rehearse on copies in this PC's `C:/PX2work/sw_jobs/` | branch | 5 new cases in `tests/test_cad_rehearse.py` | not run |
| 6 | `needs_sw` to none frees the lane at the reload; an early hold is kept (7 days at most) | patch | T125, T126 | fail |
| 7 | Winder starts no test file on low memory; a refused checkout is tried once in `repo_clean` | patch | T127 | fails |
| 8 | Selftest backups stay in its own folder; its processes end with it | patch | T128 | see below |
| 9 | Lint errors: a key written twice, a folder in `tests` | patch | T129 | fails |
| 10 | Every `_check` list compared with its field, main and mesh-set, about 3 s, no browser | branch | `test_every_check_list_fits_its_field_without_a_browser` | new test; a 455 MPa list is caught |

## Selftest
- The whole pass (00:16 to 01:37) ran in two halves side by side on a PC at about 100 % CPU, on the final `run2.py`, with only the
  hang guards made 4 times longer (a wrapper in `scratch/`; the selftest's checks unchanged). With the normal 180 s limit,
  T01, T12, T13, T20, T24, T27, T28, T32 and T41 had failed earlier under that load.
- T64 (a timed stall) failed in the whole pass, and passed in another run and again alone with the normal limits.
- T02 failed once at 01:20 in a side run on the final `run2.py`: its run process ended after about 20 s, cause not found. It passed
  alone at 01:21, in the whole pass, and 4 times out of 4 in the audit.
- T45 found a real fault in my step 3: the parked card named only the short rerun, not the last whole run. Fixed in the code,
  T45 unchanged; the whole pass ran after that fix.
- T75 failed on main's code too: started from a worker session, the selftest inherits the live run's `PX2_SLOW_EXTRA`. The
  patched selftest drops inherited `PX2_*` variables first, and T75 passes; the whole pass had started before that fix.
- `tests/test_coord_tools.py` against the patched tools: 16 passed. The new lint finds no error in the current `QUEUE.json`.

## Decisions
- 2026-12-23 Decided: a patch file instead of editing `run2/` through the shell; the guard is the coordinator's to open.
- 2026-12-23 Decided: a local rehearsal is refused in the draft and read lanes, which never hold this PC's SolidWorks.
- 2026-12-23 Decided: the gathering wait is on by default (120 s), because `QUEUE.json` is out of this task's scope; 0 turns it off.
- 2026-12-23 Decided: Winder's clean copy is one reused second working copy; nothing there is deleted.

## Limits
- Tested with stand-ins only: no real SolidWorks (1, 5) and no run on Winder (7). No log of the "cannot check out" error
  was found, so step 7 is tried against a stale `index.lock`, an assumed cause.
- Step 2 rarely acts today: `pick_train` treats any task with `est_h` and no `priority` as urgent and sends it alone.
- Step 8: T128 tests the selftest itself, so it has no "before". The zips came from T62, which left `cad_backup_dir` at its
  default, his real folder. The two 22-byte `PX2_backup_2026-12-23_SW_run2_round3/4.zip` are still there.
- Step 10 checks the lists against the field files. That the pins still match the timeline stays with the browser test.

## Next steps
1. Coordinator: from a coord worktree on main, `git apply docs/handoffs/_log/RUN-SMOOTH_run2.patch` (checked against main at
   01:21), read it, run `run2/selftest.py` whole on a quieter PC, land with `land.py`.
2. Restart the run at a gap; the log then says "restart: w<i> let go of ..." when a slot was still on a branch.
