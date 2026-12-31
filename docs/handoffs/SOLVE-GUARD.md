# SOLVE-GUARD: a solve on this PC waits until it fits the free memory; the runner's half is a patch to land

## Result (session 1, 2026-12-31)
Status: ready. **Coordinator: land `docs/handoffs/_log/SOLVE-GUARD_run2.patch`** (`run2/` is closed to workers).
**Until then the runner's first solve still starts unchecked**, and a local solve counts a runner solve only at what it holds.
- In the branch: `where="local"` estimates its peak with the runner's own functions (now in `tools/fe/ccx.py`) and starts once its careful
  peak plus what every other CalculiX here may still take meets memgate's two start conditions (unchanged).
- Two at once: a Windows mutex covers the look and the start, and each CalculiX carries its careful peak in its environment. No file is
  written; Windows frees both when a process dies.
- Never for good: after 15 min with nothing else solving, the expected peak is enough; after 60 min, an error that says why.
- In the patch: the runner starts every solve on this PC the same way and drops its copies of the estimate.
- Live, patched runner on its own queue: four stored inputs, two each way, equal their stored fields to 5e-8 of the maximum.
  One of them really waited 24 s, with 3.5 GB of commit free.
- Limits, solver settings, cache keys and `winder_away.json` are unchanged. Not run: `run2/selftest.py` (it does not cover the runner).
Check first: `memgate.wait_for_room` and `solves_here`; `run_here` in the patch.

## Numbers
| Quantity | Value | Limit / target | Label | Source |
|---|---|---|---|---|
| Cost of the check, with room (log, process list, lock) | 5.2 ms median, 37 ms worst of 20 | no time lost | measured | `wait_for_room`, 415 processes |
| Stored inputs solved again, two local and two through the runner | displacement 3.9e-8, stress 4.9e-8 of the maximum; peak von Mises equal to 4 decimals | equal | measured | keys `e0f8e5bcec417d43`, `ab6df488aa11cb3e`, `b785fd64d103c748`, `ea93ed8615c7aa3e` |
| Two local processes started together, room for one (careful 2.1 GB each) | the second waited 2 s, then ran 0.9 s | not together | measured | real CalculiX, real memory |
| Same, careful 5.3 GB each | first 0.8 s; the second waited 32 s (commit not recorded meanwhile; other jobs ran on the PC) | not together | measured | same |
| Peak of the smallest solves here, 8 threads | 1.16 to 1.25 GB; guess by size 0.1 to 0.3 GB | floor 1.5 GB | measured | the same four cases |
| Tests, branch | `test_solve_host.py` 36 pass | - | - | - |
| Tests, with the patch | `test_winder_compute.py` 35 pass, `test_solve_host.py` 36 pass | - | - | - |

With the lock switched off, both tests of it fail, as they should.

## Decisions
- 2026-12-31 Decided: a mutex and the process list instead of a file of reservations; why: nothing to clean up after a crash.
- 2026-12-31 Decided: after 15 min alone, start on the expected peak; else an error at 60 min; alternative: start anyway; why: the careful
  peak is 1.6 to 2.7 times the expected one and may never fit a PC in use, but a start without room makes SolidWorks or the tests fail.
  60 min is under the 62 min a client gives the queue beyond its solve time.
- 2026-12-31 Decided: the runner's solve waits in its lane; why: `room_beside` already counts it there, so nothing overtakes it.
- 2026-12-31 Decided: a careful peak is at least 1.5 GB; why: the guess by size misses the fixed part. Stricter only.
- 2026-12-31 Decided: no 60 s hold and no 11.7 GB cap for a solve; why: as SOLVE-ROOM decided for the hold; the cap is the Python jobs' and
  the second queue solve's, and a solve has its 12 GB stop.
- 2026-12-31 Decided: a solve stopped on its time limit is waited for until it is gone; why: it was still counted for a moment.
- 2026-12-31 Decided: in the patch, two fakes of `run_here` in `test_winder_compute.py` take its two new arguments; no check changes.

## Limits
- Regenerating the mesh of these old cases gives other nodes than in their stored results (fields of another shape; cantilever peak 57.09
  against 57.00 MPa), so the comparison above solves the stored `.inp`. Not looked into: it is meshing, not this task.
- A Python job (`pyjob`) that has just started is still not seen by a solve.
- Local solves have no order among them: a small one may start before a big one that waits.
- If Windows refuses the mutex (a process with more rights made it), a solve still checks the memory, without the lock.

## Next steps
1. Coordinator, on main after this merges: `git apply docs/handoffs/_log/SOLVE-GUARD_run2.patch`, run `tests/test_winder_compute.py` (35 pass)
   and `run2/selftest.py`, commit.
2. Start the runner again: both `lanes` null in `runner_alive.json`, then stop its `pid`; the keeper starts the new one.
