# Handoff format (from 2026-12-21)

A handoff is read by the next session on the task, by the auditor (the Result block and `## Decisions`), by the coordinator, and by later tasks that need one number. Each of them wants the current state, not the story. Run 3's handoffs grew by appending session after session (median 14 kB, up to 336 kB), and every reader paid for it.

Rules:
- About 80 lines in all. The Result block on top is at most 2 KB.
- Each session **replaces** the Result block and `## Next steps`; it does not append. `## Decisions` keeps one line per decision, newest last; a reversed decision is edited in place with the date.
- Session history worth keeping (dead ends, long tables, logs) goes to `docs/handoffs/_log/<ID>.md`, appended there freely. Big tables and data go in a file the handoff links.
- Every number carries its unit and label (`simulated`, `measured`, `assumed`; "simulated, one density" where one mesh was used).
- Older handoffs keep their shape. `AS-SIZE.md` and `TWIN-9.md` are parsed by tests: never restructure them.

Skeleton:

```markdown
# <ID>: <one-line outcome>

## Result (session <n>, <YYYY-MM-DD>)
Status: ready | continue | needs_human.
<3-10 lines: what is true now, the governing numbers with margins, what changed on main or in the CAD,
what the auditor should check first. At most 2 KB.>

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|

## Decisions
- <date> Decided: <choice>; alternatives <a, b>; why <one line>.

## Next steps
<Only on continue or needs_human, at most 20 lines: what is left in order, the exact commands, cache keys and
result files to reuse.>

## Open for Gabriel
<Only if a question remains: the question in his form, "Are you okay for changing X, for purpose Z?", and the
picture `docs/cards/<ID>_<short>.png`.>
```
