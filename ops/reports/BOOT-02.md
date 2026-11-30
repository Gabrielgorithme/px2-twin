# BOOT-02: Winder bootstrap, Part 2

2026-11-30, bootstrap session on Winder, Gabriel present. Everything below was observed on this PC.

## Result

| Step | Result |
|---|---|
| 1 Tools | hostname `Winder`; git 2.52.0.windows.1; Claude Code 2.1.332; Pythons installed 3.10, 3.11, 3.13, 3.15; 348 GB free on `C:` |
| 2 Folders | `C:\PX2work\{locks,logs,run,wt}` |
| 3 Clone | `C:\PX2work\main` cloned from GitHub, at `2832393` (BOOT-01 and BOOT-03 done) after a pull |
| 4 Python | venv at `C:\Users\gabri\.venvs\px2-twin`, **Python 3.13.14** (the MSI's is 3.12.10). Every package of `ops/run/requirements.lock.txt` installed at the locked version, wheels only. **29 passed**, same count as the MSI |
| 5 `local.json` | `pc` = `WINDER`, this PC's python path, `onedrive_px2` = `C:\Users\gabri\OneDrive\PX2` |
| 6 Permissions | `settings.seed.json` has an empty allow list, so there was nothing to merge into `~/.claude/settings.json`. `boot_headless_test.py lane`: 9 steps ok (file write, pytest, `git add/commit/push`, helper `status` and `lock`, write under `C:\PX2work\run`, read under OneDrive), **0 permission denials**, model `claude-opus-5-5`, 90 s. `boot_headless_test.py tools`: no `mcp__` tool visible, so the connector block in `claude_args` works here too |
| 7 OneDrive | Gabriel confirmed that nothing on Winder writes under `OneDrive\PX2`. `Ops\README.md` was readable from a headless session |

## Where reality differed from BOOTSTRAP.md

1. **Started before the MSI had pushed the end of Part 1.** The first clone was at `17b3fee` (import only). The MSI's commits arrived during step 4 and were pulled before the tests and the headless runs reported here.
2. **Python minor version differs between the PCs** (3.13 here, 3.12 on the MSI). The locked package versions are identical and the suite gives the same count. If a numerical result ever differs between the PCs, this is the first thing to rule out; Python 3.12 is not installed on Winder.
3. **The throwaway branch `boot/perm-test` was deleted from the remote** after the lane test, as the test script says.
4. A global git identity exists on this PC (Gabriel's name). The helper and the loops pass their own (`px2-winder`), so it is not used by the run.

## Not checked yet

- `ensure_loops.py`, `loop.py` iterations and the full task cycle on Windows: Part 3 (DRY-01, drills).
- Fable headless from Winder (only AUD-W uses it here; confirmed on the MSI, same account).

## Reproduce

```
C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe -m pytest -q          (from C:\PX2work\main)
C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe C:\PX2work\main\ops\run\boot_headless_test.py lane
C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe C:\PX2work\main\ops\run\boot_headless_test.py tools
```

Session outputs: `C:\PX2work\logs\BOOT\` on Winder.

## Addendum, 23:05: cause of the personal identity on Winder commits (audit DRY-01.1, board G-04)

Observed on Winder at 23:01:

- The global git configuration of this PC has a name and an e-mail address set: Gabriel's own name and school address. That is the cause. Point 4 of "Where reality differed" above was wrong: the helper passes its own identity on its own commands, but a lane session's plain `git commit` in its clone fell back to the global one.
- The lane clones now carry a local identity: the local e-mail setting of `C:\PX2work\wt\<loop>` is the `px2-winder` noreply address for BAL, CORE, STR, TRIG and VIS (set by `loop.set_identity`, commit `144cc54`). A local value overrides the global one, so new lane commits are clean. The clones `AUD-W` and `_boot` have no local identity; neither commits code.
- The global identity was left as it is: it is Gabriel's setting for his other work on this PC.
- No `GIT_AUTHOR_*` or `GIT_COMMITTER_*` variable is set.

State of the loops at 23:01: CORE, TRIG, STR and BAL in backoff since about 21:44 on the 5-hour usage limit ("resets 11pm"); they retry by themselves (CORE at about 23:16). VIS is not listed for WINDER in `pcs.json` since the 21:33 supervisor tick, so the watchdog does not start it.
