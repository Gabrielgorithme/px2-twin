# TENS-TOPO: Fusion's tip B with soft edges, growing out of an arm shaped by our own optimiser; shape ready for his look, strength not finished

## Result (session 9, 2027-01-01)
Status: needs_human (his look at the shape). His CAD and the twin are unchanged. Everything simulated on assumed loads.
- **The shape:** `result/Tensioner_tipb.step`, one closed solid in his part's frame, 50.2 g (today 78.8). Picture `docs/cards/TENS-TOPO_tipb.png`.
- **The tip is his:** taken from "Tip B Fusion" as it is in his CAD (`tip/cad_heights.npz`), not from the raw mesh: there the land and rib are one true flat. Top 93 %, underside 88 % within 0.3 mm of it (median 0.02). What moved: the edges he marked (rounds), and the land's upright walls now lean.
- **The arm behind it** is the optimiser's, held to run on from the tip's flanks, saddle and rib. Ours, not the optimiser's: straight rear edge, R11 round out of the mount, front edge at x -201.4, top 0.7 higher outside the bolt holder, smoothing.
- **Not strong enough yet.** Corner where the arm leaves the mount (x -217 to -220, y 11 to 14): 426 / 427 MPa below and 413 / 429 on top, on two densities, u 0.93 of yield 460, target 0.85 (today 421 / 403, same plain solve).
- **Not solved: the wall beside the knob's hole.** An earlier drawing at this width read 488 MPa in contact, over yield. The leaning land walls add metal there; how much it helps is unknown. Contact, ringing, shots: after his yes. Do not say "holds".
- **Softer than today's:** knob sinks 0.64 mm against 0.54.
- **Milling:** nothing hidden from above and below (0.00 mm2). Thinnest 1.8 mm, at the wing's rim as in Fusion's. 0.8 % of the underside has hollows under R1.5 (down to R1.0, foot of the land): too tight for his 3 mm ball.
- **Room:** bolt holder 0.00 (it sits there), outer plates 0.16 mm (today 0.29: still to be opened to 0.3), screw M3x8 0.40 (today 1.52), sear 1.45, cable 0.53 as today. Over the cycle, simulated (`whole/gaps.json`).

## Numbers
| Quantity | New | Today | Limit | Label | Source |
|---|---|---|---|---|---|
| Mass | 50.2 g | 78.8 g | none | computed | `smooth.py`, joined |
| Corner, elements 2.0 / 1.4 mm | 426 / 427 MPa | 421 / 403 | 391 (u 0.85), yield 460 | simulated, linear, two densities | `whole/verify.py` |
| Top of the same corner | 413 / 429 MPa | | 391 | same | same |
| Work of the three load cases, half bar | 3591 | 2547 N mm | none | simulated | same |
| Knob sinks, ring_down | 0.644 mm | 0.541 mm | none | simulated | same |
| `blend` (dropped on looks), same solve | 417 MPa | | | simulated, one density | same |
| Corner round 7 / 11 / 14 mm | 493 / 397 / 465 MPa | | | simulated, one density, edge 0.7 to 0.85, before the bevel | R14 runs into the handle's nose |
| Gentle ramp from the thin middle to the deep arm | 533 MPa (493 without) | | | simulated, one density | not kept |

How: `docs/tens_topo/whole/README.md`, last section. An optimiser run took 50 s (0.56 mm, graphics card).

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
- 2027-01-01 Decided: one version of B, cleaned up; arm top flat at z 23 (no 0.7 mm rise), because the sweep and its bevel stay one clean line.
- 2027-01-01 Decided: bridge's front at x -201.4 and 3.0 mm wide, so that the window is 5.1 mm wide for a 4 mm cutter.
- 2027-01-01 Decided (Gabriel): B as Fusion left it is kept, its sharp edges softened, blended into the arm; `swell` is dropped. A new study of the whole bar stays a live second route.
- 2027-01-01 Decided: the blend is drawn from functions, not repaired on B's mesh: one outline, one turned sweep, one spline underside. Patches on the mesh would keep its dents.
- 2027-01-01 Decided: arm top 0.7 mm higher outside the bolt holder (as on `tie` and B's own arm) and bridge 3.2 wide: the root came down from 0.91 to about 0.86 with them. This replaces "arm top flat at z 23".
- 2027-01-01 Decided: wings under the tip 4 to 5 mm thick instead of about 3: weight is no issue, calmer hollows.
- 2027-01-01 Decided: whole-bar study recommended as "most stiffness at 65 g", not least mass: least mass gave arms that sank 0.72 mm.
- 2027-01-01 Decided: the ring beside the knob's hole is 1.4 mm wider than B's each side (24.4 against 21.7 in all; nose 0.9 longer). Drawn 21.1 wide, the contact solve reads 488 MPa there, over the 460 yield. A lug's flanks carry the pull, the nose little, so the nose stays slim.
- 2027-01-01 Decided: stopped at root u 0.84 to 0.88. The steps left are smaller than the meshes' scatter; the rest waits for his yes on the shape.
- 2027-01-01 Decided (Gabriel): the blend is dropped; a whole new optimisation, and nothing forced at the arm tips. A wall for the hole that had been drawn into the sleeves was taken out again (`GIVEN` in `whole/build.py`).
- 2027-01-01 Decided: Fusion's factor 2.5 instead of 1.37, and a hollow at the back of the cable's room.
- 2027-01-01 Decided: a Fusion shape is redrawn as two smooth height surfaces in one faired outline, not as patches: a 3-axis shape is seen whole from above and below. Flanks steeper than 68 degrees are eased by adding metal; rims are about 2 mm high at least.
- 2027-01-01 Decided (session 7): no more work on the blend; the coordinator's note of 15:18 is older than Gabriel's no.
- 2027-01-01 Decided (Gabriel, through the coordinator): shape optimisation runs on this PC, not in Fusion; no comparison with Fusion's whole-bar shapes.
- 2027-01-01 Decided: the milling rule is built into the variables (metal or not, top, underside per column) instead of a filter: no undercut can come up, and the three fields are the surfaces `smooth.py` needs. Least height 4 mm.
- 2027-01-01 Decided: room for an R7 round where the arm leaves the mount. Left free, the arm hooked behind the handle's nose and left a notch: 1008 MPa.
- 2027-01-01 Decided: no link between the hands in front of the trigger: one came up half solid and left two pointed stubs.
- 2027-01-01 Decided: 75 g with stress weight 1 is the shape shown; 65 g and the runs without stress are not cleaned to the end (65 g before the round: 954 MPa at the corner).
- 2027-01-01 Noted: one 0.7 mm run on the processor took 4.3 GB and was started without the memory gate; stopped after a minute, `wholeopt.py` now goes through the gate by itself.
- 2027-01-01 Decided: the tip is copied from his CAD's "Tip B Fusion", not from Fusion's mesh: that is the one he saw, and its flat land and crisp ledge are what makes it look so.
- 2027-01-01 Decided: edges rounded by rolling a ball over the heights (outer 0.8 to 1.0 mm, hollows 2 to 3 mm), no averaging: what is rounder than the ball stays.
- 2027-01-01 Decided: rear edge straight from the corner to the neck, R11 there; a wider root in front (487 MPa, was 498) and a gentle ramp below did not pay and were taken out.
- 2027-01-01 Decided: the join with the mount goes through OpenCascade itself with volumes added up: gmsh's join crashed, or lost a third of the metal unnoticed.

## Next steps
0. Decided on the way: the 0.7 mm rise of the arm's top starts at y 11.3, not 10.1: it touched the bolt holder's foot by 0.04 mm. It cost 373 -> 429 MPa on top of the corner; a rise that starts behind the foot only where the foot ends would give it back.
1. His look at `docs/cards/TENS-TOPO_tipb.png`.
2. After a yes, the wall beside the hole first (`judge contact tipb`): metal where it is not seen (wing's underside beside the land, pocket floor, nose depth), widen only if nothing else works, and say how much.
3. The corner from 429 to 391: middle's underside is up to 0.6 mm higher than on `blend`; lower it there first.
4. Hollows at the land's foot to R1.5.
5. Then `judge ring`, `ringpost`, `shot`, two densities where u is 0.6 or more, and the picture with mass and % of limit for today, optimised and machinable.
6. Open the STEP once in SolidWorks (not done).
