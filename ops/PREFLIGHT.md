# PX2 pre-flight

What has to be true on both PCs before the first night, and the tests that settle the open design questions in `ARCHITECTURE.md`. Each test has a pass condition and a fallback. Results go in `ops/reports/BOOT-05.md`.

Status on 2026-11-30, 19:47: step 2 below is done on both PCs (Claude Code 2.1.332, WinGet, signed in, `claude doctor` clean), and the GitHub repository exists. Nothing else has been run. `BOOTSTRAP.md` is the step-by-step version of this page for the bootstrap session; this page is the list of what must be true and what to fall back on.

## What only Gabriel can do (about 20 minutes)

1. Create the GitHub repository `px2-twin`. Done: https://github.com/Gabrielgorithme/px2-twin (public).
2. On each PC, install the Claude Code command-line tool and sign in:
   1. Open PowerShell (the prompt starts with `PS C:\`).
   2. Run `winget install Anthropic.ClaudeCode`. WinGet installs do not update themselves in the background, which is what we want during a night run. If WinGet is refused, use the native installer instead: `irm https://claude.ai/install.ps1 | iex`.
   3. Close PowerShell, open a new one, run `claude --version`. It prints a version number followed by `(Claude Code)`.
   4. Run `claude`. A browser window opens: sign in with the Max account. Back in the terminal, type `/exit`.
   5. Run `claude doctor` and keep the output.
3. On each PC, sign git in to GitHub when the browser window appears at the first push or clone.
4. On each PC, set Windows so it does not sleep on mains power, and pause Windows Update for the night. Keep the lid open.
5. On the MSI, in the Claude desktop app's settings, turn on computer use and "Keep computer awake". Current documentation places both under Settings > This computer > System; older versions of the app had them under General. Use whichever your version shows.
6. On Winder, keep OneDrive running but open nothing under `OneDrive\PX2` in SolidWorks.

Everything else is done by a bootstrap session on each PC.

## Checks (both PCs unless stated)

| # | Check | Pass | Fallback |
|---|---|---|---|
| P1 | `claude --version` and `claude doctor` in PowerShell | Version printed, no errors. Windows Application Control does not block the executable (it already blocks pip's `.exe` shims on the MSI). | If blocked: lanes run as desktop-app sessions started by hand before bed, one per lane, and the loop is lost. Fewer lanes, no automatic restart. |
| P2 | Headless smoke test in a scratch folder: `claude -p` in auto mode with prompts off edits a file and runs `python -m pytest -q` through the venv | Edit made, tests run, exit code 0, no denial in the output. Fable is the model in use. | Add explicit allow rules for the denied commands in `~/.claude/settings.json`. If Fable is not available headless, see P9. |
| P3 | **MSI only.** SolidWorks MCP from a headless run: `sw_ping` | Ping answers. The server is defined in `~/.claude.json` (the CLI does not read the desktop app's config). | CAD lane runs as a desktop-app session instead, started before bed, with a long task list. It loses the automatic restart. |
| P4 | Four headless runs at once on Winder, each running a short simulation | All finish. CPU and memory stay usable. No rate-limit error. | Reduce the number of parallel lanes; order: drop VIS first, then BAL. |
| P5 | Git round trip: commit on one PC, pull on the other. Plain git during bootstrap; again through the helper script once BOOT-04 has written it | Works both ways, including a forced conflict on an ops file. | Fix before going further. No fallback: git is the spine. |
| P6 | Twin tests in the new clone | 29 pass on each PC. | Fix the environment (paths, packages) before starting lanes. |
| P7 | **MSI only.** Operator: one desktop-app session, computer use approved for SolidWorks and File Explorer, left idle 40 minutes, then asked to click in SolidWorks | Still approved, acts without a prompt. It can be woken on a timer (a `/loop` if the desktop app has it, otherwise a long-running wait inside one turn). | No GUI recovery at night. CAD problems that need the screen are parked until morning. The rest is unaffected. |
| P8 | Disk: free space on `C:` | More than 30 GB on each PC. | Clear before starting. |
| P9 | Usage: which plan, and what a headless run prints when a limit is hit | The loop recognises the message and sleeps instead of spinning. | Loop treats any non-zero exit as "sleep 15 min". |
| P10 | Cloud watchdog: a test line in `ops/health/events.jsonl` | Push arrives on the phone within the hour. | Morning report only. |
| P11 | **MSI only.** OneDrive: SolidWorks files are fully downloaded, not cloud-only placeholders | `PX2.SLDASM` opens with no missing references. | Force a full download of the PX2 folder. |
| P12 | Auto-update: does the command-line tool update itself in the background? | Installed with WinGet, which does not update in the background. Nothing to do. | — |

## Drills (after the checks, with Gabriel watching)

| # | Break it | Expected |
|---|---|---|
| D1 | Kill `SLDWORKS.exe` while the CAD worker is mid-task | The worker notices, restarts SolidWorks, reopens the last save, continues or retries the step. No GUI used. |
| D2 | Kill a lane's loop process on Winder | Winder's watchdog window reports it and restarts the loop within a minute. The task resumes from its branch. |
| D3 | Open a modal dialog in SolidWorks by hand, then let the CAD worker run | Ping times out. Worker kills and restarts SolidWorks. If that is refused, a GUI request reaches the operator and it dismisses the dialog. |
| D4 | Unplug the network on Winder for five minutes | Lanes fail their pushes, retry, and catch up. No lost work. |
| D5 | Give a lane a task whose acceptance check cannot pass | Three audit failures, then parked with the reports. The lane moves to its next task. It does not edit the check. |

A drill that fails gets a written fallback before the night starts, or the lane it concerns does not run unattended.

## Order for the evening

Follow `BOOTSTRAP.md`: Part 1 on the MSI, Part 2 on Winder, Part 3 on both with Gabriel watching (start the watchdogs, watch DRY-01 complete, run the drills, start the operator session).
