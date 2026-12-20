# Coordinator toolkit (`run2/coord/`)

Tools and standing practices for the session that leads a run (the coordinator). The orchestrator is
`run2/run2.py`; workers never use this folder. Gabriel's own rules for the coordinator live in his PX2 folder
(`CLAUDE.md`, not in this public repo). The project's design rules are in `run2/DESIGN_LOCK.md`.

Rule kept since Run 2: a problem that will come back gets a reusable tool here plus a line in this file,
not just a note in one session.

## The tools

| Tool | What it does | How to run it |
|---|---|---|
| `start_run.ps1` | Starts SolidWorks if needed, the Winder FE runner if its heartbeat is stale, then `run2.py run --cad --workers N --skip-preflight --stay`, logging to `run2_state\<Log>`. | Detached: `Start-Process powershell -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-File','C:\PX2work\main\run2\coord\start_run.ps1','-Workers','3','-Log','run3.log' -WindowStyle Minimized` |
| `land.py` | Lands a coordinator branch on main: waits for a merge gap (live.json train and waiting empty), rebases the branch onto main, fast-forwards main, pushes. Never forces. | `python -I C:/PX2work/main/run2/coord/land.py` in the background (defaults: worktree `wt2/coord_run3`, its branch). Prints `LANDED <sha>` or `LAND_FAIL`. While trains run back to back (no gap ever shows), add `--drain`: it holds the merge-ready tasks, lands once the train in progress ends, then releases them. |
| `run_watch.py` | Constant run watch, read-only. One line per event: a task parked with a question, rework, merge retry, merge done, red main, run down, Winder runner stale, Winder away on/off, Winder solve killed, memory low, dashboard down, SolidWorks crash window or hung (SW_CRASH), idle worker, a milestone reached. | Through `watch_once.sh` (next row). Alone: `python -I C:/PX2work/main/run2/coord/run_watch.py --milestone ID,ID,...`. |
| `watch_once.sh` | The coordinator's watch (Gabriel 12-16, on re-armed 30-min Monitors: "I'm just worried about it consuming tokens"). Runs `watch_all.sh` (run events from `run_watch.py`, signs in the run log, SolidWorks hangs), drops routine lines (dispatches, reworks, merge retries, load-sensitive passes) and exits only on an actionable event, or after 55 min quiet with one status line from `status_line.py`. | As a background Bash job, from `C:\PX2work\main`: `sh run2/coord/watch_once.sh "ID,ID,..." 55`. Start it again after each wake, and after a restart or a context compaction. Answer a quiet wake in one short line. No 30-min Monitors for routine watching. Stopping a job can leave `run_watch.py` processes behind: check, and stop only your own. Each running watch keeps a marker `C:\PX2work\scratch\watch\watch.<winpid>.pid` (removed on exit) and writes its milestone list to `last_ids.txt` there, for the coordinator's Stop hook (`scratch/watch/stop_check.sh`). |
| `winder_runner.py` | Serializes every worker's CalculiX solves through `fe_cache\_winder_queue` (req/resp JSON, `runner_alive.json` heartbeat). With `winder_away.json` (`from`, `kill_at`, `note`) it serves solves on this PC from `from`, and at `kill_at` it kills a Winder solve still running and redoes it here. | Started by `start_run.ps1`. Log: `run2_state\winder_runner.log`. To swap a running runner: wait for a "solve done" line and kill the old pid; the keeper starts the new one within 30 s. |
| `keep_runner.ps1` | Keeps `winder_runner.py` alive: restarts it when it ends and logs the exit code and last error lines in `run2_state\winder_keeper.log` (it died twice on 12-12 with nothing logged). One keeper at a time. | Started by `start_run.ps1`. By hand: the `Start-Process` line at the top of the file. To stop it: create `run2_state\STOP_RUNNER`, then stop the runner's pid. |
| `mem_guard.py` | Memory numbers and the top users by program. | `python -I C:/PX2work/main/run2/coord/mem_guard.py --once` (without `--once` it exits on an alarm; `run_watch.py` covers that now). |
| `watch_agent.py` | Follow one worker's session live, in plain text. | `python C:\PX2work\main\run2\coord\watch_agent.py <TASK-ID>` |
| `clean_profiles.py` | Removes leftover headless-Edge profiles of the browser tests from the worktrees' scratch (98 GB in four days, 12-12). Strict checks, list only unless `--delete`. Deleting needs Gabriel's yes. | `python -I C:/PX2work/main/run2/coord/clean_profiles.py --before "YYYY-MM-DD HH:MM"`, read the list, then add `--delete`. |
| `winder_sw.py` | Calls Winder's SolidWorks 2025 MCP (GG-SolidWorks-MCP behind mcp-proxy) through the SSH tunnel: any tool with JSON args, `--script` for `sw_run_script`, long jobs polled through `sw_job_result`; `check` / `job-copy` / `fetch` for job folders. Exit 2 = tunnel down (prints how to reopen it), 3 = Winder's MCP not answering. Importable. | With the GG-SolidWorks-MCP venv (mcp v2): `C:/Users/gabri/Documents/GitHub/GG-SolidWorks-MCP/sw2025/.venv/Scripts/python.exe C:/PX2work/main/run2/coord/winder_sw.py sw_ping` (more in its docstring and below). |
| `sw_windows.ps1` | Lists SolidWorks windows: a dialog (class #32770 with a title) versus a frozen or solver-busy process. | From the PowerShell tool (`powershell -File` from Bash is blocked by the execution policy). |

State and logs stay in `C:\PX2work\run2_state` (not in git): `state.json`, `live.json`, `STATUS.md`,
`NEEDS_GABRIEL.md`, `MAIN_RED.md`, `inbox\`, the run log (UTF-16: read it with `iconv -f UTF-16LE -t UTF-8`).

## SolidWorks on Winder (Gabriel 12-20: SolidWorks work in parallel)
- Route: this PC `127.0.0.1:8793` -> SSH tunnel -> Winder `127.0.0.1:8792/mcp` (streamable HTTP; `/sse` also works), the
  MCP in Gabriel's desktop session with SolidWorks 2025 SP5 open. The Host header must be 127.0.0.1 or localhost (421
  otherwise). On Winder the console "SolidWorks MCP bridge 127.0.0.1:8792 - leave open" keeps it up (no scheduled task).
- The coordinator keeps the tunnel open, in the background:
  `ssh -F C:/PX2work/run2_state/winder/ssh_config -o BatchMode=yes -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 -N -L 127.0.0.1:8793:127.0.0.1:8792 winder`
- Tasks use `winder_sw.py` only, with `needs_sw: false` (the local SolidWorks stays with the needs_sw task editing
  Gabriel's CAD). `sw_run_script` runs on Winder: every path in a script is a Winder path.
- Copies only, in `C:/PX2work/sw_jobs/<TASK-ID>/` on Winder, made by `winder_sw.py job-copy <TASK-ID> <rel paths>`: it
  checks each file's SHA-256 on Winder's OneDrive\PX2 against this PC's CAD (refuses on any difference: OneDrive lag)
  and copies byte for byte. Never open or save a file inside Winder's OneDrive\PX2 (a script naming OneDrive is refused).
- Results come back with `winder_sw.py fetch <TASK-ID> <rel> <dest>` (scp, the runner's ssh config) into the task worktree.
- No deletes on Winder except files the task created inside its own `sw_jobs/<TASK-ID>/` folder.
- Tunnel or Winder's SolidWorks down: the task parks needs_human; it never falls back to the local SolidWorks.

## After a PC restart
1. `start_run.ps1` (above).
2. Dashboard: `Start-Process` of `python C:\PX2work\dashboard\server.py` (port 8765).
3. Twin server: from `C:\PX2work\main`, `python -m px2_twin.cli serve --port 8791`, only when free RAM allows.
4. Start the watch: `watch_once.sh` as a background job (table above).
5. Tasks whose merge was cut off park as needs_human "git refused the merge": `unblock` them with "re-merge only".
6. Winder tunnel for SolidWorks on Winder (section above), then `winder_sw.py sw_ping`.

`tailscale serve` survives restarts (8765 on `https://<pc>.<tailnet>.ts.net`, 8791 on port 8443).

## Standing practices
- **Every needs_human card gets an answer.** Decide it under `DESIGN_LOCK.md` section 0, or ask Gabriel. Never leave
  it waiting. Two things go to Gabriel: accepting a failed check, and changing a test beyond what he has allowed.
  Allowed without asking him again: housekeeping test edits that don't change the safety or intent of the project
  (12-12), test-reference updates "if shown" (12-13, `run2/lock/5_test_edits.md`), and temporary test measures under
  his 12-16 rule (`run2/lock/7_order_and_later.md`). Limits, thresholds, margins, budgets and failed checks stay his,
  and so do pinned stress numbers outside the "if shown" scope. Never lower a limit or narrow a check to get a pass.
- **Gate the order with `hold` and `release`**, not by editing deps. The run picks merges first, then rework, then
  todo, then the task with the most dependents, then queue order. A task with no dependents goes last among todo
  tasks: hold the others until it has a worker, and release them if a worker would otherwise sit idle.
  `IDLE_WORKER` says when.
- **Adding tasks live:** write the spec first and edit `QUEUE.json` last. Insert entries as text, because the file
  mixes `\u` escapes and plain characters, so a `json.dump` round trip rewrites unrelated lines. Commit only when
  `live.json` shows an empty merge train.
- **Memory:** the page file can grow (16 to 32 GB here), so low free commit is a soft limit and low free RAM is
  the real alarm. Free your own processes first (twin server, leftover headless Edge whose `--user-data-dir` is
  in a worktree's scratch), then consider fewer workers, and tell Gabriel before that step.
- **Pausing a worker:** tell it to loop on a sleep inside a tool call. Never let a headless worker end its turn:
  it exits and the task restarts blind.
- **Check before reporting.** A worker's summary is a claim: read the handoff, the diff or the test result first.
