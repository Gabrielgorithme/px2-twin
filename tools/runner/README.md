# PX2 DigitalTwin command runner

Lets an agent that can only read and write files under `C:\Users\gabri\OneDrive\PX2` (no shell on the PC) run a small, fixed set of Python commands in the DigitalTwin venv.

## Start / stop

- **Start:** double-click `tools\runner\start_runner.bat`. A console window titled *PX2 DigitalTwin runner* opens and logs every job. Leave it open.
- Only one runner can run at a time (`scratch\runner\runner.lock` is held while it runs). A second start prints a message and exits.
- **Stop:** create an empty file `scratch\runner\STOP`. The runner finishes the current job, deletes `STOP`, writes `alive: false` to the heartbeat and exits. Closing the window or rebooting also stops it.
- **It does not survive a reboot.** Double-click the `.bat` again after restarting the PC.

## Is it alive?

`scratch\runner\heartbeat.json` is rewritten every 5 s:

```json
{"alive": true, "pid": 1234, "time": "2026-11-30T11:40:05.123+01:00", "epoch": 1796035205.1,
 "started": "...", "current_job": "pytest_001", "jobs_done": 3, "python": "C:\\...\\python.exe"}
```

Treat the runner as down if `alive` is false, or `epoch` is more than ~30 s old. OneDrive sync adds a few seconds of lag on the cloud side.

## Job format

Write `scratch\runner\queue\<id>.json`. `<id>` uses only letters, digits, `_`, `.` and `-` (max 80 characters).

```json
{"argv": ["python", "-m", "pytest", "-q"], "timeout_s": 900}
```

- `timeout_s` is optional. The default is 900 s and the maximum is 14400 s. On timeout the whole process tree is killed.
- The command runs with cwd = `DigitalTwin\`, no shell, stdin closed, `PYTHONUTF8=1`.
- Jobs run one at a time, oldest first. A finished job file is moved to `queue\done\`.

Result: `scratch\runner\out\<id>.json`. It is first written with `"status": "running"`, then replaced when the job ends:

```json
{"id": "pytest_001", "status": "done", "argv": [...], "exec_argv": [...], "cwd": "...",
 "timeout_s": 900, "exit_code": 0, "timed_out": false, "error": null,
 "stdout": "...", "stderr": "...", "start": "...", "end": "...", "duration_s": 186.3}
```

Wait for `"status": "done"`. A rejected job has `exit_code: null` and `error: "rejected: <reason>"`. Each stream is capped at 1,000,000 characters, keeping the tail.

## Allowlist

`argv[0]` must be the literal `"python"`. It is replaced by `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. Commands always go through `python.exe -m ...`, because Windows Application Control blocks the pip `.exe` shims. Only these forms are accepted:

| Form | Notes |
|---|---|
| `python -m pytest ...` | `--basetemp` is refused, because pytest empties that folder |
| `python -m tools.<name> ...` | one level only, e.g. `tools.latch_audit`; not `tools.runner` |
| `python -m px2_twin.cli ...` | |
| `python <file>.py ...` | file must exist and resolve under `DigitalTwin\scratch\` or `DigitalTwin\docs\` (relative paths are taken from `DigitalTwin\`) |

Everything else (other modules, `-c`, interpreter flags, other executables) is rejected with an error result.

The allowlist prevents accidents, but it is not a sandbox. Any `.py` file an agent writes under `scratch\` can be run, and that file can do anything the user account can do.

## Files

| Path | What |
|---|---|
| `tools\runner\runner.py` | the runner (standard library only) |
| `tools\runner\start_runner.bat` | launcher |
| `scratch\runner\queue\`, `queue\done\`, `out\` | jobs, finished jobs, results |
| `scratch\runner\heartbeat.json`, `runner.log`, `runner.lock` | liveness, log, single-instance lock |
