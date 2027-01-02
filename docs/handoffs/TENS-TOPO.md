# TENS-TOPO: the bar he chose, ready for his CAD; no yield, one hidden line at 0.91 that he accepted

## Result (session 12, 2027-01-02)
Status: ready. Gabriel, 2027-01-02 08:10: "Yes, keep this shape". His CAD and the twin are unchanged here; the CAD edit is TENS-BAR-CAD. Everything is simulated on assumed loads, nothing tested.
- **Shape:** `docs/tens_topo/result/Tensioner_final.step` (his part's frame), `final_frame_B.step`. One closed valid solid, 18 354 mm3, 51.6 g (today 78.8), 14.99 tall, two set-ups.
- **Over the 0.85 target, accepted:** upper edge of the knob's hole, 5050 N dry fire: 403 / 416 / 417 MPa on three meshes, u 0.91 of yield (460). At the cable band's top, 5350 N, about 0.96 by scaling, not solved. He was told 91 and 96 %.
- **Not in his question:** corner at the mount, ringing, 0.831 / 0.861 on two meshes (3.6 % apart): at the target, the finer one just over. Frequencies 3 % off: 0.90. Today's bar there: 0.92 and 1.02.
- **30 shots: 0.48 / 0.49.** Screw 531 of 940 MPa.
- **Honest comparison:** a third lighter and better at the corner, but worse at the knob's hole than today (417 against 259 MPa). The gain is looks and mass, not strength.
- **This session, no new solve:** the STEP's "odd volume" is only OpenCASCADE's quick reading (18 878 / 18 658); with a tolerance it gives 18 354 in both frames, like the mesh. The three-shapes picture had its footnote cut off: redrawn, and 91 % now red like today's 92 %.
- Auditor first: the `tip` model against KNOB-B-MESH on today's bar.

## Numbers
| Quantity | Final | Approved (`bridge`) | Today | Limit | Source in `docs/tens_topo/` |
|---|---|---|---|---|---|
| Hole's upper edge, worst flank, 0.3 / 0.15 / 0.075 mm, MPa | 403 / 416 / 417 | 445 / 440 / 461 | 259 | 391 target, 460 yield | `judge.json` tip |
| Same, 0.065 mm into the metal, MPa | 370 / 379 / 377 | 429 / 422 / 442 | 259 | same | fields of those solves |
| Same, 0.41 mm into the metal, MPa | 298 | 388 | 251 | same | same |
| Ringing on top of it at the hole | x 1.01 | x 1.01 | x 0.99 | | `judge.json` ring, glued knob |
| Corner's lower edge, ringing, coarse / fine, u | 0.831 / 0.861 | 0.844 / 0.849 | 0.924 | 0.85 | `judge.json` ring |
| Same, frequencies 3 % off, u | 0.890 / 0.901 | 0.895 / 0.896 | 1.024 | 1 | same |
| Corner's top, u | 0.787 / 0.817 | 0.840 / 0.799 | 0.752 | 0.85 | same |
| Middle and bridge, u | 0.710 / 0.713 | 0.722 / 0.706 | 0.710 | 0.85 | same |
| 30 shots, worst of the bar, u; 3 % off | 0.48 / 0.49; 0.55 / 0.57 | 0.48 / 0.48; 0.56 / 0.65 | 0.66; 0.71 | 0.85 | `judge.json` shot |
| Contact, corner's top, MPa | not solved again, arms the same | 358 / 347 | 322 | 391 | `judge.json` contact |
| Mass, g (computed) | 51.6 | 51.6 | 78.8 | none | STEP's mesh |
| Hidden from both sides, mm2 / thinnest, mm (computed) | 0 / 2.25 | 0 / 2.25 | - / 5.1 | 0 / 2 | `mill.json` |
| Room, mm: outer plates, middle plates, M3x8, sear, cable | as approved | 0.31, 0.27, 0.42, 0.78, 0.53 | 0.29, 0.23, 1.52, 0.60, 0.53 | 0.3 | `whole/gaps.json` |

The runs at 0.15 and 0.075 refine one flank and are read only there: single contact nodes on the coarse flank are noisy (up to 476 on the approved bar). The ringing model glues the knob on: its peak at the glue (0.92 / 0.98) is not counted, as before. Fusion's own shape (`outcome_02`): 40 g, at least 826 MPa, 1.8 times yield, linear; the "about 3 times" on the older card was read at the held face's edge. How: last section of `docs/tens_topo/whole/README.md`.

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
- 2027-01-02 Decided: the hole's edge is judged on the whole tip with the real pull (`judge tip`), three meshes; neither the whole solve (its figure climbs, 370 / 390 / 415) nor KNOB-B-MESH's small cut-out (365 to 456 by the driver's mesh) can settle it.
- 2027-01-02 Decided: cure is a flare of both knob holes, R6 over the top 2.5 mm, cut into the approved solid. Tried and dropped: R1.5 round (415 / 432 / 450, still climbing), hollows filled (436), tip 0.5 wider a side (431), 2.0 wider (398, and the corner rings at 0.96).
- 2027-01-02 Decided: the STEP is the master, not the recipe: drawn again today the arms come out up to 0.17 mm different, cause not found.
- 2027-01-02 Decided (Gabriel, 08:10, "Yes, keep this shape"): the hidden line at 0.91 (0.96 at the band's top) stays, for this shape only. The 0.85 target itself is not changed.

## Next steps
None here. For the coordinator, before TENS-BAR-CAD starts:
1. Its gate asks for every row at 0.85 or under. His yes covers the hole's edge; the corner's 0.861 (finer mesh) and 0.90 (3 % off) were not in the question.
2. It names `TENS-TOPO_bridge.png` as the approved look: `final` is that solid with both knob holes flared, hidden under the knobs, the rest within 0.01 mm.
3. Compare SolidWorks' volume with 18 354 mm3, at its high accuracy setting. Not opened in SolidWorks yet.
4. Flare: ball end mill, by height steps, in the top set-up.
