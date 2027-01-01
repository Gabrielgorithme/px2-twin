# TENS-TOPO: Fusion's tip on a smooth arm with the thin bridge back; ready for his look

## Result (session 10, 2027-01-01)
Status: needs_human (his look at the shape). His CAD and the twin are unchanged. Everything simulated on assumed loads, nothing tested.
- **The shape:** `docs/tens_topo/result/Tensioner_bridge.step` (his part's frame), `bridge_frame_B.step` for the 3D page. One closed solid, 51.6 g (today 78.8), 14.99 mm tall: no spare in 15 mm stock. SolidWorks opens it as one body, 18 350 mm3 (ours 18 376).
- **Thin bridge back** in front of the trigger: 3.0 wide, 4.5 tall, window 5.1 mm, front in line with the arms. **It works hard:** with it cut out the arm's corner goes from 416 to 634 MPa and the knob is pulled 0.45 mm instead of 0.25 (linear, one density, drawing before the last).
- **Surfaces** redrawn, judged by reflection stripes; crest, land and rib kept. Tightest hollow R1.67.
- **Corner where the arm leaves the mount, ringing: u 0.844 / 0.849 on two densities, top 0.840 / 0.799** (today 0.92). Target 0.85.
- **Wall beside the knob's hole, contact: 370 MPa, u 0.80, one density.** Target 391 (0.85 of yield). Finer mesh not finished: the drawing before read 390 / 412 (+6 %), so expect about 390: at the target, not shown to be under it.
- **30 ordinary shots: u 0.48 / 0.48.**
- **Tip wider than Fusion's** to get there: 0.8 mm in all at the hole's axis, 2.6 and 4.7 mm 2 and 4 mm in front of it. Nose no longer.
- **Softer than today:** knob sinks 0.45 mm in contact; 0.66 against 0.54 in the linear solve.
- **Room over the cycle:** outer plates 0.31 (limit 0.3), middle plates 0.27 (today 0.23), M3x8 0.42 (today 1.52), sear 0.78 (today 0.60), cable 0.53 as today. Arm's top 0.03 proud at the bolt holder's foot.
- **Milling:** nothing hidden from above and below; thinnest 2.25 mm. Two set-ups.

## Numbers
| Quantity | Final (`bridge`) coarse / fine | First drawing (`bridge_first`) coarse / fine | Today | Limit | Source in `docs/tens_topo/` |
|---|---|---|---|---|---|
| Ringing, corner's lower edge, u | 0.844 / 0.849 | 0.816 / 0.803 | 0.924 | 0.85 | `judge.json` ring |
| Ringing, corner's lower edge, u (frequencies 3 % off) | 0.895 / 0.896 | 0.877 / 0.857 | 1.024 | 1 | `judge.json` ring |
| Ringing, corner's top, u | 0.840 / 0.799 | 0.866 / 0.829 | 0.752 | 0.85 | `judge.json` ring |
| Ringing, corner's top, u (frequencies 3 % off) | 0.861 / 0.820 | 0.886 / 0.852 | 0.756 | 1 | `judge.json` ring |
| Ringing, middle and bridge, u | 0.722 / 0.706 | 0.725 / 0.713 | 0.710 | 0.85 | same |
| 30 shots, worst of the bar, u | 0.48 / 0.48 | 0.50 / 0.47 | 0.66 | 0.85 | `judge.json` shot |
| 30 shots, worst of the bar, u (frequencies 3 % off) | 0.56 / 0.65 | 0.56 / 0.52 | 0.71 | 0.85 | `judge.json` shot |
| Contact, beside the hole, highest element mean, MPa | 370 / not finished | 390 / 412 | 279 (one spot) | 391 | `judge.json` contact |
| Contact, corner's top, MPa | 358 / not finished | 388 / 378 | 322 | 391 | same |
| Mass, g (computed) | 51.6 | 51.0 | 78.8 | none | `smooth.py` |
| Hidden from both sides, mm2 / thinnest, mm (computed) | 0.0 / 2.25 | 0.0 / 2.25 | - / 5.1 | 0 / 2 | `mill.json` |

The odd volume of the last STEP was the reading program's default integration, not the file. u is of yield 460 MPa in a dry fire, of 338 in shots. The first drawing differs only in the wall beside the hole (10.6 against 11.0 mm from the axis). The ringing model glues the knob to the bar: the peak at the glue's edge moves with the mesh (0.77 to 0.97 over the trials) and is not counted; that place is judged by `contact`. How: last section of `docs/tens_topo/whole/README.md`.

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
- 2027-01-01 Decided (Gabriel, 20:09): the thin bridge comes back. 3.0 mm wide, 4.5 tall, window 5.1 for the 4 mm cutter; its front runs on from the arms' front edges.
- 2027-01-01 Decided: round at the mount R10 instead of R11, arm's top rise starts just outside the bolt holder's foot and is over in 2.8 mm: together they brought the corner to target. R12.5 and R9.3 are both worse at one of its two edges.
- 2027-01-01 Decided: underside 0.2 mm deeper at that corner; no plate stands there.
- 2027-01-01 Decided: wall beside the knob's hole at least 11.0 mm from its axis, from the axis to 7 mm in front, then straight into Fusion's slim nose. First drawn at 10.6 / 6: 390 and 412 MPa on two meshes, over 391. A full round nose needs less but is round, which he refused.
- 2027-01-01 Decided: surfaces smoothed harder except at crest, land edge and the flats: reflection stripes judged it, not the plain shading.

## Next steps
1. His look at `docs/cards/TENS-TOPO_bridge.png` and the 3D page (`result/bridge_frame_B.step`).
2. `python -m docs.tens_topo.judge contact bridge_fine`: was being solved when the session ended (`fe_cache/cfd4d955ecdfb7f6`), so it should only need reading. Over 391: `wall=11.2` in `tipsolid.py`.
3. After a yes: his CAD is a task of its own.

## Open for Gabriel
Are you okay with this Tensioner shape (the bar that holds the two cable knobs)? Picture `docs/cards/TENS-TOPO_bridge.png`.
