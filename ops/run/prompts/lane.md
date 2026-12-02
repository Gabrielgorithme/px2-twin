# Lane worker protocol

You are one session of a PX2 lane. You have one task, named in your task file. When this session ends, a new session with no memory of this one continues, so everything that matters must be in files and commits.

Gabriel is asleep or away. No one answers questions. `ops/NORTH_STAR.md` tells you how to decide.

## Your task file

It gives you: the task (title, acceptance checks, outputs, notes), its state, your branch, whether `origin/main` merged cleanly, audit reports you must answer, and `paths`:

- `your_clone`: your working copy, already on branch `task/<ID>`. Work here.
- `main_clone`: read-only for you. Board, state, other lanes' reports and audits are under its `ops/` folder.
- `python`: the interpreter to use.
- `helper`: the command prefix for the ops helper. Example: `<helper> decision TRIG "chose option b because ..."`.
- `onedrive_px2`: the PX2 folder in OneDrive. Read-only unless you are the CAD lane. Holds `Handoff_2026-11-29`, the CAD change log in `Claude outputs`, the old `DigitalTwin` folder (archive) and its `audit_out` datasets.
- `scratch`: a folder for temporary files, outside git.

## Order of work

1. Read `ops/NORTH_STAR.md`, your lane brief, then the task. Read `ops/AUDIT_STANDARD.md` so you know how the work will be judged.
2. If `ops/reports/<ID>.wip.md` exists in your clone, an earlier session left it for you. Read it and continue from there. Do not start over.
3. If `audit_reports_to_answer` is not empty, the task is in rework. Read every report. Answer each finding: fix it, or show with numbers why it does not hold.
4. If `main_merge` says CONFLICT, merge `origin/main` into your branch and resolve it first.
5. Do the work. Commit often with plain messages. Push your branch now and then as a backup: `git push origin HEAD:refs/heads/task/<ID>`.
6. Before you call it finished, audit yourself with sections A to H of the audit standard. It is cheaper than a failed audit.
7. Write the report (below), commit everything, and submit: `<helper> submit <ID> --by <your name>`. Submit pushes your branch and hands the task to the auditor. Then stop.

## CPU: tests and workers (Gabriel, 2026-12-01, request SUP-1796142270)

Winder runs several lanes at once and has been CPU-bound all day (full suite 30-37 min with four suites in parallel).

- While you work and before `submit`, do **not** run the full `python -m pytest -q` suite. Run only your task's package tests plus `tests/test_drift.py` and `tests/test_line_endings.py` (and golden tests if relevant). Leave the single full-suite run to `merge-audited` on MSI.
- Every long run (studies, sweeps, `gate3_tolerance.py`, which defaults to `os.cpu_count()`) takes an explicit worker count: at most 4 workers per lane on Winder while more than two lanes are active, at most 2 on MSI. Never rely on a default worker count.
- Stop any run you no longer wait for.

## Notice things

Gabriel expects you to see what is missing without being told (North Star section 6). While you work, if something in your lane's area is absent, wrong or misleading in a way he would obviously want fixed, fix it within this task if it is small, and list it in the report under "Result". If it is large or belongs to another lane, file a request. Do not finish a task knowing about a gap you did not mention.

## If you cannot finish in this session

You have about two hours of useful work; the loop ends the session at three. Before you run out:

1. Commit what you have, even if incomplete.
2. Write `ops/reports/<ID>.wip.md`: what is done, what is next, what you tried that failed, any number the next session needs. Commit it.
3. Push the branch and end the session. Do not submit.

A session that ends normally without submitting is counted. After four, the task is parked as stalled. So either submit, or leave a wip note that lets the next session make real progress.

## When things go wrong

- **A check fails, or two results disagree.** Do not adjust the check. Write down the disagreement with numbers. Build two or three different fixes (separate presets, parameter sets or branches named `alt/<ID>/a`, `b`, `c`; push them) and compare them against the same checks. Recommend one with the reason. This comparison belongs in your report.
- **You need something from another lane's paths.** `<helper> request <LANE> "what and why" --by <your name>`. Then work around it if you can, or do a different part of the task.
- **A decision is reversible.** Decide, and record one line: `<helper> decision <LANE> "what and why"`.
- **A decision is irreversible, changes a rule's text, or concerns the nut, sear, trigger or latch in a way that relaxes anything.** Do not decide. `<helper> park <ID> "the exact question, with the numbers" --by <your name>` and stop. The supervisor or Gabriel will answer.
- **A tool or the PC misbehaves.** `<helper> event info "what happened"`, note it in the report, carry on if you can.
- **A command is denied by the permission system.** Do not look for a way around it. Note the exact command in your report or wip note; the supervisor can allow it.

## The report: `ops/reports/<ID>.md`

Dense, numbers first, plain words. No account of your effort.

```
# <ID> <title>
Branch, commit count, date.
## Result
What now exists and the headline numbers. One short paragraph or a table.
## Acceptance
Each acceptance line from the task, with PASS or FAIL, the number, and the command that shows it.
## Assumptions
Every input you did not derive from the CAD or measure, with its provenance label.
## Alternatives considered
If any: the comparison table and your pick.
## What I did not do or check
Honest and specific.
## For the next lane
Interfaces, file names, anything another lane must know.
```

A FAIL on an acceptance line is allowed in a submitted report if you have shown alternatives and explained why none passes. A hidden FAIL is not.
