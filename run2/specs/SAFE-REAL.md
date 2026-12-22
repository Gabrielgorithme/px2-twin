# SAFE-REAL: the manual safety is checked on today's trigger, and the bench sheet says what was decided

## Why
Two reviews on 12-22. The safety's margin (SAFE-NEW, CAD-SAFE: 0.85 deg worst case) uses a break angle of 2.80 deg from the trigger before TRIG-STOPS, TRIG-SELFHOLD and the stop trim; the reviewer estimates about -0.3 deg with everything at its worst today. The bench sheet keeps the nut-sear contact dry, against Gabriel's 12-18 decision, and one of its tests would fail a good build.

## Inputs to use, not re-derive
- `docs/reviews/TRIGGER_2026-12-22.md`: findings 1, 3, 4, 5, 6 with lines (a lead, not a result: its margins are hand estimates).
- `docs/safe_new/safe_new.py`; `px2_twin/sims/latch_contact/`; TRIG-TOL-REAL and CAD-RESYNC-NEXT handoffs for today's break, rest and outline; `run2/lock/3_trigger.md` (grease line 12-18); `docs/handoffs/SEAR-CAD.md` (slow release, hung bow).

## Lock lines
DESIGN_LOCK "A short margin is fixed with geometry first ... without asking"; "Bought parts ... about ±0.1 mm"; `lock/3_trigger.md` grease.

## Files
- Change: `docs/safe_new/` (new script or new inputs, the old result kept), `docs/trigger_hw/bench_sheet.md`, `docs/handoffs/SAFE-REAL.md`
- Must not change: simulators, limits, his CAD

## Numeric rules
- Pull cap, over-travel and tolerance rows of `run2/lock/0_rules_and_sources.md` that SAFE-NEW used: quote them.

## Steps
1. Safe stop to break, on the outline cut from today's CAD: nominal, worst case with the project's bands, random builds, and the garage-work features at ±0.1 mm. Output: old beside new, one table, simulated.
2. Short: the smallest change to the TriggerLeft pocket's stop end (the review suggests 0.07 mm) that restores SAFE-NEW's margin, Safe still engaging at every build. Output: exact dimension, for a CAD task; no CAD edit here.
3. Bench sheet: grease as decided, slow-release check, rule for a hung bow, pivot greased before the self-return tests, test 7's travel limit from step 1, and no test at full draw that would end in a dry fire if it fails. Output: each changed line with its source.
4. A three-line "is it really latched" card in the sheet. Output: the lines.

## Done when
The safety's margin is stated for today's parts, with the CAD change if one is needed, and the sheet contradicts no lock line.

## Size and budget
- Size: 1.5 agent-hours.
- Test budget: 15 min.
- Memory class: light
- Audit tier hint: full

## Depends on
- CAD-RESYNC-NEXT: it brings the trigger outline and the break angle of today's CAD.

## Out of scope; stop and park if
A limit would have to change, or Safe cannot engage with the needed margin by geometry.
