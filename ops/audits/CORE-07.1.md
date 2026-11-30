# Audit CORE-07 #1 — PASS
Branch `task/CORE-07`, commit `5ce1623176`, base `16d9975e01`, audited 2026-12-01 on MSI (git 2.56.1.windows.1) by AUD-M.

Verdict in one line: the guard does what the acceptance says in every probe I ran, the tests fail when it is removed, the suite is green on the MSI. One defect in the printed fix (a corner case, nothing published, recoverable) and one gap outside the acceptance text (the name field) are listed below; neither changes the verdict, both need a follow-up.

## What it has to do (A.1, my words)
The repository is public. Two branches were pushed from Winder with a personal name and school e-mail. The helper must be the backstop at the two points where commits leave a PC or reach main:
- `submit` (lane clone): look at every commit in `origin/main..HEAD`; if any author **or** committer e-mail does not end in `@users.noreply.github.com`, refuse before the push, change no state, and tell the lane how to repair the branch.
- `merge-audited` (supervisor, merge clone): same test on `origin/main..<audited commit>`; on a hit, send the task to `rework` and leave main alone.
- Nothing else in the helper may behave differently, because it runs all night. The refusal text and state notes must never contain the address itself.
- The report must name the source of the identity on Winder without the address, and nothing outside `C:\PX2work` may be edited.

## Assumptions: mine vs the builder's
| Point | Mine, from the task text and the helper | Builder | Difference |
|---|---|---|---|
| What is tested | author and committer e-mail, suffix match | same, case-insensitive, empty = foreign | none |
| Range | `origin/main..HEAD` / `origin/main..<sha>`, with origin/main fresh | fetches `origin main` first in submit; merge clone already fetches | none |
| Stale or failed fetch | must fail safe | larger range, stricter; refused in my probe | none |
| Commits the helper itself makes (ops commits, merge commit) | must be clean | `px2ops.git` forces `px2-<pc>` on every call; main has only `px2-msi` (74) and `px2-winder` (101), 1 merge commit clean | none |
| "Personal identity" | name and e-mail (the title, and the incident had both) | e-mail only, as the acceptance says; declared in the report | see O1 |
| The printed fix works on real lane branches | including a merge of main resolved by hand, which `merge-audited` itself tells lanes to do | tested on a conflict-free merge only | see N1 |

## Findings
None that block.

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| — | — | — | — |

## Defect that does not block (in scope, follow-up requested)
**N1. The printed rewrite fails when the branch holds a merge of main that was resolved by hand.** `git rebase -r` replays the merge, hits the same conflict, exits 1 and leaves the clone in a rebase with `AA f.txt`, HEAD moved. The message does not say what to do then. The builder's test `test_printed_fix_works_with_a_merge_of_main_in_the_branch` and the report line that cites it cover a conflict-free merge only. `merge-audited` tells lanes "merge origin/main into your branch, resolve, resubmit", so the case is one the run produces.
- Numbers: fix rc 1, stopped at 7/10, rebase in progress, tree not kept until `git rebase --abort`.
- Reproduce: `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe C:\PX2work\run\AUD-M.scratch\probe.py conflict`
- Why it does not block: it needs a foreign identity and a hand-resolved merge on the same branch; nothing is pushed, `git rebase --abort` restores the branch, the guard still refuses afterwards, and any resubmission is audited again. Holding the guard off main for this would leave the public repository with no backstop for another round.
- Suggested repair: a rewrite that does not replay merges (identity-only rewrite of `<base>..HEAD`, trees untouched by construction), or at least one more printed line: "if the rebase stops on a conflict: `git rebase --abort`", plus a test with a conflicting merge.

## Out of scope (does not change the verdict)
**O1. The name field is not checked.** A commit with author name `Firstname Lastname` and `px2-msi@users.noreply.github.com` is accepted and pushed; so is `12345+firstname-lastname@users.noreply.github.com`. The acceptance text asks for e-mail only and the builder says so under Assumptions. The route to it is real: a clone with no local identity (`wt/_boot` on Winder, per the builder) and a commit made with only `-c user.email=...` takes the name from the global file.
- Reproduce: `...python.exe C:\PX2work\run\AUD-M.scratch\probe.py name`, then `git -C C:\PX2work\run\AUD-M.scratch\probe\name\origin.git log task/T-1 --format="%an <%ae>" -2`
- Suggestion for a new task: require name and e-mail to be exactly `px2-<pc>` / `px2-<pc>@users.noreply.github.com` for the known PCs. That is a tightening, so it needs its own board entry, not a quiet change here.

**O2.** An address of the form `a@example.org@users.noreply.github.com` passes the suffix test. Only possible on purpose; noted for completeness. Reproduce: `...probe.py edges`.

**O3. For Gabriel (repeated from the builder's report, not verified by me):** the global `.gitconfig` on Winder holds the personal name and address. On the MSI, `git config --show-origin --get-all user.email` in my clone returns one value, from `.git/config`, noreply; no `GIT_AUTHOR_*`, `GIT_COMMITTER_*` or `EMAIL` in the environment.

## Checked and fine
All numbers below are from my own runs on the MSI.
- **Diff scope (F).** `git diff --stat 16d9975e0131 HEAD`: 3 files, +282 / −0: `ops/run/px2ops.py` (+45), `tests/test_px2ops_identity.py` (+196, new), `ops/reports/CORE-07.md`. No existing test, threshold or check edited. `loop.py` untouched. In the helper only `c_submit` and `c_merge_audited` call the new functions.
- **Branch identities.** `git log 16d9975e0131..HEAD --format="%an %ae %cn %ce"`: 3 commits, all `px2-winder@users.noreply.github.com`, author and committer.
- **No address in the branch.** Every `x@y` string in the diff is noreply, `someone@example.org` (test fixture) or a decorator.
- **Full suite.** `python -m pytest -q -p no:cacheprovider` in my clone: 39 passed, exit 0, 222 s. Clone clean afterwards (`git status --short` empty, HEAD `5ce1623176`).
- **Tests fail when the feature is broken.** Four mutants in scratch copies (`mutate.py`, then `python -m pytest -q tests` in `scratch\mut\<name>`): check returns `[]` → 7 of 10 fail (matches the report); check removed from submit only → 3 fail; removed from merge-audited only → 2 fail; committer field dropped → 1 fails. Unmutated: 10 pass.
- **Rule as written (B).** Author and committer both tested; a foreign commit behind a clean one is caught; empty e-mail refused; `a@users.noreply.github.com.example.org`, `a@xusers.noreply.github.com`, `a@sub.users.noreply.github.com` and a bare `users.noreply.github.com` all refused (`probe.py edges`).
- **Fail-safe.** Fetch failing (remote unreachable) with a foreign commit: refused. `origin/main` ref missing: raises, nothing pushed.
- **submit pushes nothing on refusal.** Bare origin has no `task/T-1` ref and `set_state` is not called (builder's tests, and my `probe.py printed ps`).
- **The printed fix, verbatim.** I took the three `git` lines out of the refusal text and ran them as printed in PowerShell 5.1 and in bash (`probe.py printed ps`, `probe.py printed bash`): rc 0, all commits become `px2-msi`, tree hash unchanged, resubmit pushes. The builder's test passes the argument list, not the printed string, so the quoting was untested until now.
- **merge-audited.** Check sits after the fetch and reset, before the merge, inside the lock, and runs with and without `--skip-tests`. On a hit: `rework`, origin main unchanged, no milestone event. Unknown commit: `rework`, no crash. `audited → rework` is in `ALLOWED`. A rework set here does not count towards the three failed audits (`audits` is only incremented in `c_verdict`).
- **Real repository, read-only** (`real_check.py`): `origin/main` and 8 task branches return none; `origin/task/STR-01` returns `c73846a87c` and `f1af6b610d`, author and committer. Same as the report.
- **Provenance (H).** The report makes no engineering claim; its test counts and the STR-01 result reproduce.

## Not checked, and why
- **The cause on Winder.** I am on the MSI and cannot read Winder's `~/.gitconfig`, reflogs or environment. The account is consistent with what I can see (helper commits are clean because `px2ops.git` forces the identity; plain `git commit` in a clone without a local identity would fall back to the global file), but it is the builder's statement, not my observation.
- **That nothing outside `C:\PX2work` was edited on Winder.** Cannot be seen from here. The branch itself contains no such change.
- **`submit` and `merge-audited` against the real ops state and GitHub.** Not run: both push. The tests and my probes stub `set_state`, `board`, `state_of`, `_merge_clone` and `event`, and use local bare repositories. The first real `merge-audited` after this lands is the first live run.
- **Winder's git version.** The fix relies on `rebase -r --exec`; I ran it on 2.56.1 only.
- **Timings on Winder** (587 s there against 222 s here) not investigated.
- **Screenshots.** The standard asks for them for software; this is a command-line refusal, so the output is quoted in `probe.py printed ps` instead.
- **Convergence, part sanity, CAD cross-check (D, E, G).** Not applicable: no model, no part.
