# TENS-TOPO: the cable bar drawn from Fusion's shape B; its arm tips are being optimised again, with no round end given

## Result (session 3, 2027-01-01)
Status: continue, waiting for Fusion's tip shapes (the coordinator runs them). His CAD and the twin are unchanged.
- **Gabriel, in order today:** ends not round; of three drawn ends, B (cut corners) is "the least bad"; then: optimise the tips again, "not taking the front cylinder for granted". The drawing of B stopped there.
- **Bodies and loads for that are ready:** `docs/tens_topo/tip/` (README, `setup.json`, six STEP files). Kept at the tip: only an open sleeve, 1.8 mm of wall round the knob's hole. The knob's push is given as it is: pull on the hole's front wall, foot down in front, screw up.
- They tell the truth on "tie": highest slices 270, 258, 213 MPa against 275, 258, 210 in the whole contact model (simulated, one density).
- **Our own coarse run** (`tipopt.py`, `tip/density.png`; simulated, shape only, no stress read): from 2.8 to 4 cm3 the tip is widest 5 to 10 mm behind the knob, narrows past it and ends blunt, 10 to 13 mm in front. Cut from above (4 and 6 cm3) it also opens a slot behind the hole, two legs. Only the fullest free one (6 cm3, as much metal as "tie" has there) turns into a nearly round cup, 16 mm in front. Not fully settled after 36 rounds.
- The whole-bar figures below still stand: "tie" 64.3 g, u 0.85 (0.84 on the finer mesh), today 78.8 g, u 0.92. No not-round end has had its long solves.
- Auditor first: `tip.py` `loads()` (the force pair), and the 0.85 without margin.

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

## The three not-round ends (ringing, one density, highest u anywhere away from the knob; spot: low rear edge of the arm's root, near (-218.5, 13.1, 17.5))
| End | g | u as solved | u, frequencies +-3 % |
|---|---|---|---|
| A, drop | 63.5 | 0.85 | 0.91 |
| B, cut corners | 61.8 | 0.88 | 0.89 |
| C, swept forward | 63.7 | 0.89 | 0.93 |
| B, tie 3.2 wide, rear edge 13 from the knob's axis | 64.6 | 0.84 | 0.85 |
| A, the same | 66.9 | 0.83 | 0.88 |
| C, rear edge 13, tie 3.8 | 67.6 | 0.94 | 0.90 |

Gaps as on "tie", every face reached from above and below (`fit.json`, `mill.json`, the first three rows). On A, B, C the knob's foot is fully supported. Moving the rear edge out helps A and B, not C. `judge.json` ring: `drop`, `facet`, `horn`, `facet_t13`, `drop_r3`, `horn_t13`.

## Decisions
- 2027-01-01 Decided (Gabriel, through the coordinator): outcome 02 with the thin tie and a smooth root; looks before weight. The 65 g bar without tie (`slim`) is dropped on looks and kept as fallback.
- 2027-01-01 Decided: two versions handed in; he asked for slim arms, and the one that holds 0.85 has visibly fuller ones. Coordinator shows both.
- 2027-01-01 Decided: Fusion was driven by the coordinator by screen; its cost window said 11 cloud credits, "Required: -. Available: unlimited". Settings in `fusion/settings.json`.
- 2027-01-01 Decided: the tie 4.5 to 4.95 mm tall, 2.5 mm wide: thin from above; 3.5 tall gave 0.94 to 0.96 on the fuller arms.
- 2027-01-01 Decided: his mount, side screw, top face, knob seats and the two nose holes unchanged. Visible edges that changed: arms, tie, window and nose get 1.0 mm breaks outside and 0.6 in the window; lower edge 1.05 x 0.73 as his.
- 2027-01-01 Noted: `slim` was begun from a shape search of our own while Fusion was still computing; the two versions of B were not.
- 2027-01-01 Decided (Gabriel, relayed by the coordinator): "Both tensioner option look pretty much the same to me, but I don't like the perfect roundness of the know attach point. Since the required strength isn't radially symmetrical have it done not round". Work on "open" stopped.
- 2027-01-01 Decided (Gabriel's pick through the coordinator): B, cut corners, over drop and swept; replaced within minutes by his wish for a new optimisation of the tips.
- 2027-01-01 Decided: tip study held 25 mm behind the knob, not 28: further back the slice runs into the thin bridge.
- 2027-01-01 Decided: the knob's tipping goes in as a force pair (foot, screw), not a moment: that is what the contact solve shows, and it loads the metal in front.

## Next steps
1. Fusion's tip shapes from the coordinator (least mass at factor 1.37, free and 3-axis, and a stiffer one). If Fusion is out of reach, `tipopt.py` is the fallback.
2. Draw the tip after them on "tie"'s arm in `tie.py`: `pointed()` takes the end by its corners (`ENDS`), `step()` makes the rise behind the knob straight. The coordinator's list for a good line (spec, "Gabriel's pick of the ends"): no waist, even rim on the two long sides, broad bevels that run on, a trapezoid window, underside in one line. `blade` and `chisel` in `ENDS` are outlines only: their edge break fails in the modeller (`tie.py` `body`, the lower edge).
3. Use the wider rear edge (t1 13, tie 3.2): u 0.84 on B, 0.85 with +-3 %.
4. Picture and STEP to the coordinator before long solves. Then ring, shot and contact at two densities, `fit`, `mill`, the final picture (acceptance: today, optimised, machinable).
5. Ringing needs `scratch/settle` (shot_swing, shot_ring), copied from `C:/PX2work/wt2/w5/scratch/settle`. Solves side by side: give each its own `judge.OUT`, they all write `judge.json`.
