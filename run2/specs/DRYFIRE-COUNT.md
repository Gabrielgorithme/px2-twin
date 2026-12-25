# DRYFIRE-COUNT: how many dry fires the bow survives

## Why
Gabriel, 12-25: "Study how many dry fires it survives", right after asking whether the cam survives one. Every study so far judges one dry fire. The cam comes first, then the rest of the bow: the count that matters is the weakest part's.

## Inputs to use, not re-derive
- Loads: `docs/dryfire/settle/` (`runs.json`: cable 5050 N, band 4620 to 5350; string 2630 N; histories including the ringing after the peak). `docs/handoffs/DRYFIRE-SETTLE.md` for each part's one-shot verdict.
- Cam `t5` as in his CAD: `docs/handoffs/CAM-FEET.md` (640 MPa linear at the string post neck, 598 by the cable groove; 0.40 and 0.26 % permanent strain, one density), `docs/cam_feet/`, `docs/cad/CAD-RESYNC-LAST/`.
- Cable mount: the approved slim shape `w13` (`docs/handoffs/DRYFIRE-PARTS-SLIM.md`), not today's. Limb clamps: `docs/handoffs/CLAMP-BORE.md`, `docs/dryfire/clamp_bore/`.
- Normal shots' fatigue: `docs/handoffs/SHOT-CORD.md`.
- Strengths: `docs/handoffs/ALLOWABLE-7075.md` (460 yield, 338 fatigue).

## Lock lines
`run2/lock/0_rules_and_sources.md` rule 28 (one accidental dry fire) stays as it is; `run2/lock/2_build.md:54-64` (accepted marks). DESIGN_LOCK "Precision".

## Files
- New: `docs/dryfire/count/` (README, scripts, JSON), `docs/handoffs/DRYFIRE-COUNT.md`, one picture in `docs/cards/`
- Must not change: his CAD, the twin, limits, other studies

## Numeric rules
- Ledger #28 is not changed and not re-judged

## Steps
1. **The cam under repeated dry fires.** Elastic-plastic solve with a cyclic 7075-T6 model (sourced: cyclic yield, hardening, both named), load and unload repeated until the strain per cycle settles: does the mark stop growing after the first ones (shakedown) or grow every time (ratchet)? Neck and groove, two densities at the deciding spot.
2. **Cycles to a crack** at those spots from a sourced strain-life curve for 7075-T6 with the mean stress in it (Smith-Watson-Topper or Morrow; run both), counting the ringing after each peak as cycles too. State the scatter used for a safe count and the machined-surface effect. Beside it: the share of life one dry fire costs against normal shots, so "N dry fires plus 5 000 shots" can be answered.
3. **When it stops working before it cracks:** how far the string post and cable groove have moved after 1, 5, 10, 50 dry fires, against what would shift the string track, the bearing fit or the cams' timing (0.05 mm precision).
4. **The other parts at the same loads:** Tensioner and knob `w13`, shoulder screw, limb clamps (slot face and cap bore mouth), axles, bearings (dent), riser, rear limb holders, limbs. Existing stresses with the same strain-life method; a new solve only where a part could govern.
5. **Cable and string.** No data exist for repeated peaks near the breaking load of his cord: search once for sourced Dyneema/UHMWPE figures on repeated high loads. Give the result as a dependence on the eye's real strength (4777 and 7200 N are both assumed), never as one confident number.
6. **Answer table:** per part: dry fires until the first permanent mark, until it should be replaced, until a crack; low / likely / high; label. Then the bow: which part ends it first and what he should look at after each dry fire.
7. One picture for a phone: parts in order of the number of dry fires they take, as bars on a log scale, plain words, no codes, uncertain parts shown as uncertain.

## Done when
The handoff opens with one plain sentence each for the cam and for the whole bow, with ranges; the auditor can redo the strain-life step from the JSON.

## Size and budget
- Size: 3 agent-hours. Test budget: 10 min. Memory class: medium (solves on Winder, batched). needs_sw: none. Audit tier hint: full

## Depends on
- DRYFIRE-PARTS-SLIM, CAD-RESYNC-LAST: the shapes

## Out of scope; stop and park if
Shape changes, a home test, or any wording that makes a dry fire sound safe or repeatable on purpose.
