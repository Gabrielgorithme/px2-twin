# TRIG-CHEEK-REJUDGE: the trigger cheek beside the release dowel is judged properly, and gets more material if it is really short

## Why
With the one 7075 strength (ALLOWABLE-7075) the row `trigger_cheek_shear_out` reads u 0.967: 256.6 MPa against 265.4 at N_st 385.4 N (600 N string), a hand bound. Over the 0.85 target. Gabriel's standing rule (12-19, again 12-21): "we should do geometric improvement to part strength whenever it's possible, not much harder to machine and buys some margin".

## Inputs to use, not re-derive
- `px2_twin/effort/rows.json` (the row and its formula), `docs/handoffs/ALLOWABLE-7075.md`, `docs/handoffs/FE-TRIG.md` (cheek ligament), `docs/handoffs/TRIG-SELFHOLD.md` and `TRIG-STOP-TRIM.md` (the block and halves as saved 12-21/22), `docs/handoffs/TRIG-TOL-REAL.md` (real loads).

## Lock lines
`run2/lock/3_trigger.md`; `run2/lock/6_solidworks.md`; DESIGN_LOCK "Design target and limits" (600 N string is the strength case).

## Files
- Read: above
- Change: the row and its test only if the model improves, `docs/fe/trig_cheek/`, `docs/handoffs/TRIG-CHEEK-REJUDGE.md`; if step 3 is needed: the cheek of TriggerLeft (TriggerRight follows), `docs/cad/TRIG-CHEEK-REJUDGE/`, `docs/cards/TRIG-CHEEK-REJUDGE_done.png`
- Must not change: the nut (frozen), the release block, the stop window, the look of the trigger; `cad_sync` accepts

## Numeric rules
- Ledger #23, design target: u <= 0.85; #24, real limit: yield 460 MPa; the shear value and its source as in the row
- Ledger #5-12, guidelines (screens): walls; the stress decides

## Steps
1. Read the saved halves back; say which ligament the row describes and whether its length is today's.
2. Re-judge at 600 N with a better model than the hand bound (contact FE of the dowel in the cheek, two meshes), and give the value at 331-408 N beside it. Do not lower the strength case. Output: u, where, old model against new.
3. Only if u is still over 0.85: more material around the dowel, the smallest edit he can mill the same way; interference over the whole pull; on copies, then in his CAD with backup, hashes and read-back.
4. If his CAD changed: one picture, old against new, in the builder prompt's quick style.

## Done when
One u for the cheek on the saved shape with its model stated, at 0.85 or under, or the reason geometry cannot reach it.

## Size and budget
- Size: 1.5 agent-hours.
- Test budget: 10 min.
- Memory class: medium
- needs_sw: edit (this PC only; the orchestrator makes the backup)
- Audit tier hint: full

## Depends on
- ALLOWABLE-7075: the value; TRIG-STOP-TRIM: the halves; TRIG-TOL-REAL: the real loads.

## Out of scope; stop and park if
It needs a visible change, a new set-up or a change to the nut.
