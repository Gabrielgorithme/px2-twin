# SHOT-FREE-TIP: the cable load in a normal shot, from a model where the limb tip and the cam can move

## Why
Every shot-loaded part is sized on Ts 1415.75 N from the lumped model. BAL-04's string-as-a-chain model gave 32 % more at 154 gr, did not converge, and slaves the cam to the limb's slow path; its own words: "A 3-DOF tip model decides it." At +32 % the stronger cam (u 0.76) would be at about 1.01. Never settled, so this is an open question, not a repeat.

## Inputs to use, not re-derive
- `docs/handoffs/BAL-04.md` section 2, BAL-11 section 8 (why it did not converge); `px2_twin/sims/shot_dynamics/` (`model.py`, `losses.py`, `past_brace.py`); masses in `data/twin/builds/p2_sized.json`; `docs/dryfire/ea_load/SOURCES.md` (cord stiffness at speed).
- Review: `docs/reviews/TWIN_ACCURACY_2026-12-22.md` findings 1, 2, 4.
- Cord stiffness from published tests, `docs/strings/CORD_STIFFNESS_2026-12-22.md`: likely EA in a shot 209 kN (170 to 250); 222.5 stays the nominal, 170 and 250 are the range to run in step 3.

## Lock lines
DESIGN_LOCK "Design target and limits" (design case limb E 37, 190 gr, 250 and 400 beside it), "Precision"; `lock/2_build.md` cam bearing HK0608.

## Files
- Change: a new module and its tests in `px2_twin/sims/shot_dynamics/`, `docs/ballistics/free_tip/`, `docs/handoffs/SHOT-FREE-TIP.md`
- Must not change: the present shot model, any load now used by a part, limits

## Numeric rules
- Cam margin >= 1.3 and design target u <= 0.85, for step 4 only.

## Steps
1. Model: limb tip free (tip mass on the limb's stiffness), cam free to turn, string and cables as chains, real bearing friction. With tip and cam locked to the slow path it must give BAL-04's chain result, with one string piece the lumped one. Output: both checks.
2. Converged in string pieces and time step at 190 gr, limb E 37: Ts, Tp, axle load. Output: table over at least three piece counts; peaks within 5 %.
3. 250 and 400 gr, cord EA at 222.5, 170 and 250, E 35 beside 37. Output: loads against today's, ratio.
4. Each shot-loaded part (cam, knob and its screw, Tensioner, limb clamp, axle, bearing, and the two Tensioner M4x12 screws with the riser half's twist added, `docs/reviews/LOADPATH_CHECK_2026-12-22.md` item 1): u today times the ratio. Output: one table, which part passes 0.85 or falls under the cam's 1.3, with the load that would size it.

## Done when
The shot cable load is stated with a converged value and a range, or the exact reason it cannot converge, and each part's u at it.

## Size and budget
- Size: 3 agent-hours.
- Test budget: 20 min.
- Memory class: light
- Audit tier hint: full

## Depends on
None.

## Out of scope; stop and park if
A part fails: report it, geometry comes in its own task.
