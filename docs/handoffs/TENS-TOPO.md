# TENS-TOPO: whole bar shaped by our own optimiser on this PC; smooth solid and picture ready, its rear corner is still too weak

## Result (session 8, 2027-01-01)
Status: needs_human (his look at the shape). His CAD and the twin are unchanged. Everything simulated on assumed loads.
- **The shape:** `result/Tensioner_own.step`, one closed solid, 73.4 g (today 78.8). Broad arms, two soft ribs under each knob, one round out of the mount. Nothing forced at the tips but the open sleeve.
- **Not strong enough yet.** Corner where the arm leaves the mount (x -218, y 12, z 18): 484 / 507 MPa on two densities, today's bar 421 / 403 there, yield 460 (plain linear solve). Contact, ringing and shots were not run. Do not say "holds".
- **Little stiffer than today's:** 4 % less work of the loads (2433 against 2547), knob sinks 0.52 mm against 0.54. The optimiser's raw shape without stress term and corner round was 27 % better; the corner round, the slope beside the plates and the smoothing cost most of that.
- **Milling:** nothing hidden from above and below (0.02 mm2), thinnest 3.3 mm, tightest hollow R3.15. No CAM made.
- **Room:** outer plates 0.14 mm (today 0.29): still to be opened to 0.3. Moving parts 1.58 mm or more. Mount faces as today's.
- **Optimiser:** knob sink agrees with CalculiX within 5 %; work within 4 % on today's bar, 7 % on a new one. Two grids (0.96 and 0.56 mm): same layout, work 1785 and 1755.
- **Time:** 3.5 min a run at 0.96 mm on the processor, 3 to 6.5 min at 0.56 mm on the graphics card; about 80 min from nothing to this solid. Fusion stood at 52 % after 2 h.
- **Optimiser's:** outline, hollows, ribs, sweep. **Ours:** the room for an R7 round at the corner, no link between the hands in front, 1.25 mm edge rounds, the smoothing (half the surface within about 0.1 mm of the raw shape; a quarter of the underside's heights off by more than 0.3).

## Numbers
| Quantity | New | Today | Limit | Label | Source |
|---|---|---|---|---|---|
| Mass | 73.4 g | 78.8 g | none | computed | `whole/verify.py` |
| Corner, elements 2.0 / 1.4 mm | 484 / 507 MPa | 421 / 403 | 391 (u 0.85), yield 460 | simulated, linear, two densities | same |
| Work of the three load cases, half bar | 2433 | 2547 N mm | none | simulated | same |
| Knob sinks, ring_down | 0.518 mm | 0.541 mm | none | simulated | same |
| Same corner, first 75 g shape, no stress term, no round | 1008 MPa | | | simulated, one density | same |
| R9 round, more stress weight, 78 g | 482 MPa, and 609 at the mount's top edge | | | simulated, one density | not kept |
| 3 / 6 mm more metal under the corner | 547 / 554 MPa (513 without) | | | simulated, one density | not kept |
| Cells on the card against PARDISO, today's bar | 2517 / 2517 | | equal | simulated | `wholeopt.py weigh 12` |
| Slopes against finite differences | within 3 %, with stress within 6 % | | 1 | computed | `wholeopt.py run chk 75 12 check=1 thin=0` |

How: `docs/tens_topo/whole/README.md`, last section. What Fusion has and ours lacks: a real stress limit (ours only weighs stress against stiffness) and its own smooth bodies.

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


## Next steps
1. His look at `docs/cards/TENS-TOPO_own.png`.
2. After a yes, the corner first: 507 has to come under today's 403. Tried and not enough: larger round, more metal below, softer edge (the last gave 30 MPa). Not tried: a fuller arm between the corner and the first rib inside the optimiser (least height 7 instead of 4 within 12 mm of the corner), a higher p-norm there, a finer grid at the corner. His mount's waist behind x -222.6 is frozen in the study; freeing it is his call.
3. Underside 0.3 mm clear of the outer plates (`clear` in `smooth.py`).
4. Then `judge contact own`, `ring`, `ringpost`, `shot`, two densities where u is 0.6 or more, and the picture with mass and % of limit for today, optimised and machinable.
5. Open the STEP once in SolidWorks (not done).
