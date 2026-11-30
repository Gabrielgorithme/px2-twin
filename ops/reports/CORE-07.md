# CORE-07 Helper refuses commits that carry a personal identity
Branch `task/CORE-07`, 3 commits on top of main (code+tests, report, this fix), 2026-11-30.

## Result
`ops/run/px2ops.py` gains `foreign_identities(cwd, range)` and `identity_fix_args(base)` (+45 lines, nothing removed).
- **submit**: after its existing checks and before any push, it fetches `origin main` and lists every commit in `origin/main..HEAD` whose author or committer e-mail does not end in `@users.noreply.github.com` (case-insensitive; an empty e-mail counts as foreign). If there is one, it raises: nothing is pushed, no state changes. The message names each commit and the field (author / committer), never the address, and prints the fix: set the clone identity, a `git rebase -r --force-rebase --exec "git commit --amend --no-edit --reset-author" <merge-base>` under `px2-<pc>`, the verification `git log`, and a `--force-with-lease` push if the branch had been pushed before.
- **merge-audited**: in the merge clone, before merging, the same check on `origin/main..<commit>`. Any hit sends the task to `rework` with a note naming commit(s) and field, and main is not touched. It runs whether or not `--skip-tests` is given. A commit that cannot be found is also sent to `rework` rather than crashing the whole merge pass.
- Check on the real repository (read-only): `origin/task/STR-01` → `c73846a87c`, `f1af6b610d` (author and committer), the two known commits; `origin/task/DRY-01` → none (rebuilt earlier); all of `origin/main` → none.

### Cause on Winder
- `git config --show-origin --get-all user.email` in a lane clone gives two values: `file:C:/Users/gabri/.gitconfig` (global: Gabriel's real name and a school e-mail address) and `file:.git/config` (local: `px2-winder@users.noreply.github.com`). No `GIT_AUTHOR_*`, `GIT_COMMITTER_*` or `EMAIL` variable is set in the session environment (only `GIT_EDITOR`).
- The reflogs of the CORE and STR clones show what happened. Both clones were created at 21:06:42 / 21:06:48 with no local identity. The loop's own git calls go through `px2ops.git`, which passes `-c user.*=px2-winder`, so they look clean. A session's plain `git commit` found no local identity and fell back to the global `~/.gitconfig`. Personal identity appears at CORE 21:11:00 (DRY-01 `55db063`), 21:20:47 and 21:21:42 (CORE-01, rewritten by that session at 21:24), and STR 21:24:58 and 21:24:59 (STR-01). From 21:23 onward every entry is noreply. `loop.py` `set_identity` (commit `144cc54`, 21:04) is what writes the local identity. The Winder loops that created these clones were evidently not running that code at the time; the brief notes that running loops do not reload `loop.py`. Today every clone that `loop.py` manages (main, AUD-W, BAL, CORE, STR, TRIG, VIS) has the local noreply identity. `wt/_boot` has none, so a commit there would still pick up the personal identity.
- **For Gabriel (not edited, it is outside `C:\PX2work`)**: the global `C:/Users/gabri/.gitconfig` holds the personal name and address. Any clone without a local identity, or any process that skips `set_identity`, will publish it again. Options: remove `user.name`/`user.email` from the global file, or add an `includeIf "gitdir:C:/PX2work/"` section that sets the noreply identity. Either is his decision. This check is the backstop, whatever he picks.

## Acceptance
| Line | Verdict | Evidence |
|---|---|---|
| submit refuses, pushes nothing, prints how to fix, for any commit in `origin/main..HEAD` with a non-noreply author or committer | PASS | `test_submit_refuses_pushes_nothing_and_says_how`, `test_submit_refuses_a_bad_commit_hidden_behind_a_good_one` (bare origin has no `task/T-1` ref afterwards, `set_state` never called); `test_printed_fix_works_with_a_merge_of_main_in_the_branch` applies the printed rewrite on a branch that merged main: tree unchanged, check clean, submit then pushes |
| merge-audited sends back to rework instead of merging on the same test over `origin/main..<commit>` | PASS | `test_merge_audited_sends_back_instead_of_merging[False/True]` (with and without `--skip-tests`): state `rework`, origin main unchanged, no milestone event |
| tests on a temporary repository cover accept and refuse; no other command changes behaviour; full suite green | PASS | accept: `test_submit_accepts_clean_branch_and_pushes`, `test_merge_audited_merges_a_clean_branch`. 10 tests in `tests/test_px2ops_identity.py`. Mutation check: with `foreign_identities` forced to return `[]`, 7 of 10 fail (all refuse paths) and the 3 accept/crash paths still pass. Diff touches only `c_submit`, `c_merge_audited` and two new functions (`git diff origin/main -- ops/run/px2ops.py`). Full suite: see below |
| report says where the identity comes from, without the address | PASS | section "Cause on Winder"; the address appears in no file on this branch (`git grep -n -i -F "$(git config --global user.email)"` → nothing; same with the domain part alone) |
| nothing outside `C:\PX2work` changed; global setting reported, not edited | PASS | `~/.gitconfig` only read (`--show-origin`), reported above |

Full suite: `python -m pytest -q` → 39 passed (29 existing + 10 new), exit 0, 587 s on Winder, 1 third-party deprecation warning (starlette/httpx), unrelated.

## Assumptions
- "Personal identity" = any e-mail not ending in `@users.noreply.github.com`, per the acceptance text. A personal noreply address (`<id>+<user>@users.noreply.github.com`) would pass. The name field is not checked; the acceptance asks only about e-mail. In the incident the name and the e-mail came from the same global file.
- Range for submit is `origin/main..HEAD` after `git fetch origin main`. If the fetch fails, the existing `origin/main` is used, which gives a larger range (stricter), never a smaller one.

## Alternatives considered
None built. Rejected: checking in `loop.py` (the task forbids it, and running loops do not reload it); rewriting commits automatically inside submit (rewrites history without the author of the work seeing it, and is larger than this file should carry at night).

## What I did not do or check
- Did not run `merge-audited` or `submit` against the real ops state; tests stub `set_state`, `board`, `state_of`, `_merge_clone` and `event`.
- Did not clean `origin/task/STR-01`: STR lane, already in rework for this reason (SUP 21:31). Old objects can still be reached on GitHub by SHA after a force-push until GitHub collects them. That needs a GitHub support request, which is Gabriel's call.
- `wt/_boot` has no local identity; not changed (not my path, and no loop uses it now).
- Not tested on the MSI; the code is standard library only plus git ≥ 2.28 (`init -b`, used by the tests only).

## For the next lane
- `submit` now refuses any branch with a non-noreply commit and prints the exact rewrite command. Lanes on Winder should still commit with the clone identity (`git log origin/main..HEAD --format="%ae %ce"` before pushing).
- `px2ops.foreign_identities(cwd, rng)` returns `["<sha10> (author|committer|author and committer)", ...]` and never includes an address, so its output is safe for state notes and logs.
