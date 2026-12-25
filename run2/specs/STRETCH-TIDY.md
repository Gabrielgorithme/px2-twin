# STRETCH-TIDY: the trigger's rest band and two leftovers at the new low string force

## Why
With strings that stretch the bow latches down to 322.6 N, not 331 (STRETCH-ON, 12-25). With every tolerance at its worst the pull is 9.82 N at the bench sheet's lightest allowed rest, -0.90 deg: under Gabriel's 10 N minimum (12-21, a real limit). At the -1.00 set point 0.2 N is left, on assumed springs, bands and friction.

## Inputs to use, not re-derive
- `docs/handoffs/STRETCH-ON.md`, `docs/strings/STRETCH-ON/trigger_low.json` (cases at 322.6 N) and the script that made it
- `docs/trigger_hw/bench_sheet.md` section 3 (band, strip widths, bush marks), TRIG-TOL-REAL's handoff (why never past -1.10)

## Files
- Change: `docs/trigger_hw/bench_sheet.md`, `px2_twin/toy/toy_trigger.py` (`CHECK_FORCES_N`), `px2_twin/sims/bolt/guide_real_study.py` line 61, `docs/handoffs/STRETCH-TIDY.md`
- Must not change: his CAD, the trigger's parts, any limit

## Steps
1. Solve the all-worst build at 322.6 N, mu 0.05 and 0.30, at rests -0.95, -1.00, -1.05 and -1.10. Pull at r 38, both self-hold parts, roller clearance.
2. Light end of the band: the lightest rest that keeps 10 N or more and both self-hold limits, with the 0.03 mm the strip can be read to. Set point: the middle of what is left, if that gives more pull than -1.00 without passing -1.10.
3. Bench sheet section 3: band, strip widths, bush marks, expected figures at 323 N, and "pull measured under 10 N at r 38: bushes further down". Replace every 331 N that means the low latched force.
4. `CHECK_FORCES_N`: 322.6 instead of 331. Old against new for each result that moves.
5. `guide_real_study.py`: shot energy from `stored_J(df, probe) - stored_J(df, df.brace)`, not the limbs alone (15.69 against 16.09 J). Say whether BOLT-GUIDE-WALL-CAD's margins would move with it.

## Done when
No rest the sheet allows gives under 10 N or a self-opening trigger in the all-worst build, or the task is parked with what the trigger would need.

## Size and budget
- Size: 2 agent-hours. Test budget: 30 min. Memory class: medium. needs_sw: none. Audit tier hint: standard

## Out of scope; stop and park if
A new spring, a part change, or a lower limit is needed.
