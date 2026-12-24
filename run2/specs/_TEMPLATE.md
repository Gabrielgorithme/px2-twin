# <ID>: <one-line outcome, what is true when it is done>

<!-- Template for the coordinator's spec writer. Aim for 150-400 words; Run 3's longest specs (over 800 words) did no
better. Delete these comments. Each heading below must be present, even if its answer is "none". -->

## Why
<At most 3 lines, with the decision, card or Gabriel quote that queued it, dated.>

## Inputs to use, not re-derive
<Established facts as file:line, value, label. Geometry: say where the current CAD read-back or export is, or that this
task makes it.>

## Lock lines
<The decision-log entries that apply, as `run2/lock/<file>.md` plus a search term (part name or date). The orchestrator
injects them into the prompt. "None beyond the standing rules" is a valid answer.>

## Files
- Read:
- Change:
- Must not change:

## Numeric rules
<Each number the task is judged against, with its row in `run2/lock/0_rules_and_sources.md` (real limit or guideline) and
its load case. Don't list guidelines among Gabriel's limits (12-21).>

## Steps
1. <Each step ends in an output someone can check: a number with its label, a file, a test, a picture.>

## Done when
<Point to the frozen acceptance lines; add numbers only where acceptance lacks them.>

## Size and budget
- Size: <0.5-2 agent-hours. Split anything planned past about 3 h; bundle docs-only pieces under 0.5 h.>
- Test budget: <20 min of pytest per session (the hook's default); raise it with `test_budget_min` only when measuring
  is the task, and say how many runs and why.>
- Memory class: <light | medium | heavy, by the largest process (heavy = an FE solve, a twin build or a browser
  campaign).>
- needs_sw: <none | read (measure, read back, no save; may run on Winder) | edit (saves his CAD; this PC only, the
  orchestrator makes the backup)>
- CAD tasks: <name the existing sketch each change belongs in; acceptance includes the `sketch_quality` table, the
  `edit_test` and no new stacked patch (`docs/cad/sketch_method/EDITABLE.md`)>
- Audit tier hint: <automatic (twin UI, tools or docs only, records no number) | light | full (any number, margin,
  allowable, CAD or frozen file)>. The orchestrator decides from the diff; the higher tier wins.

## Depends on
- <ID>: <why, in a few words: a shared file, the CAD it edits, a number it produces. A dependency with no reason is
  dropped by the queue lint.>

## Out of scope; stop and park if
<What not to touch, and the conditions that need the coordinator or Gabriel (a limit, money, his goals, a new CAD
change).>
