# PINS-SIMPLE: dowel and pivot simplifications from HW-SIMPLIFY (ideas I2, I3, I5, I8)

Gabriel 12-14: "the simplifications I'm looking for are mostly springs, dowels, rollers etc." Screws are his: "I said to
just list the screws and I'll take care of it". So I7 (K14 grade) and I9 (screw lengths) are dropped, and screws stay
listed, not optimised.

Do these four, from docs/handoffs/HW-SIMPLIFY.md and docs/hw_simplify/ideas.csv:
- **I2:** the release-block Ø1 dowel becomes a piece of the Ø1.0 music wire (P06) already bought; check the hole fit
  and that it carries no load, as the study says.
- **I3:** the BoltHold pivot on an M2 x 10 screw in a tapped ear; the grooved rod (P19) and the e-clip kit (F03) out.
  Ear tapped M2, arm hole Ø2.1, spring clearance and swing unchanged, head clear of the bolt and BoltGuide (low head if
  tight). M3 stays rejected (ligament).
- **I5:** the 2 x 25 and 6 x 26 dowels used at their bought length, no grinding: interference-free over the lever sweep
  and stow, the bore depth set to suit, the limb-axle bearing length the same or longer (DRY-PAST unchanged or better).
- **I8:** the eccentric bushes made to fit on assembly, offset ±0.03 instead of a ±0.005 OD band; the bench rule
  written as an angle ("rest ≥ −1.0°").
Every check is re-done properly (the study's margins are assumed hand checks). If one fails, skip that idea and say why;
the others go on.

Apply to his CAD (his 12-14 direction): backup zip of every file you'll save, checked before the first save; mem_guard
before saves (at least 1.5 GB of free commit); interference check; twin re-read for the changed parts. Update the
shopping list, CSVs and Excel (make_xlsx.py read-back). Hand in docs/handoffs/PINS-SIMPLE.md, plain summary first, then
## Decisions.

## Added 12-14 11:00 from the trigger hardware review (Gabriel: "Feel free to queue anything else from the fable review")
The review (docs/reviews/TRIGGER_HW_REVIEW_2026-12-14.md) is model output: check each point before using it, and say what you found.
- **I2's wire length:** 9.2 ±0.1 (garage cut).
- **BoltHold gap 3.5 → 4.5 (idea 6):** move the bracket ear out 1 mm so a stock 3-coil Ø1.0 torsion spring drops in
  instead of the hand-wound 2-coil one at 0.60 Rm (force less sensitive to the leg angle: ±47 % → ±32 % for ±5°).
  Find a real stock spring from his sources first; apply only if one exists and the foot force holds a heavy bolt
  muzzle-down. You're already editing this pivot.
- **Shopping list, sear plates (coordinator 12-14):** Gabriel mills the sear from his own steel plate (DESIGN_LOCK
  materials). Remove any sear quote order or purchase line, and add a no-cost line: "Sear plates: from your own steel
  plate, 28-45 HRC (scratch test against 8.8 / 10.9 / 12.9 bolts)".

## Added 12-14 17:30 from the queue review (docs/reviews/QUEUE_REVIEW_2026-12-14.md, model output, checked by the coordinator)
- **I5, the 6 x 26 half is dropped:** the cam axles are NRB 6 x 25 needle rollers (Gabriel 12-14), so nothing is
  ground and the LimbClamp blind bore is not deepened here. BOW-CAD owns that bore (corner radius and solve). Keep the
  2 x 25 half of I5. HW-LIST4 fixes the list's P17 line.
