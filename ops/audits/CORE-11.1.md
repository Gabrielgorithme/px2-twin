# Audit CORE-11 #1 — PASS
Branch `task/CORE-11`, commit `758636f` (base `df59903`), 2026-12-01, auditor AUD-M on the MSI (git 2.56.1.windows.1, Windows PowerShell 5.1, Git for Windows bash). Software task: no physical part, sections D, E and G of the standard do not apply.

## What it has to do (A.1, my words)
The repository is public. Before anything is pushed (`submit`) and again before anything reaches main (`merge-audited`), the helper must refuse every commit in `origin/main..<tip>` whose author or committer **name** is not `px2-<pc>` or whose **e-mail** is not exactly `px2-<pc>@users.noreply.github.com`, `<pc>` being a PC listed in `ops/run/pcs.json` (today `msi`, `winder`). The refusal may name the commit and the field, never the value. The repair it prints must work on a branch that contains a hand-resolved merge of `origin/main`, must not change any tree, and every printed line must run unchanged in PowerShell 5.1 and in bash. Nothing else in the helper may change, `loop.py` stays untouched, and each new condition must be pinned by a test.

## Assumptions: mine vs the builder's
| Point | Mine (from the task text and the code at `df59903`) | Builder's | Difference |
|---|---|---|---|
| Allowed PCs | keys of `pcs.json` only | keys of `pcs.json` **plus the PC running the helper** (`pc_name()`) | Yes, see N1. No effect on MSI or WINDER, both listed. |
| Name and e-mail | each checked on its own, exact, case-sensitive | same; `px2-msi` name with a `px2-winder` address passes | None against the task text. Nothing personal can pass. |
| Range | `origin/main..HEAD` at submit, `origin/main..<sha>` in the merge clone | same (unchanged from CORE-07) | None |
| Repair | identities only, trees and merge structure kept | `git filter-branch -f --env-filter 'export GIT_…' origin/main..HEAD` | None. I also checked committer dates and full messages, which the builder's test does not (it checks tree, author date, subject, parent count). |
| Test edits (F) | any loosening is a rework | old test `test_noreply_is_case_insensitive…` (which asserted a mixed-case address is accepted) replaced by cases asserting it is refused; old rebase test replaced | Tightening only, required by the task. Not gaming. |

## Findings
None that blocks. Two in-scope notes, with reproduction, recorded so the supervisor can queue a small follow-up. Why they do not change the verdict is stated for each.

| # | Note | Numbers | Reproduce |
|---|---|---|---|
| N1 | `known_pcs()` adds the PC running the helper to the allowed set. Acceptance line 1 says "for the PCs listed in ops/run/pcs.json". On a PC that is not listed, `submit` accepts and pushes commits signed `px2-<that pc>`; `merge-audited` on a listed PC then refuses the same commits, after they are already public. Not blocking: both PCs of the run are listed, so today the allowed set is exactly `{msi, winder}` (`simulated`, printed by the survey script); the value that could get through is a PC name the helper already writes into its own state commits; disclosed by the builder as `assumed`. A test (`test_unreadable_pcs_json_accepts_only_this_pc`) pins this behaviour, so tightening it means changing that test with a decisions-log line. | helper on unlisted PC `NOWHERE`, commit by `px2-nowhere`: refused 0. Same commit, helper on listed PC: refused 1 (4 fields). | `python C:\PX2work\run\AUD-M.scratch\probe.py` → lines `P1`, `P1b` |
| N2 | The printed undo line (`git reset --hard refs/original/refs/heads/task/<ID>`) fails if the rewrite line was run twice: the second `filter-branch -f` deletes the backup ref and, the branch being unchanged, writes no new one. The undo then exits 128 and changes nothing; the pre-rewrite commits remain reachable through the reflog only. Not blocking: it fails closed, loses nothing, the repair itself (the part acceptance line 3 asks for) is unaffected, and undoing a correct identity rewrite is not something a lane should need. The message's sentence "To undo a finished rewrite" is true only after exactly one run. | 2nd rewrite: rc 0, `WARNING: Ref 'refs/heads/task/T-1' is unchanged`; undo: rc 128, `fatal: ambiguous argument 'refs/original/refs/heads/task/T-1'`; `git for-each-ref refs/original`: empty | same script → lines `P3` |

Suggested follow-up (one small CORE task, not a rework): drop the `pc_name()` union or restrict it, with its test; make the undo line robust (`git reflog` hint, or no `-f` on the backup).

## Checked and fine
All numbers below are `simulated` on temporary repositories or read from the real refs; nothing here is a physical measurement.

- **Scope of the diff.** `git diff --stat df599037c309 HEAD`: `ops/run/px2ops.py` (+38/−20), `tests/test_px2ops_identity.py`, `ops/reports/CORE-11.md`. `loop.py` untouched. In the helper only `foreign_identities`, the new `known_pcs` / `identity_fix_cmd`, the submit refusal text and one rework-note string changed; `identity_fix_args` has no remaining caller (`grep`). The three commits are `px2-winder` / exact noreply address on all four fields.
- **Reproduce (C).** `python -m pytest -q -p no:cacheprovider tests/test_px2ops_identity.py` on the MSI: 21 passed, 69 s. Full suite `python -m pytest -q -p no:cacheprovider` from the clone root: exit 0, 141 collected (builder: 141 passed on Winder), 4 min 46 s. The MSI is git 2.56.1, which the builder had not run on.
- **Rule as written (B), acceptance 1.** Exact, case-sensitive match on all four fields; O1 (personal name with px2 address; `<id>+<user>@users.noreply…`) and O2 (`a@b@users.noreply…`) are refused, as are a mixed-case address, an upper-case name, an empty e-mail and an unlisted `px2-nowhere`. Refusal strings contain the 10-character sha and field names only; I read the format code and the assertions. Python `splitlines()` on exotic separators inside a name can only produce short lines, which are refused (stricter).
- **Acceptance 2, survey redone here, read-only, 04:3x, after `git fetch`** (`python C:\PX2work\run\AUD-M.scratch\survey.py`): origin/main full history 554 commits, refused 0. Every `origin/task/*` (17 refs; ahead of main: BAL-01 11, CAD-10 1, CORE-01 1, CORE-11 3, STR-02 9, STR-09 4, TRIG-01 18, VIS-01 9, others 0): refused 0. MSI local clones, which the builder could not see from Winder: `wt/CAD task/CAD-10` ahead 1, refused 0; `wt/SUP`, `wt/_boot`, `main`, `merge` hold nothing ahead of main. No branch needs sending back. The builder's one refusal (`wt/_boot` on Winder, unpushed) I could not see from here.
- **Acceptance 3, repair on a hand-resolved conflicting merge** (my own repository, 4 commits incl. one 2-parent merge with a real conflict, author date ≠ committer date, a multi-line message with a non-ASCII character, one commit from the other PC): after the printed rewrite line, per commit **tree, author date, committer date, full message `%B` and parent count are identical**, all identities read `px2-test`, check returns `[]`, `origin/main` commits untouched and still an ancestor. Probe line `P2`.
- **"If the rewrite stops it has changed nothing."** With a modified tracked file the rewrite exits 1 and HEAD is unchanged (probe line `P4`).
- **Acceptance 4.** The test takes the six `  git …` lines from the exception text and runs each verbatim through `powershell.exe -NoProfile -NonInteractive -Command` and Git for Windows `bash.exe -c`; both parameters pass here. The rewrite line uses single quotes only and no value contains a space.
- **Acceptance 5, my own mutants** (`python C:\PX2work\run\AUD-M.scratch\mutate.py`, scratch copy, control 19 passed with the two shell tests deselected):

| Mutant | Result |
|---|---|
| A1 name not checked | 6 failed |
| A2 e-mail back to case-insensitive suffix test | 4 failed |
| A3 name compared case-folded | 1 failed |
| A4 any `px2-*` name / address accepted | 3 failed |
| A5 committer not checked | 9 failed |
| A6 author e-mail not checked | 6 failed |
| A7 check removed from submit | 3 failed |
| A8 check removed from merge-audited | 3 failed |
| A9 pcs.json not read | 1 failed |
| A10 printed rewrite does not set the committer | 1 failed (bash shell test) |

  Every mutant is caught. The builder's counts for the equivalent mutants (M1 6, M2 4, M4 3, M5 9, M8 3) match mine; M7 differs (5 there, 3 here) because my run deselects the two shell tests, which also go through submit.
- **Provenance (H).** The report labels its one assumption `assumed`; no "validated".
- **Gaming (F).** No threshold or check loosened; the check is strictly tighter than CORE-07's for every input except the N1 configuration, where it is equal.

## Out of scope (does not affect the verdict)
- Commit **messages** are not covered by either check (trailers can carry addresses). Counted by domain only: 53 addresses in messages on origin/main and 37 on open task branches, all `@anthropic.com` (the co-author trailer). Clean today.
- The rewrite leaves the old identities in the local clone under `refs/original/` and the reflog (builder disclosed). Never pushed by the printed lines.
- If a branch was backup-pushed before the refusal, the bad commits were public until the printed force-push, and GitHub may keep them reachable by sha afterwards. Unchanged from CORE-07; only an early check (a commit hook) would close it.
- `git filter-branch` sleeps about 10 s on its deprecation warning; the identity test file takes 69 s on the MSI because of it.

## Not checked, and why
- **Winder.** I am on the MSI. The builder's numbers there are taken from its report; mine are independent runs on a different git version.
- **A live refusal against GitHub and the real ops state.** Tests and my probes use temporary bare repositories with the state functions stubbed; the auditor may not push or change state. The first real refusal will be the first live exercise.
- **PowerShell 7 and cmd.exe.** Not installed in the loop's path / not asked for; only Windows PowerShell 5.1 and Git bash were run. In cmd.exe the single-quoted rewrite line would not work.
- **A `pcs.json` that differs between the two PCs' main clones** (submit on one PC accepts, merge-audited on the other refuses). Not simulated beyond N1.
- **The builder's mutant M6** (printed fix back to `git rebase -r`): not rerun; I ran a different mutant of the printed line (A10) and confirmed the old command is gone from the code.
- **Rewrite on a large branch** (hundreds of commits) or one containing tags, signed commits or submodules: none exist in this repository today; not timed.
- **Screenshots**: the deliverable is a command-line refusal; its text is quoted in the builder's report and exercised by the tests, no image applies.
