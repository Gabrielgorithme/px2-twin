# TRIG-SELFHOLD: a part-pulled trigger is always pushed back, never carries on opening by itself, on any build the bench can set

## Why
At the real latch (331 N, mu 0.30) the string stops pushing a half-pulled trigger back with only 0.03 deg to spare on the twin model, and with the rest 0.1 deg lighter the trigger opens by itself. SEAR-CAD's model says 0.77 deg to spare. Gabriel 12-21: "An agent must Evaluate the goal, think and learn about how to do it, do it". One agent owns it end to end; no question goes back to him with a model comparison.

## Inputs to use, not re-derive
- `docs/handoffs/TRIG-REAL-LOAD.md`, `docs/trig_real_load/` (method, `rest_sweep`, `sensitivity_R6_331N_mu030`, `gap_pct`). SEAR-CAD's model ran there at its own rest (-0.95 deg) and its own springs, so the 14-18 % pull gap and the 0.36-0.74 deg hold gap are not like for like.
- `docs/sear_cad/latch_cad.py`, `data/twin/builds/p2_pick_latch_spec.json`, `docs/handoffs/TRIG-HOLD.md`.
- What the bench can set: `docs/trigger_hw/bench_sheet.md` section 3 (set point -0.80 deg, limit -1.0 deg, a reading good to about 0.1 deg).
- Over-travel margin 0.74 deg and tolerance bands: `docs/handoffs/TRIG-INSERT.md` section 4.

## Lock lines
`run2/lock/3_trigger.md` (12-14 "If i can get more safety within that I want it"; the 12-21 pull minimum; the frozen nut); `run2/lock/6_solidworks.md` (backup, sketch edits, floor fillets 12-21, machinability).

## Files
- Read: above; his CAD
- Change: `docs/trig_selfhold/` (study, scripts, JSON, outlines), `docs/cards/TRIG-SELFHOLD_*.png`, `docs/cad/TRIG-SELFHOLD/`, `docs/handoffs/TRIG-SELFHOLD.md`; with the go-ahead of step 7 only: `TriggerLeft`, `TriggerRight`, `TriggerReleaseBlock`
- Must not change: `NutV2` (frozen); sim thresholds; the build spec, the meshes and the twin (CAD-RESYNC-NEXT moves them); `cad_sync` accepts; the bench sheet

## Numeric rules
- Ledger #3, real limit, two parts: hold at latch <= -2 deg; least hold within 50 % of break <= 0 deg
- Ledger #1: pull >= 10 N (real limit), 15 N target, 331 N, mu 0.05, r 38 mm, rest named
- Ledger #4: break >= 1.5 deg (real limit), <= 4 deg (guideline)
- Ledger #33, #33b: profile corners >= R1.1 (R0.6 minimum), one set-up; floor fillets have no upper radius limit
- Ledger #23, #24: u target 0.85 on 7075 (460 / 338 MPa) for a changed stressed section

## Steps
**Evaluate the goal**
1. Write what the rule protects and against what: 331-408 N, mu 0.05-0.30, the rest and springs the bench can really set. Output: a derived target for the least hold, in degrees, that covers the bench reading, the spring ends and the model's scatter, labelled assumed or simulated term by term.

**Think and learn**
2. Short sourced study of how real sears and triggers ensure it (engagement angle and its sign, contact normal against the pivot, return spring, friction range). Output: one page with links, and what applies here.
3. Read his current CAD back first. Run both models at the same rest, springs and friction. Output: the gap that is left, split by input, and which model matches his CAD.
4. State the least hold at 331 and 408 N, all frictions, at rest -0.70, -0.80, -0.90 deg on that model. Enough against step 1: say so with the numbers, change nothing, go to step 8.

**Do it**
5. If it is short: compare 2-4 shapes, geometry first (for example the block's face angle or where the contact normal passes the pivot), inside his shop rules. Output: hold, pull, break, over-travel margin and strength for each, old against new, and a pick.
6. Build the pick on copies (`copy_to_scratch`): sketch edited, fully defined, interference over the whole swing, flat-mill check. Contact outlines from that export with `px2_twin/cad_outline.py`; every check above re-run on them.
7. Apply to his CAD only when `C:/PX2work/run2_state/questions/TRIG-SELFHOLD-CAD.answer.json` holds his yes, or the coordinator's message quotes it. Then backup path, edit, save, reopen, read back, hashes.
8. One picture for him, old against new (or the unchanged trigger with its margin). List the build-spec values that differ from his CAD, old -> new, not applied.

## Done when
The least hold meets step 1's target over the whole band and every rest the bench can set, on the model shown to match his CAD, with pull, creep and over-travel re-checked: on the unchanged part, or on the new shape saved and read back in his CAD.

## Size and budget
- Size: 5 agent-hours, more than one session: keep `## Next steps` in the handoff current.
- Test budget: 20 min.
- Memory class: sw
- needs_sw: edit (this PC only, the orchestrator makes the backup)
- Audit tier hint: full

## Depends on
- none

## Out of scope; stop and park if
- His: a change of look he would notice, a real limit lowered, anything on the frozen nut, or no yes on file at step 7 (park with the finished design on the copies, and old against new).
- A shape that leaves less than today's 0.74 deg of over-travel margin is not a pick: redesign it, no park. The over-travel trim itself is TRIG-STOP-TRIM's.
- A SolidWorks fault or his unsaved work: restore the backup, park.
