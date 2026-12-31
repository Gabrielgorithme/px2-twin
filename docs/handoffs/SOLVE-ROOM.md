# SOLVE-ROOM: Python jobs up to 11.7 GB and two solves at a time on a 32 GB PC, with a 20 GB reserve

## Result (session 1, 2026-12-31)
Status: ready.
@RESULT@

## Numbers
| Quantity | Value | Limit / target | Label | Source |
|---|---|---|---|---|
| Installed RAM, commit limit of the run's PC | 31.7, 36.5 GB | - | measured | Windows, 20:30 |
| Free RAM / commit, run live, SolidWorks open and idle | 18.6 / 18.3 GB at 20:30; 7.9 / 0.8 GB at 20:40 | - | measured | the low: another task's 8.7 GB solve with `where="local"`, beside the run's 4.1 GB one |
| Most a Python job may take | 11.7 GB (32 GB PC), 6 GB (16 GB PC) | installed less 20 GB, never under 6 | rule | `tools/fe/memgate.py` `local_max_gb` |
| `resync_riser_shot`, `_latched` alone (110 060 nodes, 8 threads) | 10 to 11 s, 3.09 / 3.10 GB each | 12 GB stop | measured | `ccx._run_local` |
| Both, direct, no runner, two repeats | 21.1 and 20.6 s one after the other; 10.8 and 11.1 s together | faster | measured | same |
@LIVE@
| Peak here / last peak in the old PC's log, 6 solves | 1.13 to 1.35 | factor 1.7 | measured | 8 threads here |
| Peak here / guess by size | linear 1.22 to 1.64 (5 solves), nonlinear 1.49 (1 solve) | factors 1.8, 2.7 | measured | three more nonlinear ones passed my 60 s cap: no peak |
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

## Next steps
The coordinator starts the runner again once merged (both `lanes` null in `runner_alive.json`, stop its `pid`): until then the old rule runs.
