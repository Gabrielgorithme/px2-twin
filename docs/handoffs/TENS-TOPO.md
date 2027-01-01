# TENS-TOPO: Fusion's shape B drawn for milling, in two versions; the fuller one just meets 0.85, the slim one is at 0.95 at one spot

## Result (session 1, 2027-01-01)
Status: continue. His CAD and the twin are unchanged.
- Fusion ran at no cost; five shapes saved (`docs/tens_topo/fusion/`). Gabriel chose B (outcome 02: slim arms, thin tie), without its sharp recess. In our solver raw B reads 1380 MPa at that recess (u 3.0) and the knob sinks 0.72 mm (today 0.42).
- B drawn clean (`docs/tens_topo/tie.py`), both solids in `docs/tens_topo/result/`:
  - **open** (slim arms, open window, nearer to what he chose): 59.9 g, worst u **0.95**, misses 0.85 at one spot, the lower rear edge of the arm's root.
  - **tie** (fuller arms, small window): 64.3 g, worst u **0.85** at the same spot (0.848 and 0.840 on two meshes): no spare.
  - Today 78.8 g, u **0.92**. If the parts ring 3 % higher or lower: open 0.96, tie 0.95, today 1.02.
- So the real gain is 15 to 19 g and, for "tie", a little strength. It is no stiffer: in the contact solve the knob sinks 0.45 mm (tie) and 0.49 (open) against 0.42. Along the cable 0.13 mm against 0.12 in a dry fire: nothing for draw or cable tension.
- Two set-ups as today, 15 mm stock (14.7 mm used), every face reached, gaps within 0.01 mm of today's.
- Auditor first: the seat's edge in the ringing model (below), and the 0.85 without margin.

## Numbers
All simulated on assumed loads, nothing tested. u of 460 MPa in a dry fire, of 338 in shots.

| Quantity | today | raw B | open | tie | slim (fallback) | Limit | Source in `docs/tens_topo/` |
|---|---|---|---|---|---|---|---|
| Mass, g (computed) | 78.8 | 40 | 59.9 | 64.3 | 65.1 | none | `fit.json`, `mill.json` |
| Ringing, root's low edge, u (coarse / fine) | - / 0.92 | not run | 0.95 / 0.95 | 0.85 / 0.84 | 0.79 / 0.87, not converged | 0.85 | `judge.json` ring |
| The same, frequencies +-3 % | 1.02 | not run | 0.96 / 0.93 | 0.95 / 0.93 | 0.89 / 1.02 | 1 | same |
| Ringing, next highest spot away from the seat, u | 0.81 | not run | 0.81 | 0.80 (the tie) | 0.75 | 0.85 | same |
| 30 shots, worst of the bar, u (coarse / fine), cable 0.5 deg down; worst with frequencies +-3 % | 0.66; 0.71 | not run | 0.73 / 0.69; 0.73 | 0.61 / 0.62; 0.63 | 0.70 / 0.79; 0.83 | 0.85 | `judge.json` shot |
| Contact solve, corner top, MPa | 322 | not run | 368 (u 0.80), one density | 351 (u 0.76), one density | 349 / 351 at the arm | 391 | `judge.json` contact |
| Contact solve, seat, element mean, MPa | 279 (one spot) | not run | 319 (u 0.69) | 297 (u 0.65) | 264 / 275 | 391 | same |
| Sink at the knob, 5050 N, plain pull, mm | 0.41 | 0.72 | 0.47 | 0.42 | 0.45 | none | `judge.json` plain, `fusion/judge.json` |
| The same, arm swinging down, mm | 0.53 | 1.04 | 0.63 | 0.56 | 0.57 | none | same |
| Thinnest metal, mm | 5.1 | about 1.7 (tie) | tie 2.5 x 4.95 | tie 2.5 x 4.5 | 5.1 | 2 | `mill.json`, `tie.py` |
| The tie's push, kN, and when it would buckle | - | - | not read | 1.7; 3.6 times that (hinged ends, 26 mm) | - | 1 | by hand from the plain solve |
| Smallest hollow corner, mm | - | - | 1.2 under the tie, 2.2 in the window | 1.5, 1.6 | 2.5 | 1.1 | `tie.py` |

- **The seat's edge in the ringing model.** The knob is glued on there, so z 19 is the glue's edge: 0.81 and 0.89 on two meshes of "tie", 0.91 and 0.84 on "open", 1.19 with a finer patch. It does not settle and is not counted; the contact solve judges the seat. Today's bar reads 0.69 there on the same model, so the new seats do carry more.
- **Room at the recess.** The side handle's nose ends at x -224.4 from y 12.5 outwards, 3 to 4 mm behind the arm's edge. His round R8 by the side screw stays, then opens to R11 with no corner. R14 to R17 takes metal from the root: u 1.04.
- **Underside there** cannot go lower than z 17.9 before y 12.5: an outer body plate lies 0.28 mm below (today 0.29). The arms rise 0.7 mm outside the bolt holder's foot instead.
- **Milling the tie** (advice, not tested): top side first, window and tie walls cut while solid stock is below; then the underside, the cut under the tie last, in thin passes, with a 0.7 mm pad under the tie's top. The window needs a 4 mm cutter on "open", 3 mm on "tie".

## Decisions
- 2027-01-01 Decided (Gabriel, through the coordinator): outcome 02 with the thin tie and a smooth root; looks before weight. The 65 g bar without tie (`slim`) is dropped on looks and kept as fallback.
- 2027-01-01 Decided: two versions handed in; he asked for slim arms, and the one that holds 0.85 has visibly fuller ones. Coordinator shows both.
- 2027-01-01 Decided: Fusion was driven by the coordinator by screen; its cost window said 11 cloud credits, "Required: -. Available: unlimited". Settings in `fusion/settings.json`.
- 2027-01-01 Decided: the tie 4.5 to 4.95 mm tall, 2.5 mm wide: thin from above; 3.5 tall gave 0.94 to 0.96 on the fuller arms.
- 2027-01-01 Decided: his mount, side screw, top face, knob seats and the two nose holes unchanged. Visible edges that changed: arms, tie, window and nose get 1.0 mm breaks outside and 0.6 in the window; lower edge 1.05 x 0.73 as his.
- 2027-01-01 Noted: `slim` was begun from a shape search of our own while Fusion was still computing; the two versions of B were not.

## Next steps
1. Bring "open" from 0.95 to 0.85 at (-218.6, 13.0, 17.5). What did not help: larger rear round, more width inside (2 to 4 %), a later ramp. What helped: taller tie, the rise. The edge break there from 0.6 to 1.05 mm moves it only between 1.03 and 0.93. Not tried: a rounded edge at that spot; 16 mm stock for a higher rise (0.9 instead of 0.7 mm gave nothing).
   `python -m docs.tens_topo.tie open`, then `judge ring|ringpost open`; about 75 s.
2. Contact at a second density for the one he picks (`judge contact open_fine`): 12 GB and 20 min on this PC, run it alone or on Winder.
3. Outcome 10 in our solver ran out of memory (stopped at 12 GB): tossed by him, not needed.
4. His choice between the two, then the final picture.
