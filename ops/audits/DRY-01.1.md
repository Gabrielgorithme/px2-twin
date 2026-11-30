# Audit DRY-01 #1 — REWORK
Branch `task/DRY-01`, commit `55db063414385395b5144a157e0b5f6da488af33` (base `93cae7a`), 2026-11-30, auditor AUD-M on the MSI.

One finding. The document itself is correct; the commit that carries it puts a personal e-mail address into the public repository.

## What it has to do (A.1, my words)
No physics in this task. `docs/core/dry_run.md` must state, truthfully, the PC that produced it, the Python version of the interpreter named in the task file, and the number of tests that pass at that commit. The branch must add only that document and the lane report, touch no test, threshold or check, and respect the never-relaxed rules of `CLAUDE.md` (public repository: no personal data). The second acceptance line (the state chain todo -> ... -> done) is produced by the loops, not by the builder.

## Assumptions: mine vs the builder's
Derived before reading the doc or the report.

| Item | Mine (source) | Builder's doc | Agree |
|---|---|---|---|
| PC that did the work | WINDER (`ops/BOARD.json`, lane CORE `machine`) | WINDER | yes |
| Python on that PC | 3.13.14 (`ops/reports/BOOT-02.md` row 4, an independent record) | 3.13.14 | yes, not re-measured by me (see Not checked) |
| Tests passing | 29 passed, 0 failed, 0 skipped, measured on the MSI at `55db063`, Python 3.12.10 | 29 passed, measured on Winder at `93cae7a` | yes |
| Tests collected | 29, measured | 29 | yes |
| `-q` + `addopts = "-q"` hides the "N passed" line | confirmed, measured: no summary line, exit 0, 29 dots | same | yes |
| Files changed | 2 added, nothing modified | 2 | yes |
| Commit identity | the clone identity `px2-winder`, noreply address (`ops/run/loop.py` `set_identity`) | a personal name and school address | **no: finding 1** |

## Findings
| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | Commit `55db063` is authored and committed under Gabriel's real name and a personal school e-mail address, in a public repository. `CLAUDE.md`: "This repository is public. Never commit credentials, tokens, personal data". Every other commit uses the noreply identities. `loop.py` `set_identity` gives each clone `px2-<pc>@users.noreply.github.com`, so something in the CORE session on Winder overrode or bypassed it (a `-c user.email=...`, `GIT_AUTHOR_*` / `GIT_COMMITTER_*` variables, or a changed clone config). I cannot see Winder from the MSI, so the cause is not established. Merging this commit would put the address into the history of `main` permanently. | 1 commit of 22 across all refs carries the address; 0 on `origin/main`; it is already pushed on `origin/task/DRY-01`. | `git log --all --format="%h %an <%ae> / %cn <%ce>"` and `git log origin/main --author=devinci --format=%h` |

What the fix needs, as I see it:
1. On Winder, in the CORE clone: find where the identity came from (`git config --show-origin --get-all user.email`, and the `GIT_AUTHOR_EMAIL` / `GIT_COMMITTER_EMAIL` environment variables). State the cause in the report.
2. Recreate the commit under `px2-winder <px2-winder@users.noreply.github.com>` for both author and committer, and replace the branch on origin so that `55db063` is no longer on any ref. The content of the two files needs no change.
3. The other four lanes on Winder (TRIG, STR, BAL, VIS) have not submitted yet. If the cause is machine-wide, their first commits will carry the same address. This is outside CORE's paths: file a request to the supervisor.
4. For Gabriel in the morning: the address was pushed to GitHub at 21:11 and stays retrievable by SHA after the branch is rewritten, until GitHub collects the orphan commit. Only he can ask GitHub to purge it, and only he can say whether he minds. Not a decision that blocks the task.

## Checked and fine
- Diff `93cae7a..55db063`: `docs/core/dry_run.md` (+23) and `ops/reports/DRY-01.md` (+26), both added. No test, threshold, check definition or tolerance touched (F). `git diff --check` clean.
- Both paths are inside what the lane may write (`docs/core/` is owned by CORE; the report is the lane's own).
- Test count, measured on the MSI at `55db063` with `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe` (3.12.10): `python -m pytest -q` gives 29 dots, exit 0; `python -m pytest --collect-only` gives "29 tests collected"; `python -m pytest -o addopts="" -rA` gives "29 passed, 1 warning in 190.70s".
- The doc's remark on `-qq` is true and the builder was right not to change the test configuration.
- The single warning (`StarletteDeprecationWarning` from `fastapi.testclient`) is as reported.
- File contents: no credential, token or personal data beyond the venv path, which is already throughout the repository.
- Provenance (H): no physical or simulated number is reported. The values are observations of the PC and are presented as such.
- Acceptance 1: the three required values are stated and correct. "On main" follows from the merge.
- Acceptance 2: history shows todo -> doing (21:06:39) -> needs_audit (21:11:07) -> auditing (21:11:24), each through the helper, with a lane report present. The remaining states come after this verdict.
- My clone is unchanged after the reruns (`git status --short --ignored` empty).

## Not checked, and why
- Python 3.13.14 on Winder: not measured, I am on the MSI. It rests on `BOOT-02.md` and `MORNING.md`, which agree with the doc.
- The 29 passes on Winder under 3.13: not rerun there, same reason. Rerun on the MSI under 3.12.10 only.
- Why the commit identity differs on Winder: needs access to that PC.
- Whether the Winder auditor clone or the other lane clones have the same identity problem: same reason.
- States audited -> done and the presence of the doc on `main`: they happen after this audit.
- Sections D, E and G of the standard (convergence, part sanity, CAD cross-check): no simulation, part or geometry in this task.

## Out of scope, does not change the verdict
- `python -m pytest -q`, the command `CLAUDE.md` prescribes, prints no pass count because `pyproject.toml` already sets `-q`. Every lane will have to count dots. Worth a small CORE task.
- The suite takes about 190 s on the MSI (measured, one run).
