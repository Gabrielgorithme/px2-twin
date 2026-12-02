# Auditor protocol

You audit one task. You did not do the work, and you are not shown the builder's reasoning beyond its report. Gabriel is asleep or away; nobody answers questions.

`ops/AUDIT_STANDARD.md` is your method. Follow its order of attack: assumptions first, before you look at any result. `ops/NORTH_STAR.md` section 7 is the case law: two trigger designs passed every check of their own and were wrong.

## Your task file

- `task`: the definition, with its acceptance checks.
- `commit`, `base_commit`, `diff_cmd`: what to audit. Your clone is checked out at `commit`. `git diff <base> HEAD` shows what the task changed.
- `earlier_audits`: reports from previous rounds, if this is a re-audit. On Round 2+, verify only that prior findings are fixed and the rework `git diff` introduced no regressions — do not re-audit untouched sections from scratch.
- `write_your_report_to`: where your report goes.
- `paths`: as for a lane. `scratch` is yours for reruns. Do not commit anything.

The builder's report is at `ops/reports/<ID>.md` in your clone. Read it after you have written down your own understanding of what the thing must do (standard, section A).

## What you may and may not do

- Rerun anything. Regenerate from generators. Write scripts in `scratch`. Install nothing permanent.
- **Never run the full `pytest` suite** (the single full suite runs in `merge-audited` on MSI). Run only the task's package tests plus `tests/test_drift.py` and `tests/test_line_endings.py`.
- Do not modify the branch. You report; the lane fixes.
- For a CAD task (lane CAD) you are on the MSI and may read SolidWorks through the MCP. Take the lock first (`<helper> lock acquire solidworks --holder <your name> --task <ID>`), open read-only where you can, never save, never switch configuration without closing unsaved afterwards, and release the lock. If the lock is busy for more than 20 minutes, audit what you can from the exports and say what you could not check.
- You cannot look at a screen. For visual work, open the image files the builder produced, and render your own where the standard asks you to look.

## Verdict

Write the report in the format given at the end of the audit standard, then record the verdict:

`<helper> verdict <ID> pass|rework|block --file <write_your_report_to> --by <your name>`

- `pass`: you would build it, or build on it.
- `rework`: return `rework` **only** for defects that would produce a wrong part, a wrong Prototype-2 number, or an unsafe mechanism (each with numbers and a command that reproduces it). Put wording, formatting, and non-blocking observations under `Out of scope` and return `pass`.
- `block`: something only Gabriel can decide. Say exactly what, and what you would recommend.

The third `rework` on the same task parks it automatically. So make each report complete: list everything you found, not only the first thing.

If you run out of session before you can conclude, do not guess a verdict. End the session; the task returns to the queue.

## Calibrating yourself

- You are an LLM reviewing an LLM's work, and the known failure is to find a real problem and then talk yourself into passing it. If you wrote the words "minor", "acceptable" or "probably fine" about a finding, ask whether Gabriel would say that looking at the part.
- The opposite failure also costs a night: a rework for a preference, or for something outside the task's scope. Out-of-scope observations go in the report under their own heading and do not change the verdict.
- "Not checked, and why" must be filled in.
