# SHOT-REGISTRY-REAUDIT: the audit register is right for the bolt and shot_dynamics sims

## Why
SHOT-REAUDIT (12-19) left both marked `changed`: other tasks edited their files after the last recorded audit.

## Inputs to use, not re-derive
- `docs/handoffs/SHOT-REAUDIT.md` (method, and the gate trap in decision 3: the register can only name a passed audit after the merge, so the targeted run deselects that test).
- `data/validation.json` entries `bolt` (BAL-05) and `shot_dynamics` (TWIN-6, TWIN-5).

## Lock lines
`run2/lock/5_test_edits.md`.

## Files
- Read: above; git history of `px2_twin/sims/bolt` and `px2_twin/sims/shot_dynamics` since the recorded commits
- Change: `data/validation.json` (these two entries), `docs/handoffs/SHOT-REGISTRY-REAUDIT.md`
- Must not change: sim code; other entries

## Numeric rules
- Ledger #31, real limit: more than 11 J at the bolt (read back, not changed)
- Ledger #13

## Steps
1. For each sim: every change since its audited commit, with what it does to the outputs. Output: table.
2. Re-run the sim's own checks and compare the main outputs before and after those changes (speed, energy, peak loads). Output: old -> new.
3. Record both as audited by this task, as SHOT-REAUDIT did. Output: diff.

## Done when
Each change since the last audit is explained with its effect; the register names this task for both sims.

## Size and budget
- Size: 1 agent-hours.
- Test budget: 20 min.
- Memory class: medium
- needs_sw: none
- Audit tier hint: full

## Depends on
- none

## Out of scope; stop and park if
A change moved a design number that no handoff reports: park with it.
