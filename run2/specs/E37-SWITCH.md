# E37-SWITCH: the limb-stiffness design case goes from E40 to E37 everywhere (Gabriel 12-14)

Gabriel 12-14, asked which design case the checks should use (E40 was left over from before the 12-09 measurement of
35.5 GPa): "E37". DESIGN_LOCK now says so. This task makes the project consistent with it.

1. Find every place where E40 is used as the design or worst case: DESIGN_LOCK lines, the twin's presets and worst-case
   cases (search px2_twin for 40e9, 40 GPa, E40, x40/35, 1.118 and similar), margin tables in the twin's data, the
   dashboard and UI labels, docs/established facts, data/validation.json, and the run's acceptance texts in QUEUE.json
   for tasks not yet done.
2. Switch the design case to E37 (nominal stays E35). Where a result was computed at E40, re-judge it at E37: re-run it
   if the sim is cheap, otherwise scale it with the same basis the original used (state it), and label which.
3. A table of every check whose verdict or margin class changes: thing, E40 value, E37 value, limit, pass/fail before and
   after. Both directions: spots that now pass, and anything that would newly fail (none expected). Known: the outer plate
   SliderBody_OutPlateV2 (FE-MOVE3) is about u 1.01 at E37 (fixed by PLATE-FIX, not here).
4. Tests: where a test pins an E40 number, regenerate the reference at E37 by running the test's own code, and show old
   vs new in the handoff (DESIGN_LOCK §5). Never loosen a limit or a tolerance.
No resizes and no CAD change. Hand in docs/handoffs/E37-SWITCH.md, plain summary first (how many places, what changed),
then ## Decisions.

## Added 12-14 15:00: the design life (Gabriel), updated 15:30 to 5 000 shots
Gabriel: "this crossbow will never fire more than 500 times if it's a huge success for me." Then "5000 is good". DESIGN_LOCK: metal fatigue
is judged at 5 000 shots x scatter factor 5 = 25 000 cycles (was 20 000 shots / 10^5). Static, 600 N, dry-fire
and one-off limits unchanged; the limb strain rule is not changed.
5. In the same pass, re-judge every fatigue or life verdict at 25 000 cycles (with the original S-N source, stated):
   at least the sear-in-7075 rows (SEAR-7075 F3, F5: does the verdict "stays steel" still hold once fatigue is judged
   at 25 000 cycles? the static S9' row and the 14.8 N pull floor are not fatigue: report them as they are, noting that
   TRIG-HOLD may raise the pull floor), the cam fatigue at 154 gr (build-readiness item 8), the Tensioner 10^5-shot life at
   knob C (item 9), the LimbClamp blind-bore corner (item 4), the release block, the moving outer plate, the carriage
   screw, and anything else judged on a cycle count. Put them in the same verdict table.

## Added 12-14 17:30 from the queue review (docs/reviews/QUEUE_REVIEW_2026-12-14.md, model output, checked by the coordinator)
- **Protected files:** run2/ (DESIGN_LOCK, QUEUE.json) and docs/established/ are the coordinator's. Don't edit them:
  list each line to change (file, line, old, new, why) in your handoff under `## For the coordinator`, and I apply them.
- **The LimbClamp corner and the outer plate** are re-solved by BOW-CAD and PLATE-FIX at E37 and 25 000 cycles before
  you start; quote their results instead of re-judging them.

- The sear-in-7075 rows moved to SEAR-7075B (12-14 18:40): quote its verdict, don't redo it.

## Added 12-15 (coordinator, from BOW-CAD)
BOW-CAD measured the as-built limb tip mass in the CAD: 72.89 g per side (about 73.1 g with the black POM spacers), with the HK0608 bearing now in both cam assemblies. The models assume 55-70 g and the twin reads 63 g from the CAD-01 export. When you switch to E37, also switch the limb tip mass to the as-built value (73.1 g per side), re-run the energy and bolt speed at 154 gr and 250 gr, and list old vs new (energy, speed, efficiency, peak loads that change) in your handoff. Do not change the 11 J floor or any limit; report whether 154 gr still reaches it.
