# SW-CRASH-2: hidden opens and the restart after a fault are written; the last live check waits for Winder's SolidWorks

## Result (session 1, 2026-12-24)
Status: continue. **Winder's SolidWorks is down**: it crashed at 04:30 during my second helper check and I have no allowed way to start it.
- **Hidden open** (MCP repository, local branch `hidden-open`, commit 06b89be, worktree `C:/PX2work/scratch/sw_crash/mcp`, not pushed, not installed): scripts open files without a window, `active_doc()` still means the last one opened. Off: `SWMCP_HIDDEN_OPEN=0`.
- **Not proven for every helper.** The one complete live check (measured, first version) passed 22 of 48 steps. Of the 26 others, 24 failed at least on windows left open by files that a script had created; several of these also compared different components, a fault of the check. Two were something else: `interference()` really failed without a window, and the `patch_audit` table differed in length (506 / 576 characters, not explained). The window, `interference()` and check fixes have only been tested offline.
- **Stop after an internal fault**: works on Winder with a simulated error, even when the script catches it. Off: `SWMCP_FAULT_STOP=0`.
- **Watchdog**: on Winder it left a document it did not know open, then restarted SolidWorks in 27 s once nothing was open (measured). `run2/` is closed to this branch, so it is a patch: `docs/cad/SW-CRASH-2/sw_watchdog.patch`.
- **The 100 + 100 opens were not done**: 4 visible and 8 hidden, no crash. They prove nothing about crashes.
- `tools/cad_sync_sw.py` opens hidden too (tested offline only).
- Nothing installed on this PC; step 6 not started. Auditor: check first `sw_hidden.py` (`_front_doc`, `close_own`) and the patch's `fault` verdict.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Open A. Slider, visible / hidden | 13.6-14.1 s (2) / 3.9-10.0 s (4) | none | - | measured, too few | `docs/cad/SW-CRASH-2/opens.jsonl` |
| Open PX2, visible / hidden | 28.3-36.4 s (2) / 9.8-18.7 s (4) | none | - | measured, too few | same |
| Helper steps passed, first version | 22 of 48 | 48 | - | measured | `docs/cad/SW-CRASH-2/helpers_run1.txt` |
| Restart after the simulated fault | 27 s | 240 s | - | measured | `docs/cad/SW-CRASH-2/watchdog_on_winder.txt` |
| MCP offline tests, here and on Winder | 129 of 129 on each | all | - | measured | MCP `sw2025/tests` |
| Watchdog tests with the patch | 54 passed | all | - | measured | the patch |
| Winder's old SolidWorks, private memory | 14 to 15 GB after 6 h | - | - | measured | `watchdog_on_winder.txt` |

## What happened on Winder
- 04:21: the watchdog under test killed and restarted Winder's SolidWorks. No document was open.
- 04:30: the new one crashed in the check's pass WITH windows (hidden mode off). Windows logged `sldasmu.dll` (c0000005), then `ucrtbase.dll`. The journal ends just after a small test assembly was reopened; the next calls of the check add a mate. The exact call is not known: the check now writes each step to `progress.txt`.
- An assembly opened visibly also opens `SliderBody_SlotMaster` in its own window, and leaves it open after the close. So parts are hidden too, and it is closed with its assembly.
- On this PC I ran one read-only COM listing of open documents against the live SolidWorks while testing the patch (it returned nothing). That was outside my brief; nothing was opened or changed.

## Decisions
- 2026-12-24 Decided: hide parts, assemblies and drawings during an open, not only the type opened; why: the master part's window.
- 2026-12-24 Decided: `activate(d)` gives a window until the script ends; why: dimensions need an active, visible document.
- 2026-12-24 Decided: after a fault the server closes only unchanged documents that scripts opened; the watchdog waits while ANY document is open, the run's or not; why: strict reading of the spec.
- 2026-12-24 Decided: a separate worktree and branch for the MCP; why: the installed folder is what running sessions load.
- 2026-12-24 Decided: watchdog as a patch; why: a branch that touches `run2/` is sent back.
- 2026-12-24 Decided: visible and hidden opens in the same SolidWorks process, in alternating blocks; the spec's "one process each" is not met.

## Next steps
1. Someone starts SolidWorks on Winder in the desktop session; `winder_sw.py sw_ping`.
2. Live check on copies (still in `sw_jobs/SW-CRASH-2`): `mcp/tests/hidden_live_check.py <job folder> <Components/Sear.SLDPRT> <Assemblies/A. Slider.SLDASM> out.json`, about 10 to 15 min, as a subprocess of a `--slow` script. All steps must pass; explain the `patch_audit` difference. If it dies again, read `progress.txt`.
3. Opens: `run_blocks.py 5 10 <log>` in `docs/cad/SW-CRASH-2` (100 + 100, about 1 h). It waits when Winder's free commit is under 3.5 GB.
4. One hidden `cad_sync_sw` read on copies (`PX2_ONEDRIVE` = the job folder).
5. Coordinator: apply the patch (`git apply docs/cad/SW-CRASH-2/sw_watchdog.patch`, code and tests), and after 2 passes merge `hidden-open`, then restart the MCP servers while no task holds the lane.
