# SOLVE-GUARD: a solve on this PC looks at the free memory before it starts

## Why
On 31 December a study's own 8.7 GB solve (`where="local"`) started beside the run's 4.1 GB one and left 0.8 GB of commit. When commit runs out,
processes fail: SolidWorks, the tests, other sessions. A second queue solve and Python jobs now check first; these two do not:
- `tools/fe/ccx.py` `run_ccx(where="local")`: starts at once, whatever is free, and the runner does not know about it.
- `run2/coord/winder_runner.py`: the first solve on a PC that solves for itself starts without a check.

## Inputs to use, not re-derive
- `tools/fe/memgate.py`: `free_memory_gb`, `need_gb`, `fits`, `wait_for_memory` (the start conditions; unchanged).
- `run2/coord/winder_runner.py`: `predict`, `careful_peak` and its measured factors, `room_beside`, `ccx_now_gb`.
- `docs/handoffs/SOLVE-ROOM.md`: peaks and factors measured on this PC, and its "Limits".
- `docs/fe/CALCULIX.md`, "Which PC solves".

## Lock lines
None beyond the standing rules.

## Files
- Change: the two files above, `memgate.py` if a helper belongs there, `tests/test_winder_compute.py`, `tests/test_solve_host.py`, the matching lines of `CALCULIX.md`.
- The part in `run2/` goes in a patch at `docs/handoffs/_log/SOLVE-GUARD_run2.patch` (`run2/` is closed to workers): the coordinator lands it. Say so first in the handoff.
- Must not change: `WINDER_MAX_GB`, the two start conditions, solver settings, cache keys, results, `winder_away.json`, `local.json`.

## Numeric rules
None of the crossbow's.

## Steps
1. Local solve: before CalculiX starts, estimate the peak as the runner does (one estimate in one place, not a copy) and wait until it fits. A small solve,
   where the wait is pointless, must not lose time: measure what the check costs. Say in one line what it waits for and how much is free.
2. Two local solves that start in the same second must not both count the same free memory (a solve that has just started has not grown yet).
   Pick the simplest way that also covers a runner solve that has just started, and that a crashed process cannot leave blocked.
3. First solve of the runner: the same check, then wait in order as the second one does. It must never wait for good: after a written time it starts anyway if
   nothing else is solving, or answers with an error that says why. Choose, and write the reason.
4. A cached solve never waits. Winder solves behave as today.
5. Show it: a test with the free memory faked for each case, and one real small solve through both ways, equal to its stored result.

## Done when
The acceptance lines hold.

## Size and budget
- Size: 1.5 agent-hours.
- Test budget: 20 min.
- Memory class: light (small solves only). needs_sw: none.
- Audit tier hint: full.

## Depends on
- none

## Out of scope; stop and park if
Raising a limit, three solves at a time, changing the start conditions. No computer names, addresses or names of people in the files.
