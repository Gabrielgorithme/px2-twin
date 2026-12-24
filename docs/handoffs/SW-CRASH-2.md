# SW-CRASH-2: files open without a window and every documented helper works that way; the crash rate itself is not measured

## Result (session 6, 2026-12-24, rework)
Status: ready. Not installed on this PC: that is the coordinator's step (below).
- **Rework: `cad_sync` closes only its own documents.** `close_doc` closes what its own open brought in, never what came later, and leaves any that got a window since. Live on Winder: two unsaved documents opened during a hidden read (one of them PX2's own Sear) stayed open, the other 126 (PX2 too) closed; undisturbed, nothing is left open (`user_on_winder.txt`).
- **`cad_sync` records an internal fault** for the watchdog (coordinator's request); offline check only, and only a fault that ends the read.
- **Hidden opens work.** Last full check on Winder, on copies, final code (MCP branch `hidden-open`, b0eb7f7, local): 51 of 51 steps without a window give the same answers as with one, and 32 of 32 right after a fresh hidden open (`helpers_live.txt`).
- **Assembly edits** (mates, replacing a component) ran in 4 hidden passes with no crash since they get a window. The 04:30 crash is not explained; 4 passes prove no cure.
- **Three gaps found and fixed:** no sketch could be opened in a hidden file; `ClosestDistance` failed until the assembly had had a window; hiding an assembly mid-script broke the components the script held.
- **`cad_sync_sw`:** PX2 hidden = with windows, 120 parts, 0 differences, again after the rework (`sync_on_winder.txt`).
- **Restart after a fault:** works with a simulated fault, leaves an unknown document alone (session 1, `watchdog_on_winder.txt`); the patch still applies to `main`.
- **New, a likely crash cause of its own: memory.** Winder's SolidWorks grew from 3.0 to 9.8 GB in 64 min with nothing open at the end, warned of low memory, and ended by itself at 06:46 (`memory_growth.txt`).
- **Not done:** the 100 + 100 opens. Nothing here says hidden mode crashes less often.
- Auditor first: `close_doc` and `_record_fault` in `tools/cad_sync_sw.py`; then `sw_hidden.py` (`window`, `_sketching`, `_measuring`, `end`), and the patch's `fault` verdict.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Steps passed hidden / fresh, final code | 51 of 51 / 32 of 32 | all | - | measured, one run | `docs/cad/SW-CRASH-2/helpers_live.txt` |
| MCP offline tests, here and on Winder | 134 of 134 on each | all | - | measured | MCP `sw2025/tests` |
| Watchdog tests with the patch | 54 passed | all | - | measured, session 1 | the patch |
| Restart after the simulated fault | 27 s | 240 s | - | measured, session 1 | `watchdog_on_winder.txt` |
| PX2 open and rebuild, windows / hidden | 28.8 / 20.0 s; 77.5 / 31.4 s on the busy PC | none | - | measured, one each | `sync_on_winder.txt` |
| SolidWorks memory, passes windows / hidden / fresh | 0.36 to 2.67 / to 3.14 / to 4.17 GB | none | - | measured | `memory_growth.txt` |
| Crashes in the live check, session 5 | 0 in 4 full hidden passes | 0 | - | measured, too few for a rate | `helpers_live.txt` |

## What to know
- `cad_sync` swallows some COM errors while reading (a missing property, a face); a fault inside one of those is not recorded. The recording needs `hidden-open` merged; until then it prints one line and goes on.
- With hidden mode off, the master part has a window from the start: it is left open if it holds unsaved changes, since nobody can tell whose they are. In the live run with windows it was clean and closed.
- The whole table is the last run. Earlier runs of the day failed 4, 1 and 2 steps; each cause is in the Decisions or the three gaps.
- The `patch_audit` line "body comparisons failed" comes with windows too: not an effect of hiding.
- Some long steps were slower hidden in the last run (positions 101 s against 53 s) while two CalculiX solves of another task took Winder to 0.5 GB free commit; earlier runs had them equal or faster hidden (61 against 67 s).
- Two modal "SOLIDWORKS" dialogs were open on Winder at 07:15, no document open; the earlier ones were low-memory warnings. Not clicked.

## Decisions
- 2026-12-24 Decided: PX2 itself also stays open if it got a window during a hidden read; why: the same loss of his edits; the read prints what it left open.
- 2026-12-24 Decided: hide parts, assemblies and drawings during an open, not only the type opened; why: the master part's window.
- 2026-12-24 Decided: `activate(d)` gives a window until the script ends; why: dimensions need an active, visible document.
- 2026-12-24 Decided: after a fault the server closes only unchanged documents that scripts opened; the watchdog waits while ANY document is open, the run's or not; why: strict reading of the spec.
- 2026-12-24 Decided: a separate worktree and branch for the MCP; why: the installed folder is what running sessions load.
- 2026-12-24 Decided: watchdog as a patch; why: a branch that touches `run2/` is sent back.
- 2026-12-24 Decided: visible and hidden opens in the same SolidWorks process, in alternating blocks; the spec's "one process each" is not met.
- 2026-12-24 Decided: assembly edits get a window until the script ends, not only for the call; why: a series of mates would otherwise show and hide the window each time.
- 2026-12-24 Decided: opening a sketch gives the document a window until the script ends; why: without one SolidWorks opens no sketch and gives no error.
- 2026-12-24 Decided: an assembly that got a window keeps it until the script ends; why: hidden again earlier, the components the script holds answer nothing to `GetBox`, and a neighbour search would skip parts silently.
- 2026-12-24 Decided: the live check compares numbers as numbers (-0.0 = 0.0), sorts two lists whose order changes from run to run with windows too, and no longer cuts texts at 3000 characters; it gained the "fresh" pass and `sketch_edit`, which it had never run.
- 2026-12-24 Decided: the 100 + 100 opens not run; why: about 1 h, the time went to the helpers, and hidden mode is judged by "does everything still work" (spec step 1).
- 2026-12-24 Decided: Winder's SolidWorks is started or closed only by the coordinator's side; my own stuck check was stopped by its process numbers.

## Next steps
For the coordinator, when no task holds the SolidWorks lane:
1. `git apply docs/cad/SW-CRASH-2/sw_watchdog.patch` (code and tests).
2. In GG-SolidWorks-MCP, merge `hidden-open` (it sits on top of `sketch-intent`), then restart the MCP servers. Off again: `SWMCP_HIDDEN_OPEN=0`; for cad_sync `PX2_SW_HIDDEN_OPEN=0`.
3. Proposed rule, not built: between jobs, with no document open, restart SolidWorks above 6 GB private memory or when free commit is under 4 GB.
4. Optional: `run_blocks.py 5 10 <log>` for the 100 + 100 opens (about 1 h, nothing else on Winder).
