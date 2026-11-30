# BOOT-01 and BOOT-03: MSI bootstrap, Part 1

2026-11-30, bootstrap session on the MSI, Gabriel present. Everything below was observed on this PC.

## Result

| Step | Result |
|---|---|
| 1 Tools | hostname `MSI`; git 2.56.1.windows.1; Claude Code 2.1.332 (WinGet, `claude.exe`); venv Python 3.12.10; 207 GB free on `C:` |
| 2 Folders | `C:\PX2work\{locks,logs,run,wt}` |
| 3 Import | 120 twin files + 26 ops files, compared against the sources with a robocopy dry run: identical, exclusions respected |
| 4 Public check | No credential or token pattern. Largest file 6.6 MB (`data/cad_snapshots/2026-11-30_trigger_zone_envelope.json`). Gabriel was shown what becomes public (first name, `C:\Users\gabri\...` paths, the CAD snapshot's SolidWorks paths, the trigger_v2 media) and chose to push as is |
| 5 Git | `main` pushed, first commit `17b3fee`. The remote was empty |
| 6 Python | Editable install of `px2-twin` (pointing at OneDrive) uninstalled; `px2_twin` imports from the clone. `ops/run/requirements.lock.txt` written. **29 passed** in 169 s, run from `C:\PX2work\main` |
| 7 Models | `claude-fable-5-2` and `claude-opus-5-5` both answer headless; `modelUsage` in the JSON names the model asked for. Identifiers in `pcs.json` are right |
| 8 Headless command line | Run through `loop.run_claude` in the clone `C:\PX2work\wt\_boot`: file write, pytest, `git add/commit/push`, helper `status` and `lock`, write under `C:\PX2work\run`, read under OneDrive. **0 permission denials, no allow rule needed.** `settings.seed.json` therefore has an empty list |
| 9 SolidWorks MCP | Registered at user scope as `solidworks`. Headless: `sw_ping` answered ("SolidWorks 33.5.0 répond"), `sw_run_script` and `sw_api_lookup` ran, 0 denials. Done while the desktop app's two copies of the server were running, so several servers can be attached to SolidWorks at once |
| 10 Old setup | `scratch\runner\STOP` created; `_MOVED.md` written in the old folder. The old runner's process was already gone (last heartbeat 20:03) |

## Where reality differed from BOOTSTRAP.md, and what was changed

1. **`C:\PX2work` and the import already existed** (created at 20:25 by an earlier attempt). Verified instead of redone.
2. **`.gitattributes` added (`* -text`).** Git for Windows has `core.autocrlf=true`; without this, each clone would rewrite line endings. Files are now stored byte for byte, identical on both PCs.
3. **Commits use the identity `px2-msi`** with a GitHub noreply address, as the helper does. No global git identity is set on this PC and none was added.
4. **The desktop app is the Store (MSIX) build.** There is no `%APPDATA%\Claude\claude_desktop_config.json`. The server command was read from the running processes and from `manifest.json` in `C:\Users\gabri\Documents\GitHub\GG-SolidWorks-MCP\sw2025`: that folder's `.venv\Scripts\python.exe` running `server.py`, no environment variables.
5. **Tool names for the command-line tool are prefixed:** `mcp__solidworks__sw_ping` and so on. Recorded in `ops/run/prompts/lanes/CAD.md`.
6. **Unattended sessions could see the Claude Docs connector of Gabriel's account** (and would see Google Drive, Microsoft 365 and Superhuman Mail if those were signed in). That is outside PX2 (North Star section 8). `claude_args` in `pcs.json` now ends with `--disallowed-tools` for those four connectors and for the Chrome extension. Checked: a session started that way lists only `mcp__solidworks`.
7. **Typing the headless command in PowerShell 5.1 truncates the prompt** at the first embedded double quote. `ops/run/boot_headless_test.py` runs the same test through `loop.run_claude` (`lane`, `tools`, `solidworks`). Winder should use it for Part 2 step 6.
9. **Model tiers changed by Gabriel during the bootstrap:** Opus 5.5 is the default for every lane, Fable 5.2 for the supervisor and the auditors, rework after a failed audit on Fable. `pcs.json`, `BOARD.json` (CORE-04 no longer pinned to Fable), `supervisor.md` and `ARCHITECTURE.md` section 10 say so. `loop.pick_model` resolves SUP and AUD-M to `claude-fable-5-2` and CAD to `claude-opus-5-5`.
8. `sw_tree` and `sw_screenshot` return an error when no document is open. Not a fault.

## Not checked yet

- The desktop app's own copy of the MCP answering at the same moment as the command-line copy (both processes were alive together; nobody pinged from the desktop app during the test). To confirm when the operator session starts (step 15).
- `ensure_loops.py`, `loop.py` iterations and `merge-audited` on Windows: Part 3 (DRY-01).

## Reproduce

```
C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe C:\PX2work\main\ops\run\boot_headless_test.py lane
C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe C:\PX2work\main\ops\run\boot_headless_test.py tools
C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe C:\PX2work\main\ops\run\boot_headless_test.py solidworks
```

Session outputs of the bootstrap runs: `C:\PX2work\logs\BOOT\` on the MSI.
