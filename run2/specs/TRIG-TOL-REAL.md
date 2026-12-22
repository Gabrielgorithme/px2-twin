# TRIG-TOL-REAL: the worst build's creep and self-hold are known at the bow's real latch force, with the rest setting that keeps both safe

## Why
TRIG-REAL-LOAD (12-21): at 331 N and high friction the part-pulled trigger holds itself by only 0.03 deg at the -0.80 deg rest and opens by itself (+0.07 deg) at -0.70. That margin is smaller than the model's scatter (about 0.15 deg, TRIG-REVIEW-CHK) and only nominal parts were judged.

## Inputs to use, not re-derive
- `docs/handoffs/TRIG-REAL-LOAD.md` and `docs/trig_real_load/real_load.py` (method: value interpolated at 50 % of break, springs at the worst accepted ends per friction).
- Bands: TRIG-INSERT handoff section 4 (pivots +-0.048, seats +-0.02, outlines +-0.02 mm); draws: SEAR-BUSH `docs/sear_bush/mc_summary.json` (judged at 517 N only).
- Rest limits: set point -0.80 deg, never past -1.0 deg (`docs/trigger_hw/bench_sheet.md` section 3; both from the old R6 block: derive the firmest rest again on the new block).

- `docs/handoffs/TRIG-SELFHOLD.md`: run the draws on the model, input values and trigger shape it ends with, against its target for the least hold. The 0.03 deg above is the twin's, on the old shape.

## Lock lines
`run2/lock/3_trigger.md` (R6, 12-14: "If i can get more safety within that I want it"); ledger #3, #4.

## Files
- Read: above
- Change: `docs/trig_tol_real/` (new: script, JSON, one plot), `docs/handoffs/TRIG-TOL-REAL.md`
- Must not change: sim thresholds; CAD; the bench sheet (BUILD-DOCS-FIX writes it)

## Numeric rules
- Ledger #3, real limit, two parts: hold at latch <= -2 deg, and the least hold within 50 % of break <= 0 deg
- Ledger #4: break >= 1.5 deg (real limit); <= 4 deg (guideline, reported)
- Ledger #1: pull >= 10 N at 331 N, mu 0.05

## Steps
1. Bound the scatter of the interpolated self-hold value (step, half step, neighbouring springs). Output: +- deg.
2. Run SEAR-BUSH's draws plus the worst corners at 331 and 408 N, mu 0.05 and 0.30, on the CAD contact outlines. Output: per draw break, both hold values, pull.
3. Repeat the worst draws at rest -0.80, -0.90 and -1.00 deg. Output: a table, and the lightest rest at which every draw holds by more than the scatter.
4. State what that rest costs: pull, creep, and the over-travel margin (0.74 deg nominal at -0.80, 0.1 deg less per 0.1 deg).

## Done when
Every draw judged against both parts of the hold rule and the 1.5 deg floor at the real band; a rest setting recommended, or "none exists".

## Size and budget
- Size: 1.5 agent-hours.
- Test budget: 15 min.
- Memory class: medium
- needs_sw: none
- Audit tier hint: full

## Depends on
- TRIG-SELFHOLD: it says which latch model is right, and it may change the trigger's shape

## Out of scope; stop and park if
A draw self-opens at every rest down to -1.0 deg, or breaks under 1.5 deg: park with the hold-angle plot (G5). No threshold or CAD change.
