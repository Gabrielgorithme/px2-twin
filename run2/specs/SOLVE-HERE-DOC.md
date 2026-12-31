# SOLVE-HERE-DOC: the solver page says how solves run on a PC that solves for itself

## Why
On 31 December the run moved to a PC that solves for itself; the second PC is no longer used for solves. `docs/fe/CALCULIX.md` still tells
an agent that every solve goes over the network. First task of the run on that PC, kept small on purpose.

## Inputs to use, not re-derive
- `run2/coord/winder_runner.py`, "Winder away" at the top of the file and `away_state`: the file `_winder_queue/winder_away.json` in the solve cache.
- `tools/fe/ccx.py`: `_run_local` and `WINDER_MAX_GB` (12 GB of committed memory, the same limit on either PC).
- `tools/fe/case.py`: `this_pc_threads` (`PX2_FE_THREADS`, else `solve_threads` in `C:/PX2work/local.json`, else 4).
- `tools/fe/memgate.py`: `LOCAL_MAX_GB` (6 GB) for Python jobs that run here.

## Lock lines
None beyond the standing rules.

## Files
- Read: the four files above.
- Change: `docs/fe/CALCULIX.md` only.
- Must not change: any code, any number, any other page.

## Numeric rules
None. The limits above are quoted from the code, not chosen.

## Steps
1. In "Which PC solves", add a short part (at most 10 lines): how a PC solves for itself (the away file, `where="winder"` stays as it is in
   scripts), one solve at a time, how many threads, the 12 GB stop and what its message says, Python jobs above 6 GB refused here.
2. Correct the opening lines so that they no longer say that every solve goes to the second PC. Keep what was measured there as it is.
3. Read the page once against the code: each number and name in the new part has its line in the code.

## Done when
The acceptance line holds, and the handoff lists file:line for each statement of the new part.

## Size and budget
- Size: 0.3 agent-hours.
- Test budget: 5 min of pytest.
- Memory class: light. needs_sw: none. No solve.
- Audit tier hint: light.

## Depends on
- none

## Out of scope; stop and park if
Any change of code or of a limit. The page is public: no name of a person, no computer name, no network address.
