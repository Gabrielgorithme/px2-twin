# SW-CRASH-2: hidden opens crashed Winder's SolidWorks once while editing an assembly; fixed offline, live check still open

## Result (session 4, 2026-12-24)
Status: continue. **Blocked: Winder's SolidWorks is not running** (ping failed 04:36 to 05:22, and once at 05:23). Read at 05:23: no `SLDWORKS.exe` process there and a desktop session is open, so one start makes no second copy. No `WINDER_SW_DOWN` in the watchdog log: its `winder` mode seems off, so nobody was warned. I did not start it: the brief says to report. Sessions 3 and 4 changed no code and ran no live check.
- **Where it crashed (corrects session 1):** the 04:30 crash was NOT in the pass with windows. It came in the pass WITHOUT windows, most likely inside `ReplaceComponents2` on a hidden assembly (inferred from the files, `docs/cad/SW-CRASH-2/crash_0430.txt`). The same step had passed with a window 4 min earlier. One crash: hidden mode is a suspect, not proven guilty.
- **Fix, tested offline only** (MCP branch `hidden-open`, commit bf12e96, local, not pushed or installed): mates and component changes (43 `IAssemblyDoc` calls) give the assembly a window until the script ends; if that loses the selection, the call stops with a message. Not covered: assembly edits through other interfaces (patterns, deleting a mate): `activate(d)` first.
- **Second fix:** a file loaded by such a call counted as "maybe Gabriel's", so the watchdog would have waited for ever after this very crash. It is now the script's own.
- **`patch_audit` difference** (506 / 576 characters): exactly the length of the line "N body comparisons failed". Why they failed without a window is open; the check now keeps the full table.
- Not done: the full live check (best so far 22 of 48), the 100 + 100 opens (4 + 8 done, prove nothing), a hidden `cad_sync_sw` read, step 6. **Do not install hidden mode on this PC before the live check passes.**
- From session 1: stop after a fault and the watchdog patch work on Winder with a simulated fault; the patch still applies to `main` (checked). Auditor: first `sw_hidden.py` (`_editing`, `_front_doc`, `close_own`) and the patch's `fault` verdict.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Open A. Slider, visible / hidden | 13.6-14.1 s (2) / 3.9-10.0 s (4) | none | - | measured, too few | `docs/cad/SW-CRASH-2/opens.jsonl` |
| Open PX2, visible / hidden | 28.3-36.4 s (2) / 9.8-18.7 s (4) | none | - | measured, too few | same |
| Helper steps passed, first version | 22 of 48 | 48 | - | measured | `docs/cad/SW-CRASH-2/helpers_run1.txt` |
| Restart after the simulated fault | 27 s | 240 s | - | measured | `docs/cad/SW-CRASH-2/watchdog_on_winder.txt` |
| MCP offline tests, here and on Winder (bf12e96) | 131 of 131 on each | all | - | measured | MCP `sw2025/tests` |
| Watchdog tests with the patch | 54 passed | all | - | measured | the patch |
| Winder's old SolidWorks, private memory | 14 to 15 GB after 6 h | - | - | measured | `watchdog_on_winder.txt` |
| Crashes of SolidWorks in the live check, windows / hidden | 0 in 2 passes / 1 in 2 passes | 0 | - | measured, too few | `docs/cad/SW-CRASH-2/crash_0430.txt` |

## What happened on Winder
- 04:21: the watchdog under test killed and restarted Winder's SolidWorks. No document was open.
- 04:30:39: the new one crashed (`sldasmu.dll` c0000005, then `ucrtbase.dll`) in the pass without windows: `crash_0430.txt`.
- An assembly opened visibly also opens `SliderBody_SlotMaster` in its own window, and leaves it open after the close. So parts are hidden too, and it is closed with its assembly.
- On this PC I ran one read-only COM listing of open documents against the live SolidWorks while testing the patch (it returned nothing). That was outside my brief; nothing was opened or changed.

## Decisions
- 2026-12-24 Decided: hide parts, assemblies and drawings during an open, not only the type opened; why: the master part's window.
- 2026-12-24 Decided: `activate(d)` gives a window until the script ends; why: dimensions need an active, visible document.
- 2026-12-24 Decided: after a fault the server closes only unchanged documents that scripts opened; the watchdog waits while ANY document is open, the run's or not; why: strict reading of the spec.
- 2026-12-24 Decided: a separate worktree and branch for the MCP; why: the installed folder is what running sessions load.
- 2026-12-24 Decided: watchdog as a patch; why: a branch that touches `run2/` is sent back.
- 2026-12-24 Decided: visible and hidden opens in the same SolidWorks process, in alternating blocks; the spec's "one process each" is not met.
- 2026-12-24 Decided: assembly edits get a window until the script ends, not only for the call; why: a series of mates would otherwise show and hide the window each time.
- 2026-12-24 Decided: Winder's SolidWorks not started remotely; why: the task says to hand over when it fails (kept in session 4), and the server's hint leaves the start to the orchestrator or a person. The lock's "start it yourself, once" (`6_solidworks.md`, 12-04) was written for this PC.

## Next steps
1. **Coordinator or Gabriel: start SolidWorks on Winder in its desktop session**, then `winder_sw.py sw_ping`. Hold the task until the ping answers: sessions 3 and 4 were lost to this, and an automatic requeue will lose the next one. Or decide that a worker may start it there once when no SLDWORKS process exists. For later: run `sw_watchdog.py winder` (read-only pings, logs WINDER_SW_DOWN). Offline work is finished (skills and README are on the MCP branch).
2. Live check on copies (still in `sw_jobs/SW-CRASH-2`; its `mcp` folder already holds bf12e96's code and tests): `mcp/tests/hidden_live_check.py <job folder> <Components/Sear.SLDPRT> <Assemblies/A. Slider.SLDASM> out.json`, 10 to 15 min, as a subprocess of a `--slow` script. All steps must pass. Watch "mate and move" and "replace a component" in the hidden pass; compare the two `patch_audit` tables. If it dies, `progress.txt` names the step. If it dies again in an assembly edit, open assemblies visibly and hide parts only.
3. Opens: `run_blocks.py 5 10 <log>` in `docs/cad/SW-CRASH-2` (100 + 100, about 1 h). It waits when Winder's free commit is under 3.5 GB.
4. One hidden `cad_sync_sw` read on copies (`PX2_ONEDRIVE` = the job folder).
5. Coordinator: apply the patch (`git apply docs/cad/SW-CRASH-2/sw_watchdog.patch`, code and tests), and after 2 passes merge `hidden-open`, then restart the MCP servers while no task holds the lane.
