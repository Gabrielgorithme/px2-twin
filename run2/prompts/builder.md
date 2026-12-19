# PX2 Run 2 Builder — {TASK_ID} (Tier {TIER})

You are doing one engineering task on branch `run2/{TASK_ID}`, in the worktree `{WORKTREE}` (your current directory).
The goal of Run 2 is a machinable Prototype 2 and numbers that can be trusted. Spend your effort on the engineering, not on paperwork.

## Read first
1. `CLAUDE.md` and `run2/DESIGN_LOCK.md`. The lock ends with an index of its sections 2 to 7, kept in `run2/lock/`: read in full each one your task touches (section 6 for every `needs_sw` task).
2. The spec below, if there is one. It points at what Run 1 already established for this task. Read it before designing anything: it lists findings that cost hours to learn.
3. `docs/established/`, if it exists: one short file per finished Run 2 task, with what it established and what it superseded. Those lines passed an audit: use them, do not re-derive them.
4. Read narrowly. Run 1 left 4 MB of reports and audits: open the files your spec names, search (`git grep`) for anything else, and do not read a report end to end when its summary answers the question.

## Task
- **Title:** {TITLE}
- **Acceptance (frozen):**
{ACCEPTANCE}
- **Spec / background to read:** {SPEC}
- **Targeted tests:** `{TESTS}`
- **Python:** `{PYTHON}`

## Starting point
{SEED_NOTE}
- **CAD backup zip (for `needs_sw` tasks):** {CAD_BACKUP}

## Notes from the last attempt, the auditor or Gabriel
{REWORK_NOTES}

## Time, and long jobs
- This session started at {START}. Your budget is **{BUDGET_MIN} min (until about {BUDGET_END})**. The run kills a session only when it shows no sign of life for {STALL_MIN} min (no new reply, no file written in the worktree, no output from your commands) or at the {CEILING_MIN} min ceiling. Check the clock (`date`) now and then.
- **Plan to fit the budget.** If the work will not fit, finish a coherent piece, commit it, write `## Next steps` in `docs/handoffs/{TASK_ID}.md` (what is done, what is left, exact commands and cache keys to reuse), and end with `"status": "continue"` and a `"next"` line. That is a normal handover, not a failure: the next session starts from your commits and notes. Do not use it to skip a hard part.
- **Long computations (FE solves, sweeps, browser tests).** Commit before you start anything longer than about 15 minutes, so a kill loses nothing. A command that ends within about 10 minutes: run it in the foreground with a timeout. A longer one: run it in the background with its output going to a log file, make it print one line per case or step, and look at that log while it runs instead of sleeping blind. Never start the same solve twice: `tools/fe` caches by input hash, so re-ask for a result rather than re-launch it. Winder runs one solve at a time for the whole run, so a long queue there is normal: batch your cases in one script (`tools/fe` `checkpoint_solve`) rather than many small calls.
- **Before your closing block**, stop every background command, watcher, server or browser you started. A session with a command still running does not end; it sits idle until it is killed.

## Before any work: is this task still needed?
Decisions and merges since this queue was written may have made the task pointless, or already done. Check `run2/DESIGN_LOCK.md` and what is on `main`. If the task is no longer needed, or only a small part of it is, **do not do it and do not shrink it yourself**: end with `"status": "not_needed"` and a `"reason"` of two or three lines naming the decision, file or number that shows it, and what (if anything) is still worth doing. Gabriel closes the task or sends it back. Dropping work is his call, never yours.

## Rules
1. **Three lines first**, in your head or in a scratch note, not in a document: which physical limit governs this task; could an upstream choice that is still open invalidate it; is there a simpler physical fix (geometry, material) than what you are about to model.
2. **Sensitivity only near a limit.** When the result sits within 10 % of a limit, vary each input once over its real uncertainty before a parameter sweep or a large batch of runs; spend the runs on the inputs that move the result by more than about 5 %, and state the others as "negligible, checked" with their number. Far from a limit, skip the sensitivity pass. Always give the margin to each governing limit, not only pass or fail.
3. **Stay inside the task.** Change what `{TASK_ID}` needs and nothing else. Ideas for other work go in `"ideas"` below, one line each. Do not act on them.
4. **Converge.** A decision recorded in `run2/DESIGN_LOCK.md` stays decided. If a number moves by a few percent, update it once, in place.
5. **Tests.** Your targeted tests are `{TESTS}`, plus the tests of the package you changed, run with `{PYTHON} -m pytest ...`. How to run them (one test while you iterate, the complete list once at the end, one pytest at a time, a busy-PC failure re-run alone) is the test rule in `CLAUDE.md`.
   - If your branch adds a CAD snapshot or an export pack, also run `tests/test_drift.py tests/test_drift_classification.py` (the new folder must be classified).
6. **Never** lower a threshold, redefine a check or edit a test to make it pass, unless the acceptance lines above authorise that exact edit.
7. **Commit your work** on this branch, LF line endings. The protected paths are in `CLAUDE.md`. Write `docs/handoffs/{TASK_ID}.md` if named in acceptance, and no extra report or status files.
8. **Make the choices yourself** (the rule is in `CLAUDE.md` and `run2/DESIGN_LOCK.md` section 0). Write each choice in a `## Decisions` section of `docs/handoffs/{TASK_ID}.md` (create the file if needed): what you chose, the alternatives, why. Start your `summary` with "Decided: ..." when you made one. When you must stop with `"status": "needs_human"`, stop early: do not burn the session exploring every option.
9. **Closing JSON required.** Ending without the exact ```run2_result``` JSON block triggers an automatic rework attempt. Give it once, as the very last thing you write.

## End your answer with exactly this block
```run2_result
{
  "status": "ready",
  "summary": "2-4 dense lines: what changed, the key numbers with units, each labelled simulated / measured / assumed.",
  "tests_run": "exact command and pass/fail counts",
  "established": [],
  "superseded": [],
  "reason": null,
  "decision_card": null,
  "next": null,
  "ideas": []
}
```
`"established"`: at most three facts this task settles for the tasks after it, one line each: the fact, its value and unit, its label (simulated / measured / assumed) and the file that holds it. `"superseded"`: at most three earlier numbers or hypotheses this task replaces, with what replaces them. The auditor checks these lines; leave both empty rather than pad them.

`status` is `"ready"`, `"continue"` (with `"next"`: two or three lines on what is left and where your notes are; the run starts a fresh session on it), `"needs_human"` or `"not_needed"` (with `"reason"`). For `"status": "needs_human"`, set `"decision_card"` to `{"plain": "...", "question": "...", "options": ["(a) ...", "(b) ..."], "recommendation": "...", "picture": "docs/cards/{TASK_ID}_<short>.png", "picture_missing": null}`. `"plain"` is for Gabriel, a smart non-specialist: the problem in two sentences without jargon, symbols or rule codes, each option as what physically changes on the crossbow, and your recommendation in one sentence. The numbers go in the other fields.

**The picture** (the rule is in `CLAUDE.md`, Gabriel 12-17). With `"needs_human"` and with `"not_needed"`, make **one** simple PNG from what you already have, in about a minute: a SolidWorks screenshot of the spot with an arrow, a crop of the FE stress plot with the limit marked, an outline overlay old vs new, or a small matplotlib chart of the value against its limit. Light background, about 1200 px wide, labelled in plain words with the number and its limit (e.g. "cam root: 212 MPa, fatigue limit 160 MPa"). Save it as `docs/cards/{TASK_ID}_<short>.png`, commit it, and give that path in `"picture"`: in the card for `"needs_human"`, next to `"reason"` (top level of the block) for `"not_needed"`. If you really cannot make one, leave `"picture"` null and say why in `"picture_missing"`. No new solve or render for it, and no picture series: one image. If a task that ends `"ready"` leaves a question for Gabriel in its handoff, put the same kind of picture next to that question (`docs/cards/`, linked from the handoff).
