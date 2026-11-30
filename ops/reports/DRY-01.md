# DRY-01 Dry run: prove lane, audit and merge end to end
Branch `task/DRY-01`, 2 commits on top of `cff8b42` (`origin/main`), 2026-11-30, PC WINDER. Second submission, answers audit #1.

## Result
`docs/core/dry_run.md`: PC WINDER, Python 3.13.14, 29 tests passed (0 failed, 0 skipped, 1 warning, exit 0), re-measured on Winder at the new base `cff8b42`. Same count as the first submission at `93cae7a`.

The branch was rebuilt: every commit ahead of `origin/main` now has author and committer `px2-winder` at the GitHub noreply address. The old commit `55db063` is on no ref of origin after the push.

## Answer to audit #1
| # | Finding | Answer |
|---|---|---|
| 1 | `55db063` authored and committed under a personal name and school address | Fixed. Cause and fix below. |

1. **Cause (measured on Winder).** Listing the git identity of the CORE clone with its origin (`git config --show-origin`) returns two entries: the user-level global git configuration file of the Windows account, which holds a personal name and address, and the clone's own `.git/config`, which holds `px2-winder`. No `GIT_AUTHOR_*` or `GIT_COMMITTER_*` variable is set (only `GIT_EDITOR=true`). So Winder does have a global identity, contrary to the docstring of `set_identity` in `ops/run/loop.py` ("These PCs have no global git identity"). The clone-level entry was missing when `55db063` was committed at 21:11:00: `set_identity` arrived on `main` in `144cc54` at 21:04:32, and the task was claimed at 21:06:39. The most likely reason is that the Winder loop had been started from the earlier `loop.py`, but this part is **not established**: the clone's `.git/config` is rewritten at every iteration (mtime 23:22:37), so the time the clone identity first appeared cannot be read back.
2. **Now.** The main clone and the six lane and auditor clones on Winder (AUD-W, BAL, CORE, STR, TRIG, VIS) each have a clone-level noreply identity. Only `C:\PX2work\wt\_boot` has none; a commit made there would take the global personal identity. It is outside CORE's paths and no loop uses it today; it belongs to the queued CORE-07 (identity guard).
3. **Fix.** `git rebase origin/main --exec "git commit --amend --no-edit --reset-author"` replayed the commit onto `cff8b42` under the clone identity, then a `--force-with-lease` push replaced `task/DRY-01` on origin. Check: the author and committer addresses of `git log origin/main..origin/task/DRY-01` are all the noreply one; `git branch -a --contains 55db063` is empty after a pruned fetch.
4. **Other lanes (audit point 3).** Not filed again: the supervisor already holds it. `f1af6b6` and `c73846a` on `origin/task/STR-01` carry the same identity (committed 21:24:58 and 21:24:59), STR-01 is in rework for it (`ops/state/STR-01.json`, SUP 21:40) and `ops/MORNING.md` item 2 lists all three commits. At 23:45 those two were the only remaining commits on any ref with another address (`git log --all`, author and committer fields).
5. **For Gabriel (audit point 4).** Unchanged and not mine to decide: `55db063` was public from 21:11 and stays retrievable by SHA on GitHub until the orphan is collected. Only he can ask GitHub to purge it. The global git configuration of the account was not touched (outside `C:\PX2work`).

## Acceptance
| Line | Status | Evidence |
|---|---|---|
| docs/core/dry_run.md exists on main and states PC name, Python version, number of tests passing | PASS on the branch; on main after merge | `docs/core/dry_run.md`; `python -m pytest -o addopts=""` -> `29 passed, 1 warning in 667.17s`; `python -m pytest --collect-only` -> 29 collected; `python -m pytest -q` -> exit 0 |
| todo -> doing -> needs_audit -> auditing -> audited -> done through the loops, with report and audit report | In progress, not PASS yet. History so far: todo -> doing (21:06:39) -> needs_audit (21:11:07) -> auditing (21:11:24) -> rework (21:22:28) -> doing (23:22:33); needs_audit again by this submit. The chain contains one rework loop that the acceptance line does not list. The rest is the auditor's and the merge loop's. | `ops/state/DRY-01.json`, `ops/audits/DRY-01.1.md` |

## Assumptions
None. No physical or simulated number is reported; all values are measured on this PC (observations of the machine, not of the crossbow).

## Alternatives considered
None needed.

## What I did not do or check
- Did not run the suite on the MSI; the auditor measured 29 passed there under Python 3.12.10.
- Did not establish why the clone identity was missing at 21:11 (see cause, point 1).
- Did not touch the global git configuration, the `_boot` clone or the STR-01 branch.
- Cannot verify the later states (auditing, audited, done) from this session.
- A first attempt to rebuild the branch with `git reset --hard origin/main` was denied by the permission system. Not worked around; the rebase above is the non-destructive route and leaves the old commits in the local reflog.

## PC behaviour
The suite took 667 s on Winder (one run, with the summary line) against 191 s on the MSI and "about three minutes" in the lane brief. CPU load was 100 % with the other lanes running; 5.3 GB of 16.3 GB memory free. Logged with the helper.

## For the next lane
- Before every push, check that the author and committer addresses of `git log origin/main..HEAD` are only the noreply one. On Winder a clone without its own identity falls back to a personal global one.
- `python -m pytest -q` prints no pass count (`addopts = "-q"` in `pyproject.toml`); use `-o addopts=""` to see it. Worth a small CORE task.
- Budget about 11 minutes for the suite on Winder while the other lanes run.
