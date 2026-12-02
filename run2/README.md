# Run 2 kit v2 — the architecture on one page (v2.1, audited & Windows-verified)

For whoever audits or launches this before the run. Originally written 2026-12-02 by Claude; hardened and Windows-verified (`31 / 31` self-tests passing) after pre-run efficiency & results audit. Raw Run 1 specs are preserved in `..\_archive_kit_v2_raw_specs\`.

## What it is

One Python process (`run2.py`, stdlib only, ~1,070 lines) on one PC. It starts headless `claude -p` sessions, one per piece of work, and does everything else itself in code: branches, serialized tests, CAD backups, audits' bookkeeping, merges, retries, circuit breakers, reports. There is no supervisor agent, no lanes, no request files, no board in git.

| Piece | Role |
|---|---|
| `QUEUE.json` | 19 tasks, frozen. Each: tier, mode, deps, optional `seed` (a Run 1 branch to continue), targeted tests, at most 5 acceptance lines, explicit `docs/handoffs/<ID>.md` producer/consumer pointers, and a pointer to its spec. |
| `specs\<ID>.md` | 16 small files: distilled live engineering constraints from Run 1's 477 kB board (`STR-03`, `TRIG-14`, `STR-08`, `TRIG-03`, `TRIG-CHK1`, `TRIG-CHK2` stripped of superseded/contradictory history and Run 1 boilerplate). |
| `DESIGN_LOCK.md` | Gabriel's decisions and the hard limits. The only place they live. |
| `CLAUDE_RUN2.md` | Becomes the repository's `CLAUDE.md`: rules every session reads (subagents restricted to heavy read-only `ops/` searches). |
| `prompts\builder.md`, `auditor.md` | One prompt per role, filled per task (`auditor.md` inspects `git diff main...HEAD` and `before_tip..HEAD` delta, skips redundant `{TESTS}` re-runs). |
| `selftest.py` | 31 end-to-end tests of `run2.py` with a stand-in for `claude`. |

On disk at run time: `C:\PX2work\main` (the clone; `main` checked out), `C:\PX2work\wt2\w1`, `w2` (builder worktrees), `wt2\merge` (merge worktree), `wt2\hand_<ID>` (Gabriel's own tasks), `C:\PX2work\run2_state\` (state, logs, metrics, inbox, `STATUS.md`, `NEEDS_GABRIEL.md`; outside git).

## Life of a task

```
todo ──builder──> needs_audit ──auditor──> merge_queue ──merge + full suite──> done
  ^                    |  REWORK (round 1)        |  conflict / tests fail after merge
  └──── rework <───────┘<─────────────────────────┘
any step can end in needs_human (parked, with a card); merge_retry = tests timed out or main could not fast-forward
```

- **Priority dispatch:** `ready_now()` dispatches `merge_queue`/`merge_retry` -> `needs_audit` -> `rework` -> `todo`, breaking ties by transitive downstream fan-out so critical-path tasks (`STR-14`, `TRIG-23`) never wait behind leaf tasks.
- **Builder:** worktree prepared, branch `run2/<ID>` created from `main` (or from the task's `seed`), `before_tip` recorded, one session (prompts > 24 KB pass via temp file in `run2_state\logs\`). Leftover files are committed on the branch; missing `run2_result` JSON block or seeded no-op (`after_tip == before_tip`) triggers rework; `ops/` edits are blocked. Then the targeted tests (serialized behind `TEST_LOCK`).
- **Auditor** (Tier 2 and 3): a fresh session on the same branch, inspecting `git diff main...HEAD` and `before_tip..HEAD`, told to block only on a wrong part, a wrong number, an unsafe mechanism, a mislabelled/unproven fact, or a protected-path edit (`run2/`, `CLAUDE.md`, `.gitattributes`, `ops/`). Audit files (`ops/audits/<ID>.<n>.md`) and established facts (`docs/established/<ID>.md`) are committed **only in `wt2\merge` after merge tests pass**, never left stale on a branch that failed merge.
- **Merge:** in `wt2\merge`, merge the branch into `main`'s tip, run targeted tests + the **full suite on every merge** (`full_suite_every: 1`, serialized behind `TEST_LOCK`). Only if green does `main` fast-forward. `main` is never reset.
- **Gabriel's own tasks & re-runs:** `hand <ID>` gives him a worktree, `submit <ID>` sends his branch through the same audit and merge, `done <ID>` closes `mode: manual` tasks, `unblock <ID>` resumes parked tasks (returning audit outages to `needs_audit`), and `reopen <ID>` resets a finished task if upstream assumptions change.
- **SolidWorks tasks** (`needs_sw`) run only when started with `--cad`, one at a time, and are the only sessions given `--add-dir` to `C:\Users\gabri\OneDrive\PX2`. `run2.py` automatically zips CAD folders + root `.SLDASM`/`.SLDPRT`/`.SLDDRW` files to `_backups\` before every `needs_sw` builder, and **halts all remaining `needs_sw` tasks** if any CAD task parks (`needs_human`). `CAD-Z` depends on `GAB-EDITS` and `BAL-04`; `CAD-E` runs last after `CAD-Z`.

## Every loop has a cap

| What | Cap, then `needs_human` |
|---|---|
| Builder attempts in a row that do not reach the audit (tests fail, no commit, missing block, protected file touched, timeout) | 3 |
| Audit rounds ending in REWORK | 2 |
| Test failures after merging with `main` | 2 (does not consume an audit round) |
| Merge conflicts sent back to the builder | 2 (does not consume an audit round) |
| Merge retries for a timeout or a `main` that will not fast-forward | 4, 10 minutes apart |
| Crash / non-limit dead sessions: retried with a doubling wait, never counted as a verdict | 6 |
| Usage / rate-limit outages: shared cooldown across workers, never counted as crash or verdict | up to 5 hours (`18000 s`) |
| Global circuit breakers (`QUEUE.json` `settings`) | `max_cost_usd: 400.0`, `max_denials_abort: 3` consecutive sessions with permission denials |

## Who decides what

- **Scope:** only Gabriel adds or drops a task. A builder that finds its task no longer needed reports `not_needed` and the task parks.
- **Rules:** a branch that changes `run2/`, `CLAUDE.md`, `.gitattributes`, or `ops/` is not merged. One test edit is authorised, in `DESIGN_LOCK.md` section 5.
- **Models:** default is `settings.model` (`claude-opus-5-5`). Tier 2 tasks `CAD-16`, `TRIG-23`, `BAL-04`, and `CAD-E` use `claude-sonnet-5-5` for their first build and first audit; any rework or round 2 automatically escalates to `claude-opus-5-5`.

## What the self-test proves (Windows 11, Python 3.12, `px2-twin` venv: 31 / 31)

T01 merge · T02 rejected work never reaches `main` · T03 a task starts from its merged deps · T04, T05 uncommitted or absent work · T06 failing tests capped · T07 park, unblock, rerun · T08 restart after a kill audits the right branch · T09 commands while live (`msvcrt` lock), single run · T10 `main` never reset · T11 timeout kills the process tree (`taskkill /T /F`) · T12, T13 outages are not verdicts · T14 seeded task · T15 protected files · T16 red `main` stops the run · T17 broken queue refused · T18 merge conflict · T19 SolidWorks gating · T20 Gabriel's own task · T21 `not_needed` · T22 cheaper model once · T23 established facts · T24 auditor's own commits set aside · T25 `unblock` after audit outage retries auditor directly · T26 seeded branch diffs `main...HEAD` and catches no-op · T27 `ops/` protected and audit committed only on green merge · T28 missing `run2_result` block triggers rework · T29 parked `needs_sw` halts subsequent `needs_sw` tasks without halting twin tasks · T30 `reopen` re-runs a `done` task · T31 critical-path priority and Tier 2 full-suite gate.

## Remaining known gaps

1. **No real `claude` or SolidWorks MCP session has run under v2 yet:** Step 2 of `..\RUN2_SETUP_BRIEF.md` (the 2-task rehearsal + read-only SolidWorks MCP ping) tests live `claude.exe` and SolidWorks MCP before starting the full run.
2. **A session that ends normally but leaves a detached grandchild behind:** `taskkill /T /F` runs on timeout/stop, not after a clean exit.
3. **Twin's validation registry (`data/validation.json`)** is not updated automatically at merge; run `python -m px2_twin.core.validation record` afterwards (all `ops/audits/<ID>.<n>.md` files are committed cleanly).
4. **Push failure is only logged:** work stays safe locally until the next successful push.
5. **Two strict acceptance checks in `QUEUE.json`** (`TRIG-CHK1` R8 trigger pull `15–30 N` vs `36–39 N` pre-check; `TRIG-22` new iglidur cushion / `1.43 mm` wall) are intentionally kept strict per Gabriel and will park for his sign-off when reached.
6. **Independence of audits** is bounded (same model family, same repo); independent checks are the pytest suite, hand estimates, and physical measurements.
