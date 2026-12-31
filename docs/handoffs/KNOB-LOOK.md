# KNOB-LOOK: two clean cable-knob shapes hold a dry fire; A in one piece, B with a hidden screw

## Result (session 1, 2026-12-31)
Status: ready. The coordinator asks Gabriel; picture `docs/cards/KNOB-LOOK_shapes.png`. No CAD file changed.
- **A, his idea, posts in one piece with the bar: holds, u 0.84** at 5050 N (groove 381 / 385 MPa on two meshes). Needs a slightly bigger post, groove floor D16.6 instead of 15.0 (that one reads u 0.91).
- **B, separate knob with a spigot, M6 countersunk screw from below: holds, u 0.79** (hole's edge), knob 0.71, screw 0.68 in class 10.9.
- Both: 4.5 mm above the arm (today 12), nothing below it (today 10), whole height 14.5, about 60 g lighter.
- **A post flush with the plate (14.0 high) fails**, 554 to 605 MPa: the rim over the cable gets too thin. Sinking the cable into the arm loads the known weak rear edge more. Both dropped.
- **The low rear edge is not worse:** dry fire with ringing u 0.97 / 0.98 (A), 0.88 (B), today's bar 1.00 in the same runs (0.97 on record). Read A and B alike: 2 % of frequency makes that difference.

**Recommendation:** B. From above and from the side it looks the same as A, and the knob can still be swapped when the cables stretch.
A if he wants no screw at all: nothing to buy, fewer parts, but a stretched cable means a new cable and a groove cut too deep can cost the bar.
Either one takes away everything he disliked; the choice is his.

Auditor first: the way the cable presses the groove (Decisions 2); B's hole edge, a contact edge that is not converged at its one highest node.

## Numbers
Simulated on assumed loads, half bar with mirror plane, coarse / fine mesh. Limits: 7075 460 MPa, screw 10.9 940 MPa, target u 0.85. Folder `docs/dryfire/knob_look/`.

| 5050 N | A | B | Source |
|---|---|---|---|
| Nodes | 70 000 / 137 000 | 60 000 / 113 000 | `results.json` |
| Post's groove, or knob | 381 / 385 MPa, **u 0.84** | 297 / 326, u 0.71 | A166, B5 |
| Arm round it | 263 / 279, u 0.61 | 279 / 365, **u 0.79**; element average 256 / 269 | `edges.json` |
| Bar, rear corner's top | 322 / 326, u 0.71 | 322 / 326, u 0.71 | `results.json` |
| Screw | none | 510 / 638, u 0.68; element average 444 / 444 | `edges.json` |
| Screw's pull, clamped / in a dry fire | none | 4.29 / 4.24 to 4.35 kN: a dry fire barely changes it (loosening over shots not solved) | B5_clamp |
| Same at 5350 N, top of the band | u 0.88, one density | not solved; scaled u 0.84 | A166_5350 |

On B's coarse mesh one node at the front end of the arm's edge break reads 374; meshed at 0.3 mm it is under 285.

| Low rear edge, u | Today (control) | A, coarse / fine | B, one density |
|---|---|---|---|
| Dry fire, 2 % damping | 1.00 | 0.97 / 0.98 | 0.88 |
| 5 % | 0.95 | 0.85 / 0.86 | 0.85 |
| 2 %, cable 0.5 deg down | 1.13 | 0.99 / 0.99 | 0.84 |
| Normal shot at 1520 N, 2 %, of 338 MPa | 0.75 | 0.61 | 0.57 |
| Same, cable 0.5 deg down | 0.81 | 0.70 | 0.66 |

Post, knob and hole in a normal shot: u about 0.34 (scaled from 5050 N, not solved).

| | 24 December | Today | A | B |
|---|---|---|---|---|
| Above / below the arm, mm | 4.5 / 7.9 | 12 / 10 | 4.5 / 0 | 4.5 / 0 |
| Whole bar with what holds the cables, g | 79 | 154 | 91 | 94 |
| Set-ups | bar 2, knob 2 each | same | bar 2 | bar 2, knob 2 each |
| To buy | - | 2 shoulder screws, washers, nuts | nothing | 2 screws M6 x 12, ISO 10642, 10.9 or 12.9 |

**Cutting:** his T-cutter goes once round either post: shaft 0.15 clear of the rim, head 0.5 above the arm, 2.3 from the plate at the largest post. Computed, no toolpath made.
**Cable's length:** cables first, then the groove to the cable, floor D16.6 to 19.0 for 0 to 2.8 mm (computed, cord radii assumed). A's posts are cut last, from a D22 stub.

## Decisions
1. 2026-12-31 Decided: groove floor from D16.6 up; alternative D15.0; why: u 0.91 to 0.84 for no cost, as no cable is made yet.
2. 2026-12-31 Decided: A judged with the cable pressing the whole groove, the harsher way; pressed as in the solves of today's knob it reads u 0.63 (D16.6) and 0.69 (D15.0).
3. 2026-12-31 Decided: cable stays at z 21; alternatives 20.5 and 20.0; why: static stress at the low rear edge 266 -> 337 -> 415 MPa.
4. 2026-12-31 Decided: B's screw from below, 3 mm free under its thread; alternatives thread right at the arm (seat 511 to 856 MPa); screw from above (its head thins the knob's rim, what bent before 25 December).
5. 2026-12-31 Decided: no C; a dowel with a plain knob needs a screw as well.
6. 2026-12-31 Decided: dry fires and shots run again here, their histories were not on this PC: cable peaks within 0.6 % of the record, all 30; run 01 stops at 17 ms, so 29 of 30, the same for all shapes.

## If one is chosen
- **CAD, A:** `Tensioner`: hole and its edge breaks out, post in. `CableKnob`, screw, washer, nut out of the assemblies, both hands.
- **CAD, B:** `Tensioner`: D13 hole 6 deep, D6.4 through, 90 degree seat below. New `CableKnob` with spigot, sizes 16.6 to 19.0. M6 x 12 screw in; shoulder screw, washer, nut out.
- **String sheet, both:** each cable 1.8 mm longer on the same D15 pin, eye closed at 23.5 (22 now), served length at the knob about 82 (76 now), new table of sizes.
- **Order list:** line K17 and its washers and nuts out; for B two M6 x 12 in, tightened to about 5 N·m with a drop of threadlocker (4.29 kN is the clamp solved; 5 N·m gives 3.5 to 5.2 kN, K 0.16 to 0.24 assumed).
- Then the twin's mesh and Effort rows at the next CAD resync.

Not solved: B at 5350 N, B's spread of clamp and fit, B's ringing on a second mesh, room over the firing cycle (largest knob D22 against D20.4 before: 13.1 less 0.8 = about 12.3 mm to the nearest part, by subtraction).
Spec said today's groove is 4.0 wide; his CAD has 3.0, which the T-cutter makes in one pass.

## Next steps
None.
