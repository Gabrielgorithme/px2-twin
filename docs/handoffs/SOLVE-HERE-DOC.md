# SOLVE-HERE-DOC: the solver page says how solves run on a PC that solves for itself

## Result (session 1, 2026-12-31)
Status: ready.
`docs/fe/CALCULIX.md` has an 8-line part at the end of "Which PC solves" on a PC that solves for itself, and its opening lines
no longer send every solve to Winder. The measured checks in the opening are unchanged. No code changed, no solve run.
Check first: the table below, one row per statement of the new part.

## Numbers
All are settings quoted from the code, not results.

| Statement | Code |
|---|---|
| Away file: name, `_winder_queue` in the cache, `from`, `note` | `run2/coord/winder_runner.py:96`, `:282`, `:99-114` |
| Every solve runs here from that time | `run2/coord/winder_runner.py:366-369`, `run_here` `:117-119` |
| Same queue for `where="winder"` | `tools/fe/ccx.py:853-862` |
| `where="winder"` keeps its cache key; `"local"` has its own | `tools/fe/case.py:402-407` |
| `where="local"` skips the queue | `tools/fe/ccx.py:849-852` |
| No runner: a solve tries ssh, whatever the away file says | `tools/fe/ccx.py:855`, `:863-864` |
| One solve at a time, no short lane | `run2/coord/winder_runner.py:226-227`, lock `:299`, `:368` |
| Threads: `PX2_FE_THREADS`, `solve_threads`, 4 | `tools/fe/case.py:118-126`, file `:39` |
| 12 GB of committed memory, same on either PC | `tools/fe/ccx.py:829`, here `:646`, `:657-663`, Winder `:804` |
| The stop's message | `tools/fe/ccx.py:871-873` |
| Pyjobs run here behind the gate | `run2/coord/winder_runner.py:480-482`, `tools/fe/pyjob.py:173-174`, `:182-184`, `:236-237` |
| Above 6 GB refused, and its message | `tools/fe/memgate.py:31`, `:89-91` |

## Decisions
- 2026-12-31 Decided: the page also says the runner must be up and that `where="local"` skips the queue; why: either one
  breaks "solves here, one at a time", and an agent would not guess it.
- 2026-12-31 Decided: other lines that assume Winder (two lanes, pyjob, `max_nodes`) stay; why: the spec limits the change to the
  opening and the new part, and they hold when a second PC is used.
