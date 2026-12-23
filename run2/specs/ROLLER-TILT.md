# ROLLER-TILT: the sear's roller on today's release block when the axle is slightly tilted

## Why
TRIGGER-FIELD (12-23): 888 MPa on the 1063 MPa limit (u 0.836) for a perfectly aligned roller at 600 N. The block went from R6 to R4 on 12-21 (TRIG-SELFHOLD-CAD, approved) and the limit from 1162 to 1063 (yield 460), after TRIG-NOBLOCK judged the tilt. Its audit scales SEAR-BUSH's tilt ratio to about 1220 MPa at 600 N before run-in.

## Inputs to use, not re-derive
- `docs/handoffs/TRIG-NOBLOCK.md` 2.1, 2.2 and Decision D4 (tilt is judged after run-in: the high end beds in once, then the line bears evenly), `docs/trigger_noblock/noblock.py`, `tshift.py`.
- `docs/handoffs/SEAR-BUSH.md` (Ø7 roller, two-cheek axle, tilt chain), `docs/handoffs/TRIG-HW.md` 5.1 (0.69 mrad with the bonding method in the build notes).
- `docs/handoffs/TRIGGER-FIELD.md`, `docs/fe/trig_field/contact.json`; `docs/handoffs/TRIG-SELFHOLD-CAD.md`; latch forces from DESIGN_LOCK "Real limits".

## Lock lines
`run2/lock/3_trigger.md` release block lines (7075, separate part); `0_rules_and_sources.md` rows 37-39; DESIGN_LOCK "A short margin is fixed with geometry first".

## Files
- Change: `docs/trigger_noblock/tilt_r4.*`, `docs/handoffs/ROLLER-TILT.md`
- Must not change: CAD, limits, sims, TRIG-NOBLOCK's records

## Numeric rules
- Judge at 600 N; 408 N and 331 N beside it, without verdict. Tilt 0, 0.69, 1.3, 2.0 mrad.

## Steps
1. The tilt today's sear can have, from its real span and hole tolerances. Output: mrad, typical and worst, assumed.
2. TRIG-NOBLOCK's model on Ø7 / R4 / today's forces: pressure before run-in, run-in dent, pressure after. Output: table; the old case reproduced first.
3. The latch rules with the face sunk by that dent (as tshift.py did). Output: pull, self-hold, break angle, old against new.
4. Verdict by D4's method. If it fails there: the smallest shape change of the block alone (radius, or a crown his 3-axis can cut) with the self-hold it costs. Output: one line, or a proposed edit with numbers.

## Done when
One table says whether today's block stands the real tilt, before and after run-in, at 600 N, and what to change if not.

## Size and budget
- Size: 0.75 agent-hours.
- Test budget: 3 min.
- Memory class: light
- Audit tier hint: light

## Depends on
- TRIGGER-FIELD: the aligned contact on today's block.

## Out of scope; stop and park if
The self-hold (it must stay solved) would have to be given up.
