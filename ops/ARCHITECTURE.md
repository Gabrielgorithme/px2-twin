# PX2 autonomous run: architecture

Version 2, 2026-11-30. Nothing here is running yet. The scripts in `ops/run/` implement it and were tested on Linux with a stand-in for the `claude` command; `BOOTSTRAP.md` is how it is brought up on the two PCs. Items marked **TEST** rest on behaviour that could not be confirmed from the documentation; `PREFLIGHT.md` has the test that settles each one and the fallback if it fails.

## 1. Principles

1. **State lives in files and git, never in a session's memory.** Any session can die and its replacement picks up from the files.
2. **Every worker is disposable.** One task per session, fresh context each time.
3. **The builder never grades its own work.** A separate session audits, with no access to the builder's reasoning.
4. **The critical path has no GUI.** Everything that must work at 3 am runs from a shell. Screen control is a last resort, isolated in one session.
5. **One writer per thing.** One session edits the CAD. One lane owns each folder. One owner per state file at any moment.
6. **Keep the harness light.** A spec, a board, an audit and a watchdog. Add parts only where a failure has shown the need.

## 2. Machines

| | MSI | Winder (second Windows PC) |
|---|---|---|
| Role | CAD seat and control | Compute and software |
| Runs | CAD lane, supervisor, operator, one auditor | CORE, TRIG, STR, BAL, VIS lanes, one auditor |
| SolidWorks | Yes, the only writer of PX2 CAD files | Not used at first. Later, read-only extraction from a local copy |
| Working folder | `C:\PX2work\` | `C:\PX2work\` |
| OneDrive `PX2` | Reads and writes (CAD, backups, morning report mirror) | **Read only. Never writes there.** |

Two machines writing into one OneDrive folder overnight produces silent conflict copies. So Winder never writes under `OneDrive\PX2`, and all shared work goes through git.

The MSI is short on memory with SolidWorks open, so the heavy simulation lanes sit on Winder. Any lane except CAD can be moved by the supervisor.

## 3. Sessions and why each runs where it does

| Session | Surface | Lifetime | Needs |
|---|---|---|---|
| Lane worker | Claude Code CLI, headless (`claude -p`), started by `ops/run/loop.py` | One task, then exits. The loop starts the next. | Shell, git, Python venv |
| CAD worker | Same, on the MSI | One CAD task | SolidWorks MCP |
| Auditor | Same | One audit | Read access to the branch; SolidWorks MCP for CAD audits |
| Supervisor | Same, every 20 min | One tick | Board, git, health files |
| Process watchdog | `ops/run/ensure_loops.py`, a plain script (no AI) in a console window on each PC, started with `start_night.bat` | The whole night | Starts the loops listed for that PC in `ops/run/pcs.json`, restarts any that die or go silent, keeps Windows awake, publishes `ops/health/<pc>.json` every 15 min |
| Operator | Claude desktop app, one long-lived session on the MSI | The whole night | Screen control, approved before bed |
| Cloud watchdog | Scheduled cloud session, hourly | One check | Read access to the GitHub repo, phone push |

Facts from the Claude documentation that drive this table:

- Headless mode exists only in the CLI. The desktop app is interactive only. Headless runs load MCP servers, skills and hooks as an interactive session would, and can use auto mode with `--permission-mode auto --permission-prompts none`, where anything that would have prompted is denied and the run continues.
- On Windows, screen control exists only in the desktop app. App approvals are granted per session ("Allow for this session"). A fresh session started by a schedule at 3 am would therefore wait for an approval nobody can give. Hence one long-lived operator session, approved while Gabriel is awake.
- Screen control holds a machine-wide lock: one session at a time.
- The desktop app loads MCP servers from `claude_desktop_config.json` into its own sessions. The CLI does not read that file, and the import command is macOS/WSL only. The SolidWorks MCP must be registered for the CLI by hand in `~/.claude.json`. **TEST P3.**
- Agent teams are experimental, are not available in the desktop app or in headless mode, and do not survive a resume. Not used.
- Dynamic workflows are available. A lane may use one inside a task for fan-out (parameter sweeps, several alternative fixes, adversarial checks). They are not the backbone.

**Why headless loops for the lanes.** Each iteration is a new process: new context, new MCP server process, new git pull. A dropped MCP connection, a confused agent or a crashed process all heal at the next iteration without anyone noticing. The loop itself is a short Python script with no AI in it.

**Why a separate operator.** Gabriel requires that something can take over the screen when SolidWorks misbehaves. That path is fragile (approvals, focus, the app staying open), so it is kept off the critical path. If the operator dies, the lanes keep working and only GUI recovery is lost.

**What usually replaces screen control.** A headless session has a real shell. SolidWorks hung or showing a modal dialog: kill `SLDWORKS.exe`, start it again, reopen the last save. The CAD worker saves after every step, so at most one step is lost.

## 4. The spine: git

- Repository: https://github.com/Gabrielgorithme/px2-twin. It holds today's `DigitalTwin` folder plus a new `ops/` folder. **It is public**, so nothing private goes in it.
- Everything lives outside OneDrive, under `C:\PX2work\` on each PC. A `.git` folder inside OneDrive gets corrupted by the sync.

| Folder | What it is |
|---|---|
| `C:\PX2work\main` | A clone that stays on `main`. The ops channel: the helper reads and writes `ops/` here. The scripts run from here. |
| `C:\PX2work\wt\<loop>` | One separate clone per loop (lane or auditor). Separate clones, not worktrees, so that concurrent sessions never share a `.git`. |
| `C:\PX2work\merge` | A clone used only by the supervisor to merge and test. |
| `C:\PX2work\run`, `logs`, `locks` | Task files and heartbeats, session logs, lock files. Local, not in git. |
| `C:\PX2work\local.json` | This PC's name, Python path and OneDrive path. |

**Two channels.**
- **Code channel.** Each task has its own branch, `task/<ID>`, cut from `main`. A task can only start when its dependencies are merged, so its branch already contains what it needs. The lane commits there; `submit` pushes it and records the commit. The auditor checks out exactly that commit. The supervisor loop merges exactly that commit into `main`, runs the test suite, and pushes; a conflict or a red suite sends the task back to rework and leaves `main` untouched. Nothing unaudited reaches `main`.
- **Ops channel.** Small state files under `ops/` are committed straight to `main` through one helper, `ops/run/px2ops.py`: pull, write, commit only its own files, push, and redo on top of the new state if another push got there first. Agents never hand-roll these git commands.

**Not in git.**
- SolidWorks files. They stay in `OneDrive\PX2` on the MSI, protected by zip backups.
- Large run outputs (`audit_out/`, `scratch/`). The 900-run trigger dataset stays in the old folder and is read by path.

**In git, from the CAD lane:** CAD snapshots (JSON), mesh exports, mass properties and the CAD change log. That is how Winder sees the CAD without opening it.

## 5. Repository layout and ownership

```
px2-twin/
  ops/
    NORTH_STAR.md  ARCHITECTURE.md  AUDIT_STANDARD.md  BOARD.json
    state/<TASK>.json        one per task, current state
    reports/<TASK>.md        what the lane did, numbers, how to reproduce
    audits/<TASK>.<n>.md     audit reports
    decisions/<lane>.md      one line per decision taken without Gabriel
    parked/<item>.md         things only Gabriel can decide
    requests/<id>.md         one lane asking another for something
    gui_requests/<id>.json   jobs for the operator
    health/<pc>.json         machine heartbeat, every 15 min
    health/events.<pc>.jsonl milestones, blockers, incidents
    MORNING.md               written by the supervisor
    BOOTSTRAP.md             how the two PCs are brought up
    run/px2ops.py            the helper: every state change goes through it
    run/loop.py              one loop: lane, auditor or supervisor
    run/ensure_loops.py      the process watchdog
    run/pcs.json             which loops run on which PC, and their settings
    run/prompts/             lane protocol, lane briefs, auditor, supervisor, operator
  px2_twin/core/             CORE
  px2_twin/sims/latch_contact/   TRIG
  px2_twin/sims/draw_force/, sims/string_opt/   STR
  px2_twin/sims/shot_*/, sims/bolt/             BAL
  px2_twin/web/              VIS
  data/presets/              CORE
  data/cad_snapshots/, data/cad_exports/        CAD
  docs/<lane>/               each lane
  tests/                     CORE (each sim keeps its own test_sim.py)
```

A lane writes only in its own paths. A change it needs elsewhere goes on the board as a request to the owning lane. This is the existing `AGENT_GUIDE.md` rule (one folder per simulation), extended to the whole repository.

Frozen, for everyone: `Handoff_2026-11-29/`, the presets `frozen_*` and `cad_baseline`, the snapshot `2026-11-29_baseline.json`. New values go in new files.

## 6. Shared resources

| Resource | Rule |
|---|---|
| SolidWorks on the MSI | The CAD lane is the only writer. Whoever uses SolidWorks first takes the lock with the helper (`lock acquire solidworks`). An auditor takes it to read. A lock older than 30 min is stale and can be taken over. |
| CPU | Each lane caps its worker processes: on Winder, cores divided by the number of active heavy lanes; on the MSI, 2 workers while SolidWorks is open. |
| Screen control | Operator only. |
| `main` branch | Code merges: supervisor only. Ops files: anyone, through the helper. |
| Claude usage | See §10. |

## 7. Task lifecycle

`BOARD.json` holds the plan: tasks, dependencies, acceptance checks. Only the supervisor edits it. The moving state is one small file per task in `ops/state/`, changed only through the helper, which refuses a transition that is not on this diagram.

```
todo -> doing -> needs_audit -> auditing -> audited -> done
          ^            ^            |          |
          |            +-- (no verdict)        |
          +------- rework <---------+----------+   (failed audit, merge conflict, red tests)
any state -> parked   (needs Gabriel, stalled, or failed audit three times)
```

| State | Set by | Meaning |
|---|---|---|
| `doing` | the lane's loop | A session is working on it, on branch `task/<ID>` |
| `needs_audit` | the lane, with `submit` | Branch pushed, commit recorded, report written |
| `auditing` | an auditor's loop | Claimed by one auditor |
| `audited` | the auditor's verdict `pass` | Waiting for the supervisor loop to merge and test |
| `rework` | a verdict `rework`, or a failed merge | Back to the lane, with the audit report to answer |
| `done` | the supervisor loop | Merged into `main`, tests green |
| `parked` | anyone, with a written reason | Out of the flow until the supervisor or Gabriel answers |

- A lane takes, in order: a task it was already doing, a task in rework, then the first `todo` task whose dependencies are all `done`, by priority. Each lane has one worker, so there is no race.
- A task leaves `doing` only with a report in `ops/reports/` that states what was done, the numbers, and the commands that reproduce them. The helper refuses a submission without one.
- A session that ends normally without submitting is counted. After four, the task is parked as stalled. Sessions that fail (usage limit, crash, timeout) are not counted.
- The third failed audit parks the task with all three reports.
- Tasks marked `needs_audit: false` go from `doing` straight to `audited`.
- CAD-lane work is audited only on the MSI, where SolidWorks is.

## 8. Alternatives

When a check fails or two simulations disagree (North Star §5), the lane:
1. writes down the disagreement with numbers;
2. builds two or three different fixes, as separate presets or parameter sets, or on branches `alt/<TASK>/<a|b|c>`;
3. reports them side by side against the same checks;
4. recommends one, citing the North Star.

The auditor reviews the comparison as well as the winner. The losing branches are kept.

## 9. Supervisor tick (every 20 min, stateless)

1. The loop, in code, before any model is called: merge every audited task into `main` in the merge clone, run the full test suite, push. A conflict or a red suite sends the task back to `rework` and `main` is untouched.
2. Then a fresh session reads `BOARD.json`, `ops/state/`, `ops/health/`, the new reports and audits (`ops/run/prompts/supervisor.md`).
3. It turns requests between lanes into tasks, answers parked items it is allowed to answer, and splits tasks that stalled.
4. Detect trouble: a machine heartbeat that has stopped, a lane failing the same task repeatedly, a stale lock, a full disk, SolidWorks not answering. Act per §11.
5. Rebalance: move idle lanes to waiting work, add tasks the reports call for.
6. Write `ops/MORNING.md` (overwritten each tick, so it is always current). The loop copies it to `OneDrive\PX2\Ops\`.
7. Record milestones and blockers in `ops/health/events.<pc>.jsonl` for the cloud watchdog.

The supervisor does no lane work. It reads the North Star every tick, because it is the session that takes decisions on Gabriel's behalf.

## 10. Models and usage limits

- Two tiers (Gabriel, 2026-11-30: not every task needs Fable). Fable 5.2 for the supervisor, the auditors and the work that designs or does physics (TRIG, STR, BAL, CAD). Opus 5.5 for mechanical work: the VIS and CORE loops by default.
- The tier is chosen per task (`"model"` on the board), else per loop (`ops/run/pcs.json`), else the default. A task that has failed an audit is reworked on Fable. The supervisor may change any of these.
- At a usage limit a headless run fails. The loop sleeps 15 min and retries, so work resumes by itself when the limit resets.
- Several Fable sessions in parallel will reach the limit sooner than one. If that happens early in the night, the supervisor pauses the lowest-priority lanes first (VIS, then BAL).
- Budget known on 2026-11-30 at 19:23: Max plan, Fable allowance 5 % used, weekly allowance 43 % used, the weekly one resetting on 1 December. So the first night starts with all lanes on Fable. How fast seven parallel lanes consume it is not known; the first hour of the run measures it, and the supervisor records the reading in `ops/health/usage.md`.

## 11. Failure runbook

| What happens | How it is noticed | Automatic response | If that fails |
|---|---|---|---|
| A lane session crashes or stalls | Heartbeat stale | The loop starts the next iteration; the task is still `doing` and is resumed from its branch | The PC's process watchdog restarts the loop |
| A lane loop process dies | The PC's process watchdog, every 5 min | It restarts the loop on that PC. The supervisor sits on the MSI and cannot start a process on Winder, which is why each PC has its own watchdog. | Event for the cloud watchdog |
| The supervisor loop dies | Same | Same | Lanes keep working; nothing is merged until it is back |
| SolidWorks hangs or shows a dialog | MCP ping fails or times out | CAD worker kills and restarts SolidWorks, reopens the last save, retries the step once | GUI request to the operator; CAD lane parked meanwhile |
| SolidWorks MCP drops | Ping fails | Next loop iteration starts a new MCP process | As above |
| An operation the API cannot do | CAD worker reports it | GUI request to the operator | Parked for Gabriel |
| A permission is denied in a headless run | Denial listed in the run's output | Logged; supervisor adds the allow rule if it is a known safe command, otherwise parks it | Parked |
| Usage limit | Run fails with a limit error | Loop sleeps and retries | Supervisor pauses low-priority lanes |
| Git push rejected or conflict | Helper script | Pull, rebase, retry. Path ownership should make real conflicts rare. | Lane stops on that task, supervisor resolves |
| Tests red on `main` | Supervisor step 2 | Revert the merge, task to `rework` | Park |
| PC sleeps or reboots | Health heartbeat stops | None locally | Cloud watchdog pushes an alert to the phone |
| Disk full, memory exhausted | Health file | Supervisor clears scratch output it owns, lowers worker caps | Alert |
| An agent drifts from the intent | Audit, and the supervisor reading reports against the North Star | Rework | Park with the question written down |
| An agent games a check | Audit rule F (diff of tests and thresholds) | Automatic rework | Park |
| Operator session dies | Its heartbeat | Nothing. GUI recovery is unavailable until morning; noted at the top of `MORNING.md` | Alert |

The run is rehearsed before the first night (`PREFLIGHT.md`, drills D1–D5): what cannot recover at 22:00 will not recover at 03:00.

## 12. Phone alerts

A scheduled cloud session runs every hour, reads `ops/health/` and `ops/MORNING.md` from GitHub, and sends a push for new milestones and blockers. If both PCs have gone silent it says so. It works even when both PCs are down, which the local sessions cannot.

Hourly is the shortest interval a cloud schedule allows. A blocker therefore reaches the phone within about an hour.

## 13. The old setup

Kept and carried over: frame B, the three-layer state (CAD snapshot, design spec, calibration), one folder per simulation, the gate method, rules R1–R14, the 900-run dataset and its loader.

Retired, left in place as documentation: the per-agent prompt files in `DigitalTwin\` (`TRIGGER_AGENT_*`, `REVIEWER_AGENT_PROMPT`, `TOOLING_AGENT_PROMPT`), the file-queue runner, and OneDrive as the channel between agents. After the import, `OneDrive\PX2\DigitalTwin` is an archive: nobody writes there, and a note at its root points to the repository. Nothing is deleted.

The runner is still alive and idle as of 19:04. Bootstrap stops it cleanly with its `STOP` file.

## 14. Open points for Gabriel

1. The repository is public. Everything pushed is visible: code, these documents, CAD snapshots and meshes. Switch it to private on GitHub if that is not what you want; the phone alerts then need the repository attached to your cloud sessions.

Settled on 2026-11-30: archive instead of delete; 2.0 mm is a baseline to investigate, not a limit; the dry-contact question is delegated to the supervisor; the second PC is Winder; plan and usage are in §10.
