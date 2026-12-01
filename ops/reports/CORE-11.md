# CORE-11 Identity guard: name field, exact address, a fix that survives a hand-resolved merge
Branch `task/CORE-11`, 3 commits on top of `df59903` (code, message layout, report), 2026-12-01, Winder (git 2.52.0.windows.1).

## Result
`ops/run/px2ops.py` (+33 / −20 lines, standard library only):
- `foreign_identities` now refuses a commit unless **author name, author e-mail, committer name and committer e-mail** are each exactly `px2-<pc>` / `px2-<pc>@users.noreply.github.com` for a `<pc>` among the keys of `ops/run/pcs.json` (today `msi`, `winder`), plus the PC the helper runs on. Exact, case-sensitive string match: closes audit CORE-07.1 O1 (personal name with a px2 address; `<id>+<user>@users.noreply.github.com`) and O2 (`a@b@users.noreply.github.com`). Each entry names the commit and the failing fields (`8effcd7eee (author name, author e-mail, committer name, committer e-mail)`), never the value. If `pcs.json` cannot be read, only this PC's identity is accepted (stricter, never looser).
- New `known_pcs()` and `identity_fix_cmd(who)`. The old `identity_fix_args` (`git rebase -r --force-rebase --exec ...`) is gone.
- The fix printed by `submit` is now an **identity-only rewrite**: `git filter-branch -f --env-filter 'export GIT_AUTHOR_NAME=px2-<pc> GIT_AUTHOR_EMAIL=... GIT_COMMITTER_NAME=... GIT_COMMITTER_EMAIL=...' origin/main..HEAD`. It replays nothing, so a merge of main resolved by hand keeps its tree; author and committer dates, messages, parent structure are kept (tested). One text works in PowerShell 5.1 and bash (single quotes only, no value contains a space). Every printed command is on its own line with no trailing comment, so each line runs as printed; the message adds the check line, the force-push line, and how to undo (`git reset --hard refs/original/refs/heads/task/<ID>`); filter-branch writes refs only at the end, so a rewrite that stops has changed nothing (N1).
- `merge-audited` uses the same check (only its rework note text changed). No other command changed; `loop.py` untouched.

Printed refusal (test identity `px2-test`, task `T-1`):
```
nothing pushed: 4 commit(s) in origin/main..HEAD are not exactly px2-<pc> <px2-<pc>@users.noreply.github.com> (public repository):
  <sha10> (author name, author e-mail, committer name, committer e-mail)
  ...
Fix, in this clone (identities only; trees, merges and dates kept):
  git config user.name px2-test
  git config user.email px2-test@users.noreply.github.com
  git filter-branch -f --env-filter 'export GIT_AUTHOR_NAME=px2-test GIT_AUTHOR_EMAIL=px2-test@users.noreply.github.com GIT_COMMITTER_NAME=px2-test GIT_COMMITTER_EMAIL=px2-test@users.noreply.github.com' origin/main..HEAD
Check, every field must read px2-test or px2-test@users.noreply.github.com:
  git log origin/main..HEAD --format=%an/%ae/%cn/%ce
Only if the branch was pushed before:
  git push --force-with-lease origin HEAD:refs/heads/task/T-1
If the rewrite stops on an error it has changed nothing. To undo a finished rewrite:
  git reset --hard refs/original/refs/heads/task/T-1
then submit again. Do not write the old name or address anywhere.
```

## Acceptance
| # | Line | Result | Evidence |
|---|---|---|---|
| 1 | submit and merge-audited refuse name ≠ `px2-<pc>` or e-mail ≠ exactly `px2-<pc>@users.noreply.github.com`, PCs from pcs.json; refusal names commit and field, never the value | **PASS** | `python -m pytest -q tests/test_px2ops_identity.py`: 21 passed. Cases: personal name + px2 address, `12345+someone@users.noreply...`, `px2-test@example.org@users.noreply...`, mixed case address, upper-case name, empty e-mail, `px2-nowhere` (not in pcs.json) all refused with the exact field list; both listed PCs accepted, also mixed author/committer PCs; unreadable pcs.json → only this PC. `test_submit_refuses_a_personal_name_with_a_px2_address` (nothing pushed, no state change), `test_merge_audited_sends_back_a_personal_name` (rework, main unchanged). Every refusal test asserts the name/address is absent from the text. |
| 2 | survey of origin/main and every open task branch before the check goes in, read-only | **PASS** | Run on the uncommitted new code, `git fetch` then `C:\PX2work\run\CORE.scratch\survey.py` / `survey2.py`. Results below. No task branch would be refused. |
| 3 | N1: printed repair works on a branch with a hand-resolved conflicting merge; test checks final tree hash unchanged | **PASS** | `test_printed_fix_as_printed_keeps_a_hand_resolved_merge[bash|powershell]`: branch = w1 (personal identity) → merge of main with a real `CONFLICT` in `shared.txt`, resolved by hand → w2. After the printed lines: HEAD tree hash equal, and for all 4 commits tree, author date, subject and parent count equal in order; check passes; submit passes. The old command on the same branch (mutant M6): rc 1, `Rebasing (7/10) Could not apply ... onto # Merge remote-tracking branch 'origin/main'`, as in the audit. |
| 4 | printed commands tested as printed in PowerShell 5.1 and bash | **PASS** | Same test, both parameters PASSED on Winder. All 6 printed `git` lines are taken from the exception text and run unchanged: `powershell.exe -NoProfile -NonInteractive -Command "<line>; exit $LASTEXITCODE"` and Git for Windows `bin\bash.exe -c "<line>"` (not WSL). Config ×2, rewrite, check (output asserted), force-push (remote branch replaced after a backup push of the bad commits), and undo (HEAD back to the pre-rewrite sha). |
| 5 | tests fail when each new condition is removed; no other helper command changes; loop.py untouched; full suite green | **PASS** | Mutation table below (`C:\PX2work\run\CORE.scratch\mutate.py`). `git diff df59903 --stat`: `ops/run/px2ops.py`, `tests/test_px2ops_identity.py`, this report. Full suite: next row. |
| | full suite | **PASS** | `python -m pytest -q -p no:cacheprovider` from the clone root on `07d26cc`: 141 passed (72 + 69 dots), 0 failed, exit 0; one run, after the mutation run, Winder |

### Survey (line 2), new check, read-only, 2026-12-01 ~03:40
| Ref | Task state | Commits ahead of origin/main | Refused |
|---|---|---|---|
| origin/main, full history | — | 444 commits | 0 |
| origin/task/BAL-01 | doing | 7 | 0 |
| origin/task/CAD-02 | audited | 16 | 0 |
| origin/task/CORE-04 | needs_audit | 14 | 0 |
| origin/task/CORE-08 | auditing | 2 | 0 |
| origin/task/STR-02 | rework | 5 | 0 |
| origin/task/STR-05 | auditing | 17 | 0 |
| origin/task/TRIG-01 | doing | 13 | 0 |
| origin/task/VIS-01 | doing | 6 | 0 |
| origin/task/CORE-01 | done | 1 | 0 |
| origin/task/CAD-00, CAD-01, CORE-07, DRY-01, STR-01 | done | 0 | 0 |
| local wt/BAL `task/BAL-01` | | 9 | 0 |
| local wt/STR `task/STR-09` (not on origin yet) | | 2 | 0 |
| local wt/TRIG `task/TRIG-01` | | 17 | 0 |
| local wt/VIS `task/VIS-01` | | 6 | 0 |
| local wt/_boot `boot/perm-test` (not a task, not pushed) | | 1 | **1**: `8effcd7eee` (author name, author e-mail, committer name, committer e-mail). Its e-mail passes the CORE-07 suffix test, so it is exactly the O1 route. |

No task branch needs to be sent back. The MSI's local unpushed branches were not visible from Winder.

### Mutation (line 5), each new condition removed in a scratch copy, identity tests rerun
| Mutant | Identity tests |
|---|---|
| control (no change) | 21 passed |
| M1 name fields not checked | 6 failed |
| M2 e-mail back to CORE-07 suffix test, case-insensitive | 4 failed |
| M3 pcs.json not read | 1 failed (`test_every_pc_listed_in_pcs_json_is_accepted`) |
| M4 any `px2-*` name / `px2-*@users.noreply...` accepted | 3 failed |
| M5 committer not checked | 9 failed |
| M6 printed fix back to `git rebase -r` | 3 failed (both shells: rc 1 at the hand-resolved merge) |
| M7 check removed from submit | 5 failed |
| M8 check removed from merge-audited | 3 failed |

Counts from the final code (commit `07d26cc`), same in a first run before the message layout change. Every mutant is caught by at least one test. M6 fails in both shells with rc 1 at `Rebasing (7/10)`, which is the audit's N1 reproduced.

## Assumptions
- Known PCs = keys of `ops/run/pcs.json` in the main clone (`OPS`), lower-cased, plus `pc_name()` of the PC running the helper. `assumed`: the helper's own forced identity (`git()` wrapper) is always acceptable on the PC that runs it.
- Name and e-mail are checked independently: author `px2-msi` with e-mail `px2-winder@...` passes. Both are px2 identities; nothing personal can pass. Not stricter on purpose: commits on one branch can come from both PCs.
- `git filter-branch` ships with git 2.52 (Winder) and 2.56 (MSI, per audit CORE-07.1). It prints a deprecation warning and sleeps 10 s before rewriting; harmless, ~13 s per run measured.

## Alternatives considered
| Option | Hand-resolved merge | Same text in PS 5.1 and bash | Size in helper | Pick |
|---|---|---|---|---|
| a. Keep `rebase -r`, add "if it stops: `git rebase --abort`" | repair still fails; user left with no way to fix | quoting needs `"` inside an argument | +1 line | no |
| b. New helper command doing a `commit-tree` rewrite in Python | works | needs `& "python.exe" ...` in PS, which is not valid bash | +25 lines, a new command | no |
| c. `git filter-branch --env-filter` (chosen) | works, trees untouched by construction | yes, single quotes only | 4 lines | **yes** |

## What I did not do or check
- Not run against the real ops state or GitHub: like CORE-07, submit and merge-audited are exercised on temporary bare repositories with `set_state`, `board`, `state_of`, `_merge_clone`, `event` stubbed. The first real refusal will be the first live run.
- Not run on the MSI (git 2.56) or in PowerShell 7; tested in Windows PowerShell 5.1 and Git for Windows bash on Winder only.
- The rewrite sets every commit in `origin/main..HEAD` to this PC's identity, including commits made by the other PC on the same branch. Content is unchanged; only attribution between the two px2 identities is lost.
- After a rewrite, the old commits stay in the local clone under `refs/original/` (that is what the undo line uses). They are never pushed by the printed commands; the local copy keeps the old identity until that ref is deleted.
- Commits pushed straight to main by hand are not covered by either check (unchanged from CORE-07; the survey shows main is clean today).
- `merge-audited` reads pcs.json from the supervisor's main clone; not tested with a pcs.json that differs between the two PCs.

## For the next lane
- Request filed: **OPS-1796092298** (audit DRY-01.2): the `set_identity` docstring in `ops/run/loop.py` says these PCs have no global git identity; false on Winder (the global config there holds a personal identity, not repeated). The same request mentions the `wt/_boot` commit refused above (unpushed; `set_identity` is not applied to that clone).
- Adding a PC: add it to `ops/run/pcs.json`; until then its commits are refused at submit and merge-audited (unless it is the PC running the helper).
- Lanes on a refused branch: run the printed lines in order; they are safe on a branch that holds a hand-resolved merge of main.
