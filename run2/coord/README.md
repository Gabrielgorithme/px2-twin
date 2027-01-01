# Coordinator toolkit (`run2/coord/`)

Tools and how-tos for the session that leads a run (the coordinator). The coordinator's rules (what it decides, what
it asks, how it plans and delegates) are in `C:\PX2work\COORDINATOR.md`; Gabriel's own file is in his PX2 folder
(`CLAUDE.md`, not in this public repo); the design rules are in `run2/DESIGN_LOCK.md`; how the orchestrator works is
in `run2/README.md`. Workers never use this folder.

Rule kept since Run 2: a problem that will come back gets a reusable tool here plus a line in this file, not just a
note in one session. Python below means the project's venv python (the one `start_run.ps1` uses).

## The tools

| Tool | What it does | How to run it |
|---|---|---|
| `coord.py` | Read-only views in a few capped lines, instead of hand-typed one-liners on `live.json`/`state.json` (Run 3: ~430 of them) and `cat` of job outputs (~290). `up`: start-of-session checks and the watch command. `state`: run, workers, merge, counts, parked tasks with the critical ones (open dependents) first, held-and-ready, main, Winder, questions, follow-ups, queue audit due, and Claude's sign-in when it is gone or ends within 7 days (`up` always shows its end; "sign-in end unknown" when `claude auth status` does not say). `task <ID>`: queue entry, state, card and picture, deps and dependents, handoff, last log lines. `out <job>`: tail of a background job's `.output` file (`-n 40`, `-g REGEX`). `msg <ID>`: which worker runs it and how to reach it. `queue-audit-done`: records a queue-level audit (the watch says QUEUE_AUDIT_DUE 25 merges later). | `python -I C:/PX2work/main/run2/coord/coord.py state` |
| `watch_once.sh` | The coordinator's watch (Gabriel 12-16, on re-armed 30-min Monitors: "I'm just worried about it consuming tokens"). Runs `watch_all.sh` (run events from `run_watch.py`, signs in the run log, and the SolidWorks watchdog's log `run2_state/sw_watchdog.log`; after SW_RESTARTED relay the new line of `run2_state/sw_restarts.md` to Gabriel and message the holder task), drops routine lines and exits only on an actionable event, or after 55 min quiet with one status line from `status_line.py`. Needs no task ids (an optional `"ID,ID"` first argument still gives one MILESTONE line). Keeps a marker `run2_state/coord_watch/watch.<winpid>.pid` while it runs, for the Stop hook. | As a background Bash job: `sh C:/PX2work/main/run2/coord/watch_once.sh`. Start it again after each wake, restart or compaction. Stopping a job can leave `run_watch.py` behind: check, and stop only your own. |
| `stop_check.sh` | Stop hook (Gabriel OK 12-19): blocks a coordinator from going idle while the run is live (`live.json` live and fresh) and no watch marker belongs to a running process. A coordinator is a session in `C:\PX2work` (not `wt2`) whose transcript has started `watch_once.sh`; the verdict is cached in `run2_state/coord_watch/coord.<session>`. Fails open. | Registered in `.claude/settings.json` (sessions in the repo) and in `C:\PX2work\.claude\settings.local.json` (the coordinator's folder). |
| `after_compact.sh` | SessionStart hook for a compacted chat (Gabriel OK 2027-01-01): prints `run2_state/AFTER_COMPACT.md` (the rules in short) and `coord.py state`. Prints only, fails open. | Registered in `C:\PX2work\.claude\settings.local.json`, matcher `compact`. |
| `blocked.py` | Windows that hold agents up in Fusion or SolidWorks (Gabriel 2027-01-01: "we need to make it so agents don't get stuck on these things so I can leave with peace of mind"; "Yes for Solidworks too"). Closes a "recover documents" window and a notice whose only button is OK or Close, never while somebody uses the PC; anything with a choice, or about money, terms, sign-in or saving is only reported: `WINDOW_BLOCKS` in the watch: look at it and settle it, or ask Gabriel. | The watch runs it every 30 s; `~/.claude/hooks/app-windows.ps1` runs it before each Fusion call and each SolidWorks script, in every session, and refuses the call with the window's text. By hand: `python -I run2/coord/blocked.py Fusion360.exe SLDWORKS.exe [--dry]`. Log: `run2_state/blocked_windows.log`. |
| `run_watch.py` | Constant run watch, read-only (but for its own `coord_watch/run_watch_said.json`: what was already said). One line per event: a task parked (`CRITICAL n waiting` when open tasks depend on it), rework, merge retry, merge done, red main, run down, Winder runner stale, Winder away on/off, Winder solve killed, memory low, dashboard down, SolidWorks crash or hang, idle worker, a free worker while held tasks are ready (HELD_IDLE), a submitted task still under its hold (HELD_SUBMITTED, once per hold: `submit` does not release, 12-30), Claude's sign-in ending within 7 days (SIGN_IN, once a day) or gone (at once; read every 30 min), an answer from Gabriel that needs the coordinator (ANSWER), new audit follow-ups (FOLLOW_UP), a queue audit due, a milestone. | Through `watch_once.sh`. Alone: `python -I C:/PX2work/main/run2/coord/run_watch.py [--milestone ID,...]`. |
| `asker.py` | The asker session's side of a question: `wait` blocks until `run2_state/questions/` has a new question (batches up to 4), `pending` lists open ones, `answer <ID> --choice "<label>" [--text "..."]` writes `<ID>.answer.json` and runs `run2.py answer <ID>`. File shapes: `run2/README.md`, "Questions to Gabriel". | Used by the asker session (brief: Gabriel's `OneDrive\PX2\px2_asker_brief.md`). |
| `start_run.ps1` | Starts SolidWorks if needed, the Winder FE runner if its heartbeat is stale, then `run2.py run --cad --workers N --skip-preflight --stay`, logging to `run2_state\<Log>`. | Detached: `Start-Process powershell -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-File','C:\PX2work\main\run2\coord\start_run.ps1','-Workers','3','-Log','run3.log' -WindowStyle Minimized` |
| `land.py` | Lands a coordinator branch on main: waits for a merge gap (live.json train and waiting empty), rebases the branch onto main, fast-forwards main, pushes. Never forces. It syncs the worktree itself: never merge main into a coordinator worktree by hand (Run 3 did it 74 times). Uncommitted changes stop it (LAND_FAIL); a branch with nothing new is fast-forwarded to main (NOTHING_TO_LAND); `--sync` fast-forwards only, to start new work. `--drain` holds the merge-ready tasks while trains run back to back, lands at the gap, releases them. | `python -I C:/PX2work/main/run2/coord/land.py --worktree C:/PX2work/wt2/coord_<short>` in the background. Prints `LANDED <sha>` or `LAND_FAIL`. |
| `winder_runner.py` | Runs the workers' Winder jobs through `fe_cache\_winder_queue` (req/resp JSON, `runner_alive.json` heartbeat with the busy lanes): CalculiX solves and `tools.fe.pyjob` Python FE jobs. Two lanes: a short job (<= 300 s and <= 6 GB expected, from the request, the last run of that job name or the .inp size) runs beside a long one when both peaks fit 12.5 GB (Winder: i7-8750H, 6 cores / 12 threads, 15.9 GB, read back 12-21). A long solve takes the short lane only to fill it (12-29): the lane is idle beside a running long job and no short job waits; up to 40k nodes at once, up to 90k after 5 idle minutes, first in line first, same memory rule. **Order:** higher priority first, then age; the priority is a number `priority` in the request or, for requests already waiting, `fe_cache\_winder_queue\priority.json` = `{"<request id or client pid>": 10}` (the file wins, default 0, read every pass; take the entry out when done, Windows reuses pids). It never stops a running job. **Wrong short estimates:** a job declared short whose last run took over 10 min counts as long; when a job holds the short lane for over 10 min, the waiting short jobs go before the long ones of the same priority until it ends; a long job that waits only for memory is not overtaken by the long ones behind it. With `winder_away.json` (`from`, `kill_at`, `note`) it serves solves on this PC from `from`, in order, a second one beside the first only when both fit (`room_beside`; `docs/fe/CALCULIX.md`, "A PC that solves for itself"; a 16 GB PC: one at a time), each once its careful peak fits the free memory (15 min alone: its expected peak; 60 min: an error), sends pyjobs back to run here, and at `kill_at` it kills what still runs on Winder and redoes solves here. Move the file to `_archive\` when Winder is back. | Started by `start_run.ps1`. Log: `run2_state\winder_runner.log`. To swap a running runner: wait until both `lanes` in `runner_alive.json` are null and stop its `pid`; the keeper starts the new one within 30 s. Waiting requests stay in the queue; a solve still running then starts again from zero, while the old one may go on on Winder. |
| `keep_runner.ps1` | Keeps `winder_runner.py` alive and logs each exit in `run2_state\winder_keeper.log`. Which PC solves: `run2_state\solve_host.json`, none = Winder (`docs/fe/CALCULIX.md`); it counts from the runner's next start. One keeper at a time. | Started by `start_run.ps1`. To stop it: create `run2_state\STOP_RUNNER`, then stop the runner's pid. |
| `winder_suite.py` | The waiting slow tests on Winder, beside the workers and through a heavy task's pause (Gabriel 12-22; `winder_suite: true` in QUEUE.json's settings, read at the run's start). A pass there takes the file off the list; a failure, a skip or no answer leaves it to this PC, which alone marks main red: such a file is run here on the main of the moment before anything else that waits, and after 90 min (`winder_settle_max_wait_s`) it no longer gives way to merges, nor, with 4 GB free, to a heavy task (12-22: three red files stayed unseen for a day). It stops while Winder is marked away. By hand: `winder_suite.py try <file>`. Winder's side: `winder_suite_setup.ps1` + `winder_suite_requirements.txt` (re-run after a package change here) |
| `gh_tests.py` | The same kind of batch on GitHub's free Windows machines (pilot 12-22, Gabriel: "let's offload to GitHub as much as it will optimize us"), for tests that need only the processor and light page tests; heavy page tests stay on a PC with a graphics card. `NOT_THERE` lists the files that stay here and why. Same pass rule as `winder_suite.py`. The repo is public: only counts, seconds and scrubbed reasons leave the machine; the workflow `.github/workflows/gh_tests.yml` has a read-only token and no secrets. The run sends its waiting slow files there with `gh_suite: true` in QUEUE.json's settings (read at the run's start; off by default), from `gh_suite_min_files` (5) files on and only for commits already on origin/main; a pass takes the file off the list, anything else is judged on this PC. Results: `run2_state\gh_suite.jsonl`. By hand: `gh_tests.py try <branch> <commit> <file>` |
| `winder_pyenv_setup.ps1` | Makes pyjob's Python on Winder: `C:\PX2work\winder_py\python` (python.org 3.12.10 embeddable, MD5 and signature checked; no installer, registry or PATH) with the wheels of `winder_py_requirements.txt` (numpy, scipy, pypardiso and MKL, msi's versions, hash-pinned, from PyPI), installed offline; checks a PARDISO solve. Done 12-21 with the owner's OK (1.07 GB). | Steps at the top of the file (msi downloads, scp, run on Winder). Remove it all: `Remove-Item -LiteralPath C:\PX2work\winder_py -Recurse -Force` on Winder. |
| `mem_guard.py` | Memory numbers and the top users by program. `--explorer` restarts Windows Explorer when it holds 6 GB or more of graphics memory (Gabriel 12-27: "Yes and anytime you want"); the watch does it by itself under 8 GB of free commit. | `python -I C:/PX2work/main/run2/coord/mem_guard.py --once` |
| `watch_agent.py` | Follow one worker's session live, in plain text (Claude workers; private reasoning is not in transcripts). | `python C:\PX2work\main\run2\coord\watch_agent.py <TASK-ID>` |
| `clean_profiles.py` | Removes leftover headless-Edge profiles of the browser tests from the worktrees' scratch (98 GB in four days, 12-12). List only unless `--delete`; deleting needs Gabriel's yes (12-12). | `python -I C:/PX2work/main/run2/coord/clean_profiles.py --before "YYYY-MM-DD HH:MM"`, read the list, then `--delete`. |
| `winder_sw.py` | Calls Winder's SolidWorks 2025 MCP through the SSH tunnel: any tool with JSON args, `--script` for `sw_run_script`, long jobs polled through `sw_job_result`; `check` / `job-copy` / `fetch` for job folders; `--read-only` (or `WINDER_SW_READ_ONLY=1`, which run2.py sets for a read-lane task) refuses any script with a save or edit call; `mcp-config` writes the native HTTP MCP entry. Exit 2 = tunnel down, 3 = Winder's MCP not answering, 4 = the tool or the script failed (a traceback is caught even without the MCP's error flag), 5 = refused here. | With the GG-SolidWorks-MCP venv: `.../GG-SolidWorks-MCP/sw2025/.venv/Scripts/python.exe C:/PX2work/main/run2/coord/winder_sw.py sw_ping` |
| `sw_windows.ps1` | Lists SolidWorks windows: a dialog (class #32770 with a title) versus a frozen or solver-busy process. `-Json`: pid, responding, CPU seconds, title (a ` *` = unsaved document) and windows of SLDWORKS and SLDEXITAPP, for `sw_watchdog.py`. | From the PowerShell tool (`powershell -File` from Bash is blocked by the execution policy). |
| `sw_watchdog.py` | Gabriel's 12-14 rule as a tool (started by `run2.py run --cad`; first real restart 12-21 15:32, 42 s): every 30 s it restarts a hard-crashed or hung SolidWorks: crash reporter SLDEXITAPP up; or not responding 3 min with flat CPU and silent COM while a task holds the lane; or the 12-17 spin-hang (30 min, no MCP job); or no process while a task holds the lane. Kill by pid, exactly one copy started, wait for COM, then `SW_RESTARTED` in `run2_state/sw_watchdog.log` (the watch reports it) and one line for Gabriel in `run2_state/sw_restarts.md`. Never touches a responding SolidWorks, one with a dialog open, one no task holds (it may be Gabriel's own session), or one with an unsaved document unless dead 30 min; reports `SW_DIALOG`, `SW_HUNG_NOT_TOUCHED`, `SW_MULTI` once. Rules in its docstring, tests `tests/test_sw_watchdog.py`. | `python -I C:/PX2work/main/run2/coord/sw_watchdog.py ensure` (starts the loop detached unless its heartbeat is fresh); `once` for a reading; `loop --dry-run` to watch without acting; `winder` only pings Winder (`WINDER_SW_DOWN` / `_UP`). Stop: create `run2_state/STOP_WATCHDOG`. |
| `cad_backup.py` | The orchestrator's CAD zip before a needs_sw dispatch, one per CAD state: when the newest zip's fingerprint (`<zip>.fp`) equals the current `cad_fingerprint`, no new zip, that path is the task's `CAD_BACKUP`. Never deletes, moves or overwrites a zip (moving old ones off OneDrive is Gabriel's call). Workers no longer zip a second time (`docs/cad/toolbox/CAD_TOOLBOX.md` step 1). | Called by `run2.py`. `python -I C:/PX2work/main/run2/coord/cad_backup.py status` shows whether the next backup would be reused. |
| `queue_lint.py` | Lints `QUEUE.json` (read-only): what `run2.py` refuses (fields, deps, cycles, `needs_sw` none / read / edit, `mem_class`, `est_h`, `tests_new`, `test_budget_min`), test paths that do not exist and are not in `tests_new`, a dependency between two non-SolidWorks tasks that share no path and has no `dep_reason`, a CAD edit with no resync queued after it, a `priority` nothing waits on. Exit 0 = no error (warnings printed), 1 = an error, 2 = a file unreadable. | `python -I C:/PX2work/main/run2/coord/queue_lint.py` after every `QUEUE.json` edit, before committing it (`--all` includes done tasks). |

State and logs stay in `C:\PX2work\run2_state` (not in git): `state.json`, `live.json`, `STATUS.md`,
`NEEDS_GABRIEL.md`, `MAIN_RED.md`, `FOLLOW_UPS.md`, `questions\`, `coord_watch\`, `inbox\`, the run log (it mixes
UTF-16 and UTF-8: drop the NUL bytes, as `coord.py` does).

## run2.py commands
From `C:\PX2work\main`: `python run2\run2.py <command>` with `status`, `stop` (takes no `--note`), `hold <ID> --note`,
`release <ID>`, `unblock <ID> --note "..."`, `escalate <ID> --note "..." --option "... (Recommended)" --option ... --picture <png>`, `answer <ID>` (applies an answer file), `reopen`,
`hand <ID> --note "coordinator agent: ..."` then `submit` (work built outside the queue still shows on the dashboard; it says "still HELD" when the task's hold is on: `release` it too),
`done`. `QUEUE.json` task changes are picked up live; only `settings` changes need a soft stop, a commit and a restart.

## Adding and changing tasks live
- The run reloads `QUEUE.json` from the working tree within seconds but starts workers from main's last commit: commit
  and land the spec first (`git add` new files), edit `QUEUE.json` last. On 12-05 three agents started without a spec.
- Insert entries as text: the file mixes `\u` escapes and plain characters, so a `json.dump` round trip rewrites
  unrelated lines. Keep its one-space indent and LF endings (tests demand LF).
- A task's `tests` names 2-5 files that test what it touches, never whole folders; the merge runs the rest. Every
  path must exist on main, or the spec must say the task creates it (12-21: TRIG-INSERT lost 30 min to a missing one).
- A task that edits CAD gets its resync task queued with it, depending on it (Run 3 added 11 resyncs late; the queue
  lint only warns).
- Order with `priority`; `hold` only for a real conflict, and release held tasks when HELD_IDLE says a worker is free.
- Never commit on main by hand while a task is merging: its fast-forward fails and burns a retry. Land with `land.py`.
- Before committing in a parked task's worktree, run `git branch --show-current` (12-12: 11 changes went to a
  detached checkout).
- Main red: read `MAIN_RED.md`, find the merge that did it, queue the fix at once. Do not work around the test.

## Workers
- `coord.py msg <ID>` names the worktree; ListAgents shows the workers as `w1-xx`, `w2-xx`; SendMessage reaches the
  running session at its next tool round (Gabriel 12-11). Put the same change in the spec so a rework or audit sees it.
- To pause a worker, tell it to loop on a sleep inside a tool call. A headless worker that ends its turn exits and the
  task restarts in a fresh session that knows nothing of the pause (12-05: CAD-CARW started a second SolidWorks).

## Checking a result before you report it
- A worker's summary is a claim: read the result block, the diff or the test result; spot-check any number behind a
  decision (12-03: a "276 MPa" turned out to be the 6061 yield from an unconfirmed CAD material). Audits can miss too.
- FE: screen several shapes on one mesh, then the two-density check on the winner only; a sharp corner does not
  converge and is never quoted as a stress; after a CAD change look for thin skins and slivers (12-12: a 0.1 mm skin
  became the worst spot); an FE-only shape is a proposal until the real CAD has been solved.
- Geometry questions: CAD read-back first, by the worker that has SolidWorks open (incident 12-18,
  `docs/incident_stale_geom/REPORT.md`); every review packet names the read-back it is based on.

## Memory (written on a PC of about 16 GB; the run's PC since 12-31 has 32)
- The usual cause of failed merges and killed solves. Free commit is the hard limit (a merge that runs out of it
  fails with MemoryError); low free RAM is the early sign. Heavy in-house FE (peak over 3 GB, `mem_class: heavy`) goes through
  `python -m tools.fe.pyjob ... --peak-gb <GB>`: on Winder when its runner is up, else here behind `tools/fe/memgate.py`,
  which waits until commit and RAM fit that job's own peak (at most 6 GB on a 16 GB PC, 11.7 on 32). No fixed "8 GB free" windows (12-21: one task waited 2 h
  for one, then ran in 11 min at 3.9 GB). Winder's runner has a short-job lane beside the long one (`winder_runner.py`).
  Gabriel keeps Fusion 360 open (7.9 GB on 12-08): it is not yours to close.
- Free your own processes first: the twin server, leftover headless Edge whose `--user-data-dir` is in a worktree's
  scratch (17 of them held 6.5 GB on 12-04). Then consider fewer workers, and tell Gabriel before that step.
- SolidWorks leaks (18 GB after a CAD session): with no SolidWorks task active, save copies of dirty docs, close all,
  restart it. Before a big solve, ask the other workers to hold their browser tests.

## SolidWorks
- One job at a time, with a backup first. His unsaved documents are never discarded without his yes. (Assemblies only: standing yes since 2027-01-01, `lock/6_solidworks.md`.) While he edits in
  SolidWorks, start no SolidWorks work and keep the CAD task parked until he says the part is saved and closed.
- Hard crash (an SLDEXITAPP window, or SLDWORKS not responding for over ~3 min with no task driving it): restart it
  without asking (Gabriel 12-14), then tell him. Steps: tell the CAD worker to save nothing; stop SLDEXITAPP and the
  crashed SLDWORKS by pid; start one with `explorer.exe "C:\Program Files\SOLIDWORKS Corp\SOLIDWORKS\SLDWORKS.exe"`
  from Bash (a `Start-Process` inside the PowerShell tool dies with the call); release or message the CAD task.
  "Not responding" during an export or a rebuild a task is driving is usually just busy: wait first.
  `sw_watchdog.py` does all of this by itself (table above); by hand only when it reports SW_RESTART_FAILED, SW_MULTI
  or SW_HUNG_NOT_TOUCHED, or is not running.
- **Every agent program sits on the right display (Gabriel 2027-01-01, rule in `CLAUDE.md`); the left one is an OLED.** `python -I C:/PX2work/main/run2/coord/right_display.py SLDWORKS.exe Fusion360.exe`
  moves their windows and dialogs over (`--dry` only looks). The watchdog does it after a restart of SolidWorks. Run it after every start of a program, and after screen control.
- Clear the selection before a STEP export, or only the selected item is written; check the exported volume.
- **Signing off a CAD resync (12-22, both skipped once and each cost a merge):** after its audit passes and BEFORE its merge, on its branch:
  the handoff's `cad_sync accept` commands, `pending --close`, then copy the accepted read from `data/cad_sync/pending/<date>_<tag>.json` to
  `data/cad_sync/records/` (`test_cad_sync` wants the reference to hold the newest record). Check `px2_twin.cad_stale.merge_problems` is empty and
  run the task's own tests with main merged in, then `release` (`submit` would send it to a second audit).

## Fusion 360 on the run's PC (first used 2027-01-01, tensioner experiment)
- His rule, 1 January: "I moved Fusion to the right display cause left is an oled". Keep every Fusion window on the
  right display, also after a restart. A dialog can open off screen: list the windows' positions before calling it stuck.
- Work only in new files in the Fusion project `AGENT-PRACTICE`. Read the cost line before every cloud job. Free reads
  "Account: Education. Required: -. Available: unlimited. Will Remain: -"; the credits figure on the study's own row is
  not a charge. Anything else there (terms, tokens, a balance going down, a purchase) is his: stop and ask.
- Scripts (fusion-bridge) do geometry, materials, saving and the camera. They cannot make a simulation or generative
  study: `adsk.sim` answers None, and switching workspace by script leaves it half loaded. Those steps need screen
  control, which he grants, and Fusion's own workspace menu by mouse. Only one session drives Fusion at a time.
- Generative study: a docked window can stop redrawing and look dead: drag it away from the edge. The study offers only
  library materials, not a document's own: take the stock one and scale the safety factor by the two yields. A "keep"
  body and a "no-go" body may not overlap even by rounding: shrink hole plugs by 0.05 mm. Gravity is on by default in
  every load case. Hidden bodies still count. Load cases: switch gravity off in the first one, then clone it. In a value box click, Ctrl+A, type: a triple click leaves the old text in. The STEP import joins split round faces again: split them in Fusion by script. The preview is local and free: run it before the cloud job.
- The mouse wheel zooms in when scrolled down; picking is surer with the camera set by script.

## SolidWorks on Winder (Gabriel 12-20)
- Route: this PC `127.0.0.1:8793` -> SSH tunnel -> Winder `127.0.0.1:8792/mcp`, the MCP in Gabriel's desktop session
  with SolidWorks 2025 open. The Host header must be 127.0.0.1 or localhost. On Winder a console window keeps it up.
- The coordinator keeps the tunnel open in the background:
  `ssh -F C:/PX2work/run2_state/winder/ssh_config -o BatchMode=yes -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 -N -L 127.0.0.1:8793:127.0.0.1:8792 winder`
  The host is resolved through that ssh config; never write its address anywhere.
  Start it outside the app (`Invoke-CimMethod Win32_Process -MethodName Create`, as on 12-22), then `winder_sw.py sw_ping`
  with the GG-SolidWorks-MCP venv's Python (its docstring; the others lack `mcp`). The watch says TUNNEL_DOWN when nothing listens on 8793.
- Copies only, in `C:/PX2work/sw_jobs/<TASK-ID>/` on Winder, made by `winder_sw.py job-copy` (SHA-256 checked against
  this PC's CAD, refuses on any difference); results back with `winder_sw.py fetch`. Never open or save a file inside
  Winder's OneDrive. No deletes on Winder except inside the task's own `sw_jobs` folder. Tunnel down: the task parks.
- `needs_sw` in `QUEUE.json`: `edit` (or `true`) edits Gabriel's CAD, this PC's SolidWorks only, one task at a time;
  `read` measures and reads back, never saves (Gabriel 12-21): Winder's SolidWorks when the tunnel answers and Winder
  is not away (one read task there at a time), else this PC's lane; `none` (or `false`) no SolidWorks. A read task on
  Winder gets `WINDER_SW_READ_ONLY=1`, so `winder_sw.py` refuses any save or edit call (exit 5). A task that must
  save anything is `edit`.
- `draft` (Gabriel 12-22, "Yes anything for efficiency": Winder may edit copies, the final change and save in his CAD only
  on this PC): the long part of a shape change (draft, margins, iterations) on copies in `sw_jobs/<TASK-ID>/`, while this
  PC's SolidWorks does something else. Single parts only, no assembly or mate. Cut such a change in two tasks: `X-DRAFT`
  (`draft`; hands over the source SHA-256, a replay script, STEP before / after, margins) and `X-CAD` (`edit`, depends on
  it: replays the script on his part, checks it against the draft's STEP, saves). If his part's SHA-256 changed since the
  draft, the replay is checked again before the save. `winder_sw.py` refuses a draft's edits outside its own folder, or
  while a document from Winder's OneDrive is open there, and fails the script if his CAD folder on Winder changed.
- Native MCP (`winder_sw.py mcp-config`): one persistent HTTP MCP session instead of a process per call. It bypasses
  `winder_sw.py`'s OneDrive refusal and read-only guard: give it to a task only once Winder's MCP runs with its own
  read-only mode and deny-paths (`SWMCP_READONLY=1`, `SWMCP_DENY_PATHS`).

## Rehearse on Winder, replay in his CAD (Gabriel 12-22)
"edit on copies and then just re do the same things really fast on msi once validated". `tools/cad_rehearse.py`, run with
the GG-SolidWorks-MCP venv's Python; how to write the edit script: skill `solidworks-rehearse-replay` in that repo.
- **Edit script:** `EDITS = [...]`, optional `NEEDS = [...]`, `def edit(root)`: only the final change, no path of its own, no
  save. `cad_rehearse.py check edit.py` says what is wrong with it. Keep it in `docs/cad/<TASK-ID>/`.
- **Winder away (`winder_away.json`, its `from` passed):** `rehearse` works on copies in this PC's `C:/PX2work/sw_jobs/` and SolidWorks; only for a task that holds the SolidWorks lane here (refused in the draft and read lanes).
- **`X-DRAFT` task (`needs_sw: draft`):** `cad_rehearse.py rehearse X-DRAFT edit.py`. Fresh copies in
  `sw_jobs/X-DRAFT/r_<time>/`, always in the draft lane (`WINDER_SW_DRAFT`); writes `edit.rehearsal.json` beside the script. Commit both.
- **`X-CAD` task (`needs_sw: edit`):** the run's own zip in `OneDrive/PX2/_backups` is the backup (a dated zip in
  `_archive` works too), close the parts, then `cad_rehearse.py replay X-DRAFT edit.py` (the id the rehearsal ran under). It
  refuses if his files, the script or the tool changed since, if no zip there holds exactly those files, if one of them
  is open, or if any document has unsaved changes. It saves only when the result equals the rehearsal (`PX2_TOL`), else
  closes unsaved, and writes `edit.replay.json`: `saved`, `not_saved`, or `check_by_hand` (compare with the zip first;
  it won't run again).
- Only the active configuration is compared; colours and annotations are not. Rehearsal proven live on a part
  (12-22); no assembly has been tried, and the replay on his real files is still unproven: watch the first one.
- Attempts stay in `sw_jobs/<TASK-ID>/` on Winder; nothing cleans them up yet.

## Winder FE and other notes
- Winder (Gabriel's second PC) runs the CalculiX solves through `winder_runner.py`; Abaqus Student is capped at 1000
  nodes, so CalculiX is the project's solver (`C:\PX2work\tools_ext\README.md`, `docs/fe/CALCULIX.md`).
- Gabriel writes to a running worker from the dashboard's full output view (12-27): the text goes to
  `run2_state/agent_msgs/<session id>/`, `hooks/pytest_budget.py` hands it over after the session's next command
  (`.seen.json` = handed over), and `FOLLOW_UPS.md` gets a line "Gabriel to <worker>".
  **Ignore that line** ("from now on when I message a worker just ignore it", Gabriel 12-27): tick it off, don't relay,
  repeat, add to or answer it. What the worker sends back for him, pass on as it is.
- The dashboard is `C:\PX2work\dashboard\server.py` on port 8765 (not in git: back up to `_archive\` before editing).
  The venv python spawns the base python, so one dashboard is two processes: check the port before starting another.
- The viewer's browser self-tests (`msedge --dump-dom`) must run from PowerShell: under Git Bash, Edge hands over to a
  detached browser and returns empty (12-04).
- Python with `-I` ignores PYTHONIOENCODING: use `sys.stdout.reconfigure(encoding="utf-8")`.
- A run started from a Claude terminal tab inherits `safe.bareRepository=explicit`; a test failing only in the merge
  suite may come from the launch environment.
- A wait-loop whose command line contains `run2.py ... run` matches the run's alive-check: wait on the pid (12-11).

## After a PC restart
1. `start_run.ps1` (above).
2. Dashboard: `Start-Process` of `python C:\PX2work\dashboard\server.py` (port 8765).
3. Twin server (8791): off since 12-21 by Gabriel's order; start it (`python -m px2_twin.cli serve --port 8791` from
   `C:\PX2work\main`) only when he asks, and stop it when he is done.
4. `coord.py up`, then the watch.
5. Tasks whose merge was cut off park as needs_human "git refused the merge": `unblock` them with "re-merge only".
6. Winder tunnel for SolidWorks on Winder (above), then `winder_sw.py sw_ping`.

`tailscale serve` survives restarts (8765, and 8791 when that server runs, for his phone).

## The asker (questions to Gabriel's phone)
Gabriel 12-19: "We need a way for you to send these questions with a Claude notification on my phone and a MQC in the
Claude app", held in another session so the coordinator is never blocked. Gabriel starts the asker session himself in
the desktop app with Remote Control on (a session started by another session cannot start sessions under Remote
Control), from his brief `OneDrive\PX2\px2_asker_brief.md`. It runs `asker.py wait` as a background job, asks, writes
the answer with `asker.py answer`, and waits again. It needs no session ids: the files are the interface. If no answer
file appears and `asker.py pending` shows the question unseen for over 10 min, the asker is down: tell Gabriel in one
line that it needs a restart, and keep working. Never ask with AskUserQuestion in your own session (Gabriel 12-21: "Ask
me questions through the px2 asker session so it doesn't interrupt your session if I don't answer").
A question that no parked task carries (a value to decide after a task merged, a batch before a family starts):
`run2.py ask <QUESTION-ID> --note "..." --option "... (Recommended)" --option "..." --picture <png>`, with an id that
is no task's. The watch reports its answer as an ANSWER line; you apply it.
