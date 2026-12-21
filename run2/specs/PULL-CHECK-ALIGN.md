# PULL-CHECK-ALIGN: the twin's trigger-pull check follows Gabriel's answer: 10 N minimum, 15 N target

## Why
Gabriel 12-21, asked to lower the minimum from 15 to 10 N: "Yes if 10N is reasonable, I have no idea what a normal trigger pull force is" (checked: 2.25 lb, light end of published crossbow triggers); later "Trigger pull is fine". No geometry change for the pull.

## Inputs to use, not re-derive
- `px2_twin/sims/latch_contact/sim.py:2974` `TRIGGER_PULL_FLOOR_N = 15.0` and its check; `test_sim.py:43` `5.0 < pull < 45.0`.
- TRIG-REAL-LOAD (`docs/trig_real_load/real_load.json`, simulated): at 331 N, mu 0.05, bench rest -0.80 deg, the governing pull at r 38 mm is 10.3 N; with the rest 0.1 deg light it is 10.0 N; at the groove's far end 11.2 N.

## Lock lines
`run2/lock/3_trigger.md` (12-21 pull line); ledger #1.

## Files
- Read: above
- Change: `sim.py` (constant, check text, version), `test_sim.py`, one new test case, `docs/handoffs/PULL-CHECK-ALIGN.md`
- Must not change: the latch physics; the pull model; other checks; frozen presets

## Numeric rules
- Ledger #1: 10 N hard minimum (real limit), 15 N target, at 331 N, mu 0.05, r 38 mm, rest setting named
- Ledger #2, guideline: 45 N cap

## Steps
1. Check: FAIL under 10 N, WARN from 10 to 15 N, PASS from 15 N; the text names the load, friction, finger radius and rest it was judged at. Output: diff.
2. Test at the judged case (331 N, mu 0.05, rest -0.80 deg): pull >= 10 N, status WARN. Replace the old 5-45 bound with the real one. Output: tests that fail when the floor is broken by a deliberate mutation.
3. List the builds and presets whose status changes. Output: old -> new.

## Done when
The check says 10 N / 15 N with its load case; the old bound is gone; status changes are listed.

## Size and budget
- Size: 0.5 agent-hours.
- Test budget: 15 min.
- Memory class: light
- needs_sw: none
- Audit tier hint: full

## Depends on
- none

## Out of scope; stop and park if
A current build (not a frozen preset) reads under 10 N: park with the number.
