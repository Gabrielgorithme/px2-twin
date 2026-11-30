# Audit DRY-01 #2 — PASS
Branch `task/DRY-01`, commit `26659ea7a770094e0e1341b44be75075bc01961c` (base `cff8b42`), 2026-11-30 / 12-01 night, auditor AUD-W on WINDER.

No finding. The one finding of audit #1 (personal identity on the commit) is fixed, and the document's values were re-measured by me on the PC that produced them.

## What it has to do (A.1, my words)
No physics. `docs/core/dry_run.md` must state truthfully the PC that produced it, the Python version of the interpreter named in the task file, and the number of tests that pass at this commit. The branch must add only that document and the lane report, touch no test, threshold or check, and carry no personal data, including in commit metadata (public repository; task note SUP 21:30: only the `px2-winder` noreply address ahead of `origin/main`). The state chain of acceptance line 2 is produced by the loops, not by the builder.

## Assumptions: mine vs the builder's
Measured by me on Winder before reading the doc or the report.

| Item | Mine (measured unless said) | Builder's doc | Agree |
|---|---|---|---|
| PC | `hostname` -> `Winder`; lane CORE `machine` = WINDER in `ops/BOARD.json` | WINDER (`hostname` returns `Winder`) | yes |
| Python | 3.13.14 (`sys.version`, interpreter of the task file) | 3.13.14, same path | yes |
| Tests collected | 29 | 29 | yes |
| Tests passing | 29 passed, 0 failed, 0 skipped, 0 error, 1 warning, exit 0, at `26659ea` | 29 passed, 0 failed, 0 skipped, 1 warning, exit 0 | yes |
| Suite duration on Winder | 654.76 s (one run, other lanes running) | 667.17 s | yes, within load noise |
| Files changed | 2 added, 0 modified | 2 | yes |
| Commit identity, 2 commits ahead of base | author and committer `px2-winder`, noreply address, both commits | same | yes |

## Earlier finding
| # of audit 1 | Status | Evidence (measured) |
|---|---|---|
| 1, personal name and address on `55db063` | Fixed | `git log cff8b42..HEAD --format="%ae %ce"`: 2 commits, 4 fields, all the `px2-winder` noreply address. `origin/task/DRY-01` = `26659ea`. `git branch -a --contains 55db063` empty after a fetch; `git ls-remote origin` (10 refs) has no ref at `55db063`. `origin/main`: 0 author or committer fields outside the noreply domain. The diff contains no personal address or name (0 matches). |

The four requested points of audit #1 are each answered in the report: cause investigated (global identity of the Windows account plus a clone-level one, confirmed by me in my own clone with `git config --show-origin --get-all user.email`: two entries, global file and `.git/config`; no `GIT_AUTHOR_*` / `GIT_COMMITTER_*` variable set); commit recreated; other lanes already with the supervisor; the purge left to Gabriel. The builder states honestly that why the clone identity was missing at 21:11 is not established. I cannot establish it either.

## Findings
| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| | None | | |

## Checked and fine
- Diff `cff8b42..26659ea`: `docs/core/dry_run.md` (+31) and `ops/reports/DRY-01.md` (+45), both added. No test, threshold, check definition or tolerance touched (F). `git diff --check` clean. Both paths are the lane's (`docs/core/` in CORE `owns`; its own report).
- Test count: `python -m pytest -o addopts="" -rA -p no:cacheprovider` -> `29 passed, 1 warning in 654.76s (0:10:54)`, exit 0, 29 `PASSED` lines, 0 `FAILED/ERROR/SKIPPED/XFAIL/XPASS`. `python -m pytest --collect-only` -> `29 tests collected`. Output in `C:\PX2work\run\AUD-W.scratch\pytest_rA.txt`.
- `pyproject.toml` line 33 `addopts = "-q"`: the doc's remark on `-qq` is true; the configuration is unchanged by the branch.
- The single warning is `StarletteDeprecationWarning` from `fastapi.testclient`, as stated.
- Report claims checked: `C:\PX2work\wt\_boot` has no clone-level `user.email` (measured, rc 1); the other-address commits on any ref are only on `origin/task/STR-01` (4 fields = 2 commits; 0 on every other ref, 11 refs checked); the slow-suite event is logged through the helper (`5e27af4` on main, 23:40); `ops/MORNING.md` item 3 carries the purge question for Gabriel. The "191 s on the MSI" quoted in the doc matches audit #1 (190.70 s).
- Provenance (H): no physical or simulated number. The values are observations of the PC, labelled measured, and they are.
- Acceptance 1: the three required values are stated and correct on the branch; "on main" follows from the merge.
- Acceptance 2: history through the helper: todo -> doing (21:06:39) -> needs_audit (21:11:07) -> auditing (21:11:24) -> rework (21:22:28) -> doing (23:22:33) -> needs_audit (23:40:28) -> auditing (23:52:11). Lane report and audit report #1 present. The chain has one rework loop more than the acceptance line lists; that is the loop working, and the builder says so.
- The branch was not modified by me. `git status --short --ignored` shows only `.pytest_cache/` (git-ignored, created by my collect-only run).

## Not checked, and why
- Why the clone identity was missing on Winder at 21:11: the clone config is rewritten each iteration, the evidence is gone. The builder's explanation (loop started from the earlier `loop.py`) is plausible and labelled not established.
- Whether `55db063` is still retrievable by SHA on GitHub: not queried. It is assumed to be, as audit #1 and the report both say. Only Gabriel can ask for the purge.
- The builder's own 667 s run: not reproducible as such; my run gave 654.76 s under comparable load.
- The suite on the MSI at this commit: I am on Winder. Audit #1 measured 29 passed there at `55db063` under 3.12.10; the file content relevant to tests is unchanged since.
- States audited -> done and the presence of the doc on `main`: they happen after this verdict.
- The clone-level identities of the BAL, CORE, STR, TRIG and VIS clones: outside my paths apart from reading; I checked only mine and `_boot`.
- Sections D, E and G of the standard: no simulation, part or geometry in this task.

## Out of scope, does not change the verdict
- `origin/task/STR-01` still carries 2 commits with the personal identity (measured at about 23:55). Already with the supervisor (STR-01 in rework, MORNING item 3).
- `C:\PX2work\wt\_boot` has no clone identity; a commit from it would take the personal global one. Belongs to CORE-07.
- The docstring of `set_identity` in `ops/run/loop.py` says these PCs have no global git identity; on Winder that is false (measured). CORE-07 should correct it.
- `python -m pytest -q` prints no pass count because of `addopts = "-q"`. Every lane counts dots. Worth a small CORE task.
- The suite takes about 11 minutes on Winder under load (654.76 s and 667.17 s, two independent runs) against about 191 s on the MSI.
