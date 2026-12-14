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
