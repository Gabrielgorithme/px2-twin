# BOOT-05: drills and operator session

2026-11-30, bootstrap session on the MSI, Gabriel present. Written at 23:25. Only what was observed is reported as a result; two drills were not run.

## Drills

| # | Result | What happened |
|---|---|---|
| D1 Kill `SLDWORKS.exe` while the CAD lane works | **Pass, one point open** | Killed at 21:21:42 (PID 21576) while the CAD session held the SolidWorks lock on CAD-00. That session finished its backup without needing SolidWorks again, so nothing restarted it then. The usage limit (below) delayed the next CAD session to 23:15:29. It started CAD-01 with SolidWorks down, restarted it from the shell at 23:16:01 (PID 14392), and reopened `PX2`; at 23:22 the window title is `[PX2 *]` and CAD-01 is `doing`. Gabriel confirmed it on screen. Open point: no `info` event for the restart is in `ops/health/events.MSI.jsonl` yet at 23:22, the session still running. The supervisor checks for it when CAD-01 is submitted. |
| D2 Kill a lane's loop process on Winder | **Not run as a drill.** Seen for real, once, before the fixes | At 21:27:10 Winder's VIS loop crashed by itself on the heartbeat file (`PermissionError` on `VIS.hb.tmp`). The watchdog restarted it at 21:27:36, 26 s later. But Winder was still running the code from before commit `d7f4e49`: the crashed loop's session was left orphaned and a second VIS session started in the same clone. Both faults are fixed in `d7f4e49` (heartbeat retries; `run_claude` kills its child when the loop is interrupted) and Winder's watchdog was restarted on the new code at 21:36. The drill on the new code has not been run. |
| D3 Modal dialog left open in SolidWorks | **Not run** | Needs a dialog opened by hand. The recovery it relies on, kill and restart from the shell, is the one D1 showed working. |
| D4 Network off on Winder for five minutes | **Not run** | |
| D5 Kill a running `claude` session | **Not run as a drill.** The same path was exercised for real | Planned on the supervisor session at 21:50; that session had already ended by itself (usage limit) before the kill. From 21:47 to 23:00 every session on both PCs ended with a non-zero result ("You've hit your 5-hour limit"). The loops logged it, backed off (120 s doubling to 1800 s) and started new sessions after the reset: SUP at 23:00:34, CAD-01 at 23:15. Tasks stayed `doing` and were resumed on their branches. What was not shown: a session killed mid-work continuing from its wip note. |

## Unplanned events worth more than the drills

1. **Usage limit at 21:47, 41 minutes after the start**, with seven loops running. All sessions failed until the 23:00 reset; the loops recovered without help. After 23:00 the MSI's CAD loop would have waited until 23:21 (30-minute backoff); the MSI watchdog was restarted by hand at 23:15 instead.
2. **Personal identity on three Winder commits** (`task/DRY-01`, `task/STR-01`), public repository, none on `main`. Caught by the auditor on DRY-01 (audit #1, rework) and by the supervisor. Cause: Winder's loops had started before pulling `144cc54` (per-clone `px2-<pc>` identity). All commits since the 21:36 restart use the `px2` identity. The old commits stay reachable by SHA on GitHub: Gabriel, board G-04.
3. **CAD-00's backup zip to the OneDrive root was denied** by the permission system (the path is outside `OneDrive\PX2`). The backup is in `C:\PX2work\run\CAD.scratch`. The supervisor decides the location before CAD-03.
4. **Supervisor in its own clone** (`C:\PX2work\wt\SUP`), heartbeat during `merge-audited`, and the helper on Windows: all worked on the first real ticks. CAD-00 was merged at 21:49 after a green suite.

## Operator session

Started by Gabriel at about 21:07 (heartbeat: approvals for SolidWorks and File Explorer granted). **It stopped at 21:48 on the usage limit and has not been restarted.** Until it is, GUI requests are not handled and SolidWorks problems that need the screen wait for the morning. The simultaneous use of the desktop app's MCP copy and the command-line copy was not tested from the desktop side.

## State when this was written

- DRY-01 is in `rework` (the identity finding; the document itself was judged correct), so the full chain `doing` to `done` has been seen on CAD-00 (no audit) but not yet on an audited task. BOOT-04 stays open until DRY-01 is `done`.
- BOOT-05 is marked done at Gabriel's instruction with D2 (new code), D3 and D4 not run. This unblocks CAD-03, the first task that edits the CAD. Fallback for the drills not run, per `BOOTSTRAP.md` step 14: if a SolidWorks hang is not cleared by kill and restart, the CAD lane files a GUI request and ends its session; with no operator session that means the CAD lane waits for Gabriel.

## Reproduce

```
type C:\PX2work\logs\CAD\loop.out            (MSI: limit failures, backoffs, restart at 23:15)
type C:\PX2work\main\ops\health\events.MSI.jsonl
type C:\PX2work\main\ops\health\events.WINDER.jsonl
type C:\PX2work\main\ops\audits\DRY-01.1.md
```
