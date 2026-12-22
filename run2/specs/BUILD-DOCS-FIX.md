# BUILD-DOCS-FIX: the bench sheet and shopping list say what the locked design needs, so he does not ream or buy the wrong size

## Why
Audit 12-21 (follow-ups 2.1, 1.2; precut items 3, 5, 6, 12): the bench sheet still tells him to ream Ø2 for pins that are Ø3 now.

## Inputs to use, not re-derive
- Pins: `docs/trigger_hw/bench_sheet.md:18,24` say Ø2 for pins C and D, sear stop, nut stop; `docs/cad/STOPS-CAD.md`: C, D and nut stop are Ø3, the sear stop has no dowel.
- Spacers 4.975 / 0.425 mm: `docs/handoffs/SEAR-BACKER.md:25,74`. Sear boss faced to 0.05-0.08 mm per side: `docs/handoffs/SEAR-CAD.md:1652,1813`.
- Spring coil: 0.1725 mm seated, 0.758 mm as drawn: `docs/handoffs/CAD-RESYNC-1220.md:34`. Test 7 says the trigger rests "at about 15 deg on the roller"; it is about 18.6 deg: `docs/handoffs/TRIG-INSERT.md:93`.
- Rest setting: TRIG-REAL-LOAD (a rest lighter than about -0.77 deg can self-open at 331 N) and TRIG-TOL-REAL's recommendation.
- `docs/procurement/SHOPPING_LIST.md:474` and `shopping_list.csv` (P29 "A2 or 8.8" -> 8.8 only).

## Lock lines
`run2/lock/7_order_and_later.md` (sear, springs, 12-19 to 12-21); `run2/lock/3_trigger.md` (R6).

## Files
- Read: above
- Change: `docs/trigger_hw/bench_sheet.md`, `docs/procurement/SHOPPING_LIST.md`, `docs/procurement/shopping_list.csv`, `docs/handoffs/BUILD-DOCS-FIX.md`
- Must not change: links, prices and quantities other than P29; any design value

## Numeric rules
- Ledger #3, #4 for the rest setting
- Ledger #15 for the stop block

## Steps
1. Correct pin sizes, spacers and P29. Output: old -> new with the source of each.
2. Item 8: where to press, at what radius, which kg reading passes (from 40.5-43.1 N mm latch closing, SEAR-MARGIN). Output: the line and its arithmetic.
3. New release block (his CAD since 12-21, `docs/handoffs/TRIG-SELFHOLD.md`): section 3 and tests 1, 2b and 5 still carry the old R6 face. Renew the hold, break and pull figures, the slopes per degree of rest and the "never past -1.0 deg" cap (at 331 N, mu 0.30 the break is 4.05 deg at rest -0.80, up to 4.43 deg over the draws). Output: old -> new.
4. Test 7: about 18.6 deg instead of 15. Section 3: the rest from TRIG-TOL-REAL, with "never lighter than" and "never past"; it applies only with the trimmed halves (in his CAD since 12-22), say so. TRIG-TOL-REAL: rest -1.00, never lighter than -0.90, never past -1.10. Reword the rule "break past 4 deg at 517 N: turn 7 deg back up" so it never sends the rest lighter than -0.90 (a long-travel build reads 4.15 deg there and is safe). Recompute the bush-mark table for -1.00, -0.90 and -1.10.
5. Nut catch check from `docs/handoffs/NUT-CATCH-REAL.md` "Bench line", with its audit's corrections: he measures the hex key first and gets the feeler limits from it (gap = key - 3.54, drawing band +-0.05; a fixed 0.35 mm limit would refuse a good nut with a 3.93 mm key); the rule is held down on the key (the flat is only about 2.3 mm wide and the dowel about 5.6 mm away). It comes BEFORE the sear's nose-dowel holes are drilled: the only remedy for a low catch moves those holes. "Before every cocking: nut rolled fully open."
6. Add hand checks: sear swings free after facing, S1 wire clears the lug, coil clears the trigger; StopBlock98A held with a drop of CA glue (it carries no load).

## Done when
Each size on the sheet matches the lock, the CAD read-back and the shopping list; each new line can be followed with calipers and a kitchen scale.

## Size and budget
- Size: 1 agent-hours.
- Test budget: 5 min.
- Memory class: light
- needs_sw: none
- Audit tier hint: full

## Depends on
- NUT-CATCH-REAL: the nut check and its place in the order.
- TRIG-TOL-REAL: the rest setting written in section 3.

## Out of scope; stop and park if
Two sources disagree on a size: read the CAD record, name both, park only if the record does not settle it.
