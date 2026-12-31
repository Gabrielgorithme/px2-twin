# SOLVE-ROOM: Python jobs up to 11.7 GB on a 32 GB PC; two solves at a time is a patch to land

## Result (session 1, 2026-12-31, after rework)
Status: ready. **Coordinator: land `docs/handoffs/_log/SOLVE-ROOM_run2.patch`** (`run2/` is closed to workers, although the spec names its files).
**Until then one solve runs at a time: the second acceptance line is met by the patch, not by this branch.**
- In the branch: a Python job may take installed RAM less a 20 GB reserve, never under 6 GB: 11.7 GB on 32 GB, 6 GB on 16 GB.
- In the patch only (runner, its five tests, its lines in `CALCULIX.md` and `run2/coord/README.md`): a second solve starts beside the first when
  both careful peaks fit those 11.7 GB, the free memory of the moment and the PC's threads; else it waits, and nothing overtakes it.
- Live, patched runner on its own queue: two reference solves took 5.2 s together, 10.6 s one after the other (measured), equal to the
  stored results to 1e-5 of the field's maximum, and the `.frd` data the same together as alone.
- **Not shown through the runner:** the larger pair (3.1 GB each) together. Free commit was too low, so the second one waited, as it
  should; that pair ran together only in the direct bench, without the runner.
- The 12 GB stop, start conditions, solver settings and cache keys are unchanged. `run2/selftest.py`: 158 of 158 with the patched runner,
  before its last small edit (a running solve past its estimate counts at what it holds); no selftest covers the runner.
Check first: in the patch, `room_beside` and the `away` lines of the main loop; in the branch, the 16 GB fixture (Decisions).

## Numbers
| Quantity | Value | Limit / target | Label | Source |
|---|---|---|---|---|
| Installed RAM, commit limit of the run's PC | 31.7, 36.5 GB | - | measured | Windows, 20:30 |
| Free RAM / commit, run live, SolidWorks open and idle | 18.6 / 18.3 GB at 20:30; 7.9 / 0.8 GB at 20:40 | - | measured | the low: another task's 8.7 GB solve with `where="local"`, beside the run's 4.1 GB one |
| Most a Python job may take | 11.7 GB (32 GB PC), 6 GB (16 GB PC) | installed less 20 GB, never under 6 | rule | `tools/fe/memgate.py` `local_max_gb` |
| `resync_riser_shot`, `_latched` alone (110 060 nodes, 8 threads) | 10 to 11 s, 3.09 / 3.10 GB each | 12 GB stop | measured | `ccx._run_local` |
| Both, direct, no runner, two repeats | 21.1 and 20.6 s one after the other; 10.8 and 11.1 s together | faster | measured | same |
| `dh_down_60`, `dh_side_60` (about 83 600 nodes), my runner | 10.6 s one after the other, 5.2 s together; 2.09 / 2.10 GB each both ways | faster | measured | keys `4e2b1addc17b199a`, `61612c1416044461` |
| Same pair, less memory free | the second waited 3 s (needed 12.5 GB of commit, 11.9 free), then ran beside: 7.0 s against 10.3 s | waits | measured | same |
| Riser pair, my runner | 22.9 s one after the other; second waited (needed 16.6 GB of commit, 9.3 free): 23.3 s | waits | measured | keys `f6c9030001393b6a`, `3d79c53193b349fb` |
| Largest difference to the stored fields, 4 solves | displacement 8.4e-6, stress 1.5e-6 of the field's maximum; peak von Mises equal to 4 decimals | equal | measured | `fields.npz` of those keys |
| Peak here / last peak in the old PC's log, 8 solves | 1.13 to 1.60 | factor 1.7 | measured | 8 threads here |
| Peak here / guess by size | linear 1.09 to 1.64 (7 solves), nonlinear 1.49 (1 solve) | factors 1.8, 2.7 | measured | three more nonlinear ones passed my 60 s cap: no peak |
| 95th percentile real / expected peak, runner log 12-06 to 12-30 | declared 1.59, last run 1.72, linear 1.75, nonlinear 2.64 | factors 1.6, 1.7, 1.8, 2.7 | measured | 432, 810, 620, 303 solves |

## Decisions
- 2026-12-31 Decided: one reserve, 20 GB, for both rules (about 8 SolidWorks at work, 6 Windows and sessions, 6 tests; assumed split,
  Windows, the sessions and the tests held 13 GB at 20:30); why: it leaves a 16 GB PC at 6 GB and one solve by itself, and an 11.7 GB
  job needs 18 GB of free commit, which this PC has on a calm moment. A smaller reserve would allow jobs that never get to start.
- 2026-12-31 Decided: the second solve uses `memgate.need_gb` (the two start conditions, unchanged) on what both may still ask for, without
  the 60 s hold; why: these solves last 10 to 60 s.
- 2026-12-31 Decided: strict order on a PC that solves for itself; why: a big solve waiting for room is never overtaken for good.
- 2026-12-31 Decided: every solve keeps its own thread count (8 here), and there is no second solve if twice that is over the PC's; why:
  solver settings stay as they are.
- 2026-12-31 Decided: the existing cases of `tests/test_winder_compute.py` are untouched, but an automatic fixture now tells them the PC has
  16 GB; why: two of them check the 6 GB limit and would otherwise depend on the PC that runs them.

## Limits
- The rule reads the free memory of the moment. A Python job or a `where="local"` solve that has just started and not yet grown is not seen,
  and `where="local"` skips the queue altogether. As before, the first solve starts without a memory check.
- About 1 solve in 20 passes its careful peak; the 12 GB stop and the 4 GB of commit are what is left then.
- 2026-12-31 Decided: the runner's part as a patch, as SOLVE-HOST did; why: the merge gate refuses a branch that touches `run2/`.

## Next steps
1. Coordinator, from a coord worktree on main after this merges: `git apply docs/handoffs/_log/SOLVE-ROOM_run2.patch`, run
   `tests/test_winder_compute.py` (33 pass) and `run2/selftest.py`, commit.
2. Start the runner again: both `lanes` null in `runner_alive.json`, then stop its `pid`; the keeper starts the new one.
