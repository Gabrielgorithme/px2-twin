# TWIN-LATCH-SPEC: it is known why the two latch models give trigger pulls 14-18 % apart, and which one the build should trust

## Why
Queued conditionally by the 12-21 proposal, "only if TRIG-REAL-LOAD finds the two models > 5 % apart". It did: SEAR-CAD's model reads the pull 14 to 18 % higher than the twin, and the self-hold 0.36 to 0.74 deg firmer (12 cells).

The self-hold decides more than the pull: at 331 N, mu 0.30 the least hold within 50 % of break is -0.03 deg in the twin (limit 0) and -0.77 deg in SEAR-CAD's model. With the rest 0.1 deg lighter the twin's trigger opens by itself. Which model is right decides whether that is a real problem.

## Inputs to use, not re-derive
- `docs/trig_real_load/real_load.json` (`gap_pct`), `docs/handoffs/TRIG-REAL-LOAD.md` Decisions: SEAR-CAD ran at its own nominal rest (-0.95 deg) and its own springs, so the comparison was not like for like.
- Bench sheet section 3: a degree of rest moves the groove pull by about 5.5 N and the hold by 2.3 deg.
- `docs/sear_cad/latch_cad.py`, `data/twin/builds/p2_pick_latch_spec.json`, TRIG-INSERT handoff.

## Lock lines
`run2/lock/3_trigger.md` (springs, 12-19 / 12-20 sear lines).

## Files
- Read: above
- Change: `docs/trig_real_load/model_gap/` (new), `docs/handoffs/TWIN-LATCH-SPEC.md`
- Must not change: both models; the build spec; sim thresholds

## Numeric rules
- Ledger #1, #3, #4 (the rules both models are read against)

## Steps
1. Run both models at 331 and 517 N, mu 0.05 and 0.30, with the same rest and the same springs. Output: the gap that is left, in pull and in self-hold.
2. Split the rest of the gap one input at a time (outline, roller, arm, spring torque). Output: a table that adds up to the total.
3. Say which input values match his CAD and the bought springs. Output: a list of build-spec values to change, old -> new, not applied.
4. State the self-hold at 331 N, mu 0.30 at rest -0.70, -0.80 and -0.90 deg from the model whose inputs match the design. Output: three values with their uncertainty.

## Done when
The gap is explained to within 3 % of the pull and 0.05 deg of the self-hold, one model is named as the one to trust for the self-hold (or the handoff says why neither is), and the spec values that differ from the design are named.

## Size and budget
- Size: 1 agent-hours.
- Test budget: 10 min.
- Memory class: medium
- needs_sw: none
- Audit tier hint: full

## Depends on
- none

## Out of scope; stop and park if
The like-for-like twin reads under 10 N at 331 N, mu 0.05: park with the numbers. Don't change the build: a follow-up task does it.
