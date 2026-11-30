# PX2 bootstrap

For the bootstrap session on each PC. **Gabriel is present for this one**, and it is the last time anybody is. The Claude that designed this setup will not be reachable during the run, so everything it knew is in this folder. When this document and reality disagree, trust what you observe, fix the files, and write down what you changed.

Do the MSI first, then Winder.

## How Gabriel starts it

On the MSI, in PowerShell:

```
cd C:\Users\gabri\OneDrive\PX2\Ops
claude "Read BOOTSTRAP.md in this folder and carry it out for this PC. I am here to answer."
```

On Winder, the same from that PC's `OneDrive\PX2\Ops` folder, after the MSI has finished Part 1.

## What you are setting up

Read `README.md`, `NORTH_STAR.md` and `ARCHITECTURE.md` in this folder before you start. In short: a public GitHub repository is the spine; on each PC a console window runs `ensure_loops.py`, which keeps several loops alive; each loop starts one fresh headless `claude -p` session per task. The MSI runs the supervisor, the CAD lane and one auditor. Winder runs five lanes and one auditor.

The scripts in `run\` (`px2ops.py`, `loop.py`, `ensure_loops.py`) were written and tested on Linux against a local git remote with a stand-in for the `claude` command. The whole task cycle passed there: lane, audit with one rework, merge, a stalled session, a merge rejected by failing tests, and 24 simultaneous pushes from two machines. **They have never run on Windows or with the real `claude`.** Expect small things to fix: process killing, paths, flags. Fix them in the repository, not in a local copy.

Known facts, checked on 2026-11-30:
- Claude Code 2.1.332 is installed with WinGet on both PCs and signed in to a Max plan.
- Repository: https://github.com/Gabrielgorithme/px2-twin. It is **public**. Tell Gabriel once, at the start: everything pushed there (code, the ops documents with his name and preferences, CAD snapshots and meshes) is visible to anyone. If he wants it private he changes that in the repository's settings on GitHub now, and the phone alerts (step 12) then need the repository attached to his cloud sessions.
- The twin is in `C:\Users\gabri\OneDrive\PX2\DigitalTwin` on the MSI. It is not a git repository. Its venv is `C:\Users\gabri\.venvs\px2-twin`. Windows Application Control blocks pip's `.exe` shims there: always `python.exe -m pip`, `python.exe -m pytest`.
- The old file-queue runner was alive and idle at 19:04.
- The SolidWorks MCP ("SolidWorks 2025") is configured for the Claude desktop app on the MSI. The command-line tool does not read the desktop app's configuration.

## Part 1: MSI

1. **Tools.** `git --version` (Git for Windows; if missing, ask Gabriel to install it from git-scm.com and reopen PowerShell), `claude --version`, the venv's `python.exe --version`. `hostname` should be the MSI.

2. **Folders.** Create `C:\PX2work` with `locks`, `logs`, `run`, `wt`.

3. **Import the twin.** Copy `OneDrive\PX2\DigitalTwin` to `C:\PX2work\main`, excluding `audit_out`, `scratch`, `.pytest_cache`, every `__pycache__` and `*.egg-info`. Then:
   - copy `OneDrive\PX2\Ops\*` into `C:\PX2work\main\ops\` (this document included, and `run\` with its `prompts\`);
   - copy `ops\run\CLAUDE.md` to the repository root as `CLAUDE.md`;
   - if `docs\trigger_v2\05_review.md` is missing, copy it from `ops\seed\05_review.md`;
   - make sure `.gitignore` covers `__pycache__/`, `*.py[cod]`, `scratch/`, `audit_out/`, `.pytest_cache/`.

4. **Check before the first push, because the repository is public.** Search the import for anything that looks like a credential or token, and for files over 50 MB. Show Gabriel anything doubtful. Nothing from outside PX2.

5. **Git.** In `C:\PX2work\main`: `git init -b main`, add, commit, add the remote, push. Gabriel signs in to GitHub in the browser window when it appears. If the remote already has a commit (a README made on GitHub), merge it with `--allow-unrelated-histories` first.

6. **Python environment.**
   - `python.exe -m pip show px2-twin`: if the package is installed in the venv (editable, pointing at the OneDrive folder), uninstall it. Every clone must import its own code, which works when commands run from the clone's root.
   - Make sure these are installed: numpy, scipy, shapely, pydantic, fastapi, uvicorn, pytest, matplotlib, pillow, imageio-ffmpeg.
   - Write `python.exe -m pip freeze` to `ops\run\requirements.lock.txt` and commit it, so Winder installs the same versions.
   - Write `C:\PX2work\local.json`:
     ```json
     {"pc": "MSI", "python": "C:\\Users\\gabri\\.venvs\\px2-twin\\Scripts\\python.exe",
      "onedrive_px2": "C:\\Users\\gabri\\OneDrive\\PX2", "solidworks_exe": "<full path to SLDWORKS.exe>"}
     ```
   - In `C:\PX2work\main`: `python.exe -m pytest -q`. Record the count (29 passed on 2026-11-30).

7. **Models.** Two tiers are used: Fable 5.2 for design, physics, CAD, audits and the supervisor, and Opus 5.5 for mechanical work. `ops\run\pcs.json` maps the tier names to identifiers under `settings.models` (`claude-fable-5-2` and `claude-opus-5-5`, the API names). For each, run `claude -p "Reply with the single word ok" --model <id> --output-format json` and confirm from the JSON which model answered. Correct the identifiers in `pcs.json` if `claude --model` wants another form, and commit. If Fable cannot be selected headless, tell Gabriel now: it changes the plan.

8. **The real headless command line.** `loop.py` runs: `claude -p "<prompt>" --permission-mode auto --permission-prompts none --output-format json --model <id> --add-dir <dir> ...`, with the working directory in a clone. Reproduce that by hand in a scratch clone and ask the session to do what a lane does: create a file, run `python.exe -m pytest -q`, run `git add`, `git commit`, `git push` to a throwaway branch, and call the helper (`python.exe ops\run\px2ops.py status`). Read `permission_denials` in the JSON output.
   - For each denial that is plainly part of a lane's job, add a narrowly scoped rule under `permissions.allow` in `C:\Users\gabri\.claude\settings.json`, and rerun until the list is empty.
   - Save the rules you ended with as `ops\run\settings.seed.json` and commit, so Winder starts from them.
   - If a flag is rejected, fix `claude_args` in `ops\run\pcs.json`.

9. **SolidWorks MCP for the command-line tool.**
   - Find how the desktop app starts the server: `%APPDATA%\Claude\claude_desktop_config.json`, or an installed extension under `%APPDATA%\Claude`. It is Gabriel's own GG-SolidWorks-MCP; ask him where it lives if it is not obvious.
   - Register the same command for the command-line tool at user scope (`claude mcp --help` gives the syntax), then `claude mcp list`.
   - With SolidWorks open, run a headless session that calls `sw_ping`. Add an allow rule for the server's tools if they are denied.
   - Check that the desktop app's copy of the server and this one can both talk to SolidWorks. If only one can at a time, the desktop app's copy must be disabled for the night, and the operator session loses the MCP (it keeps the screen).
   - Record the tool names as the CLI sees them in `ops\run\prompts\lanes\CAD.md` if they differ from `sw_ping`, `sw_run_script`, `sw_screenshot`, `sw_tree`, `sw_api_lookup`, `sw_job_result`.

10. **Retire the old setup, without deleting anything.**
    - Stop the old runner: create the empty file `OneDrive\PX2\DigitalTwin\scratch\runner\STOP`.
    - Write `OneDrive\PX2\DigitalTwin\_MOVED.md`: the twin now lives in the git repository `px2-twin`, working copy `C:\PX2work\main`; this folder is an archive and nobody writes here; the datasets in `audit_out` stay here and are read by path.

11. **Mark the setup tasks.** `python.exe ops\run\px2ops.py force-done BOOT-01 --by BOOT`, and BOOT-03 once step 9 passes.

Then tell Gabriel the MSI part is done and he can start Winder.

## Part 2: Winder

1. **Tools**, as on the MSI. Python 3.11 or later must exist (`py -0` lists what is installed). If not, ask Gabriel to install it from python.org.
2. **Folders**, as on the MSI.
3. **Clone.** `git clone https://github.com/Gabrielgorithme/px2-twin C:\PX2work\main`.
4. **Python environment.** Create the venv at `%USERPROFILE%\.venvs\px2-twin` (the `.bat` files expect that path). Install from `ops\run\requirements.lock.txt`. Run the tests; the count must match the MSI's.
5. **`C:\PX2work\local.json`** with `"pc": "WINDER"`, this PC's python path and its OneDrive PX2 path.
6. **Permissions.** Merge `ops\run\settings.seed.json` into this user's `.claude\settings.json`, then repeat the headless test of Part 1 step 8.
7. **OneDrive.** Confirm with Gabriel that nothing on Winder will write under `OneDrive\PX2`. The lanes read it (handoff, datasets); files may need to download on first read.
8. `force-done BOOT-02 --by BOOT`.

## Part 3: prove it, then start (both PCs, Gabriel watching)

12. **Phone alerts.** The hourly cloud watchdog already exists: a scheduled task named "PX2 cloud watchdog" in Gabriel's Claude account, created on 2026-11-30, running at 16 minutes past each hour (summary in `ops\run\prompts\cloud_watchdog.md`). It stays silent until `ops/health/` exists in the repository. To test it: `python.exe ops\run\px2ops.py event milestone "bootstrap test"`, and he should get a push at the next :16. `force-done BOOT-06` when it arrives. It reports events from the last 65 minutes only, and a PC that has been silent for 45 to 110 minutes.

13. **Start the watchdogs.** On each PC, double-click `C:\PX2work\main\ops\run\start_night.bat`. A console window titled "PX2 watchdog" opens and stays open. It starts the loops for that PC (it finds the PC by the `pc` field of `local.json`) and keeps Windows awake while it runs.
    - First thing to look at: `C:\PX2work\logs\<loop>\loop.out` on each PC, and `python.exe ops\run\ensure_loops.py status`.
    - The CORE lane's first task is **DRY-01**, a deliberately tiny task. Watch it go `doing` → `needs_audit` → `auditing` → `audited` → `done` (`px2ops.py status`). That is the whole machine working once. If it sticks anywhere, fix that before anything else. `force-done BOOT-04` when DRY-01 is done.

14. **Drills.** Do them while the loops are running real tasks.

    | # | Break it | Must happen |
    |---|---|---|
    | D1 | On the MSI, kill `SLDWORKS.exe` while the CAD lane is working | The CAD session notices, restarts SolidWorks from the shell, reopens PX2, continues. An `info` event records it. |
    | D2 | On Winder, kill one lane's `python.exe loop.py` process | The watchdog window reports it and restarts the loop within a minute. The task resumes on its branch. |
    | D3 | On the MSI, open a modal dialog in SolidWorks by hand and leave it | The CAD session's ping fails; it kills and restarts SolidWorks. |
    | D4 | On Winder, disable the network for five minutes | Sessions and pushes fail, loops back off, everything catches up afterwards. Nothing lost. |
    | D5 | Kill a running `claude` session on either PC | The loop logs a non-zero exit, backs off two minutes, and starts a new session that continues from the branch and the wip note. |

    Write each result in `ops\reports\BOOT-05.md` (commit it on main through `px2ops.py commit-ops`). A drill that fails gets fixed, or gets a written decision that the lane concerned does not run unattended. Then `force-done BOOT-05`.

15. **Operator.** On the MSI, Gabriel opens the Claude desktop app, a new Code session in `C:\PX2work\main`, and pastes the text below the line in `ops\run\prompts\operator.md`. He answers its approval prompts for SolidWorks and File Explorer. He leaves the app open.

16. **Before he goes to bed,** give Gabriel this, filled in:
    - both watchdog windows open, loops listed and alive;
    - DRY-01 done;
    - drills D1 to D5: pass or the fallback;
    - Fable confirmed as the model; number of sessions running;
    - phone alert test received or not;
    - Windows Update paused and sleep disabled on both PCs (the watchdog asks Windows to stay awake, but a forced update restart would still end the run; a restart needs him to double-click `start_night.bat` again);
    - how to stop: double-click `stop_night.bat` (loops finish their current session), or close the watchdog window (everything on that PC stops at once);
    - where to look in the morning: `OneDrive\PX2\Ops\MORNING.md` on his phone, or `ops/MORNING.md` on GitHub.

## If something here cannot be made to work

- **The command-line tool is blocked or cannot run headless on a PC.** Run that PC's lanes as desktop-app Code sessions started by hand, one per lane, each given: "Read `ops/run/prompts/lane.md` and `ops/run/prompts/lanes/<LANE>.md`, then work through the tasks of lane <LANE> in `ops/BOARD.json` in order, using the helper for every state change." There is no automatic restart in that mode; say so to Gabriel.
- **The SolidWorks MCP cannot be reached headless.** Run the CAD lane the same way, in the desktop app, where the MCP already works.
- **Fable is not selectable headless.** Ask Gabriel which model to use instead before starting.
- **The helper's git operations fail on Windows.** The scripts are short. Read `px2ops.py` (`mutate` is the core: pull with rebase, write, commit only its own paths, push, retry) and fix it. Keep the property that two PCs pushing at once never lose a change.
