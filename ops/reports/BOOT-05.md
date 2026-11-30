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

## Addendum from Winder, 23:32: D2 and D5 run as drills on the new code

Bootstrap session on Winder. Both drills were run while the lanes were on real tasks, after the usage limit reset.

| # | Result | What happened |
|---|---|---|
| D2 Kill a lane's loop process | **Pass** | 23:29:33: `taskkill /T /F` on the STR loop (the real interpreter, PID 15332; on Winder the venv's `python.exe` is a launcher, PID 11232, which exits with it). 23:30:00: `loop started` in `logs\STR\loop.out`, 27 s later. 23:30:40: heartbeat `running`, task STR-05, state still `doing` on `task/STR-05`. No orphan session: the loop was in backoff when killed, so the orphan case fixed in `d7f4e49` was not exercised. The watchdog window's own message was not read (no access to that console from this session). |
| D5 Kill a running `claude` session | **Pass on detection, fail on the two-minute backoff; fixed** | 23:26:28: `taskkill /T /F` on the STR session (PID 9760, on STR-05 since 23:13:53). 23:26:38: the loop logged `ended rc=1 in 765 s; error=None`, then `backing off 1800 s` instead of 120 s: the backoff counter had been left at 1800 s by the usage-limit failures and only a successful or idle iteration reset it. Fix in `loop.py` (pushed, "short backoff after a session that ran more than 5 min before failing"): an iteration that lasted more than 300 s before failing restarts the backoff at 120 s; limit failures, which end in about 15 s, still double up to 1800 s. Running loops keep the old code until their next restart; STR has it since 23:30. Not shown: the new session reading the wip note, since D2 restarted the loop four minutes later and the session that followed is still running. |
| D4 Network off for five minutes | **Not run** | Needs Gabriel at the PC: this session would lose its own connection. |

Also observed on Winder:
- BAL's loop is absent since about 23:07 and VIS's since 21:33. Both follow from `pcs.json` (supervisor ticks `a717c85` and `1d26be1`), not from a fault: the watchdog stops loops that are no longer listed. Their last heartbeat files remain in `C:\PX2work\run`, so `ensure_loops.py status` still prints them, with a growing age.
- The watchdog on Winder was started from `OneDrive\PX2\Ops\run\start_night.bat`, not from `C:\PX2work\main\ops\run\`. Both run the same `ensure_loops.py` in `C:\PX2work\main`.
