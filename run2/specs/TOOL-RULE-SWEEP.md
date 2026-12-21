# TOOL-RULE-SWEEP: no live note treats r 0.75 as a maximum, and the corners a larger fillet would help are listed

## Why
Gabriel 12-21: "I think a rule from the cam contaminated all parts CAM toolpath rules, 0.75 is my smallest corner radius on a flat end mill, i have ball end mills and don't have an upper radius limit, it's the opposite".

## Inputs to use, not re-derive
- Corrected rule: DESIGN_LOCK "CAD and hardware"; ledger #33b; `run2/lock/6_solidworks.md`.
- First hits (12-21): `docs/handoffs/SEAR-EDGE.md:43-48` (six sear edges at R0.75 "largest cutter"), `docs/handoffs/PLATE-FIX.md` decision 6, `docs/handoffs/PLATE-R075-CHECK.md:14,42`, `docs/established/PLATE-FIX.md`, `docs/e37_switch/verdicts.md`, `docs/cad/SLOT-TBONE.md`, `docs/cad/STOPS-CAD.md`.

## Lock lines
The corrected rule in the first input; `run2/lock/2_build.md` (12-13 cam line, now read as a lower bound).

## Files
- Read: `docs/handoffs`, `docs/established`, `docs/cad`, `docs/fe`, `docs/margin_sweep`, `run2/lock` (read only)
- Change: `docs/mfg/FLOOR_FILLETS.md` (new), `docs/mfg/MACHINING_NOTES.md`, `docs/handoffs/TOOL-RULE-SWEEP.md`
- Must not change: `run2/`, `docs/established/`, old handoffs (they are the record: list them, don't rewrite them), any CAD

## Numeric rules
- Ledger #33b (not a limit)
- Ledger #33, real limit: profile (wall-to-wall) corners >= R1.1, R0.6 minimum: a different rule, leave it alone
- Ledger #23, design target: u <= 0.85 (u < 1 is the fail line)

## Steps
1. Grep "largest", "r 0.75", "R0.75", "corner-radius" and read each hit in context. Output: table of file:line, part, corner, whether r 0.75 was used as a maximum.
2. For each such corner: today's u, its load, and whether the radius governs it. Output: the same table, ranked by u.
3. Mark the corners at u > 0.85 or governing their part as candidates, with the room as far as files show it. Output: proposed tasks, none queued.

## Done when
Every hit is classified; each corner limited by the wrong rule has its u; candidates are ranked. A line in the handoff names any lock or established line the coordinator should correct.

## Size and budget
- Size: 1 agent-hours.
- Test budget: 5 min.
- Memory class: light
- needs_sw: none
- Audit tier hint: light

## Depends on
- none

## Out of scope; stop and park if
No solve, no CAD edit, no change of a verdict. A corner found at u > 1: report it to the coordinator at once.
