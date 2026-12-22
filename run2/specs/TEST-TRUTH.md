# TEST-TRUTH: three tests that could never fail now can

## Why
Audit follow-ups 2.3 and 2.8 (12-21): two assertions end in `or True`, and the stow floor test compares a status with its own rule.

## Inputs to use, not re-derive
- `px2_twin/web/3d/test_toy_latch.py:60` and `:338` (`or True`).
- `px2_twin/twin/test_twin1b.py:97`: `box.status == ("PASS" if box.value >= box.limit else "FAIL")`; TWIN-COCK's value was 4.05 against -2.4.

## Lock lines
`run2/lock/5_test_edits.md` (these edits make checks stricter).

## Files
- Read: above
- Change: those two test files, `docs/handoffs/TEST-TRUTH.md`
- Change also: `px2_twin/web/3d/checks/string_clearance.py` and a small test for it (step 4)
- Must not change: product code; any other assertion

## Numeric rules
- None

## Steps
1. Rewrite each `or True` line as the check its comment intends, or delete it if another assertion covers it. Output: which, and why.
2. Pin the stow floor: status PASS and margin positive.
3. Break each checked thing once on purpose. Output: three failures quoted, then restored.
4. `px2_twin/web/3d/checks/string_clearance.py` caps every depth at the string radius when a part's raw mesh is not watertight (found by DRYFIRE-RING's audit). If DRYFIRE-RING has not fixed it: merge vertices before the watertight test. Then run it once again for the one claim that rests on it (TWIN-UI2.1: "no contact deeper than 1.000 mm, one string radius", which looks like the cap). Output: old and new depths; a real contact goes in the handoff, not fixed here.
5. Grep the tests for other `or True` and `assert True`. Output: list, not fixed here.

## Done when
No `or True` in the two lines; each of the three checks fails under its mutation.

## Size and budget
- Size: 1 agent-hours.
- Test budget: 20 min.
- Memory class: browser
- needs_sw: none
- Audit tier hint: automatic

## Depends on
- none

## Out of scope; stop and park if
A rewritten assertion fails on today's code: that is a real bug. Leave the assertion, park with what it shows.
