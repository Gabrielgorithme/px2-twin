# SOLVE-ROOM: a PC that solves for itself uses the memory it has: bigger Python jobs, and two solves at a time

## Why
The run moved on 31 December to a PC with 24 threads and 32 GB that does its own solves. Two rules still come from a 16 GB PC: Python solver jobs
above 6 GB are refused ("run it on Winder", a PC that is no longer used), and only one solve runs at a time.

## Inputs to use, not re-derive
- `tools/fe/memgate.py`: `LOCAL_MAX_GB` 6.0 and the two start conditions (free commit >= 1.2 x peak + 4 GB, available RAM >= 0.5 x peak + 1 GB, held 60 s).
- `run2/coord/winder_runner.py`: `pick_lane` (`away`: one at a time), `pick_filler`, `threads_for`, `RAM_BUDGET_GB`, `away_state`.
- `tools/fe/ccx.py`: `WINDER_MAX_GB` 12, the stop of one solve. `tools/fe/case.py`: `this_pc_threads`; `C:/PX2work/local.json` (this PC's settings, not in git).
- `docs/fe/CALCULIX.md`, "A PC that solves for itself".
- Reference solves with known results and times: `docs/fe/CALCULIX.md` and the handoff `docs/handoffs/SOLVE-HERE-DOC.md`.

## Lock lines
None beyond the standing rules.

## Files
- Change: the files above, their tests (`tests/test_winder_compute.py`, `tests/test_solve_host.py`), `docs/fe/CALCULIX.md`, lines of
  `run2/coord/README.md` that would become wrong.
- Must not change: `WINDER_MAX_GB`, the two start conditions, any solver setting, cache keys, results, `winder_away.json`, `local.json`.

## Numeric rules
None of the crossbow's. A PC with about 16 GB keeps exactly what it does today (6 GB, one solve at a time when it solves for itself): existing tests for
it stay as they are, new cases are added beside them.

## Steps
1. Measure, read-only: free RAM and free commit with SolidWorks open and idle and the run live; the peak of two reference solves alone.
2. Python jobs: the most a job may take follows from the PC's installed memory, with a written reserve for SolidWorks, the sessions and the tests. The
   refusal message says what to do on a PC that solves for itself.
3. Two solves at a time when the PC has the room: the second starts only if both expected peaks and the free memory of the moment fit with the reserve, and
   the threads of both together stay within the PC's. Otherwise it waits as today. A solve whose peak is only guessed counts at a careful value.
4. Show it live with a runner of your own on a queue of its own (`PX2_FE_CACHE` in your scratch, never the run's runner or queue): two reference solves
   together, results equal to the stored ones, time and memory against one after the other. If two together are not faster, keep one at a time and say so.
5. Bring `CALCULIX.md` in line with the code.
6. `run2/selftest.py`, as for any change in `run2/coord`.

## Done when
The acceptance lines hold. The handoff says that the runner must be started again for the change to count (the coordinator does it).

## Size and budget
- Size: 1.5 to 2 agent-hours.
- Test budget: 25 min.
- Memory class: medium. needs_sw: none.
- Audit tier hint: full.

## Depends on
- none

## Out of scope; stop and park if
Raising the 12 GB stop, three or more solves, anything that lets Windows run out of memory. No computer names, addresses or names of people in the files.
