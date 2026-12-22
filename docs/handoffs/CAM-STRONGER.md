# CAM-STRONGER: a thicker cam shape is ready on a copy; its strength is not proved at two densities yet

## Result (session 1, 2026-12-22)
Status: continue. Decided: shape s7, 0.6 mm more plate on the cable side of the neck, a bigger blend at the string post's foot,
and the thin lower end of the string-side pocket filled. On an OpenCASCADE copy; his CAD is untouched (both SHA-256 re-read, unchanged).

- **Shot, corrected load, simulated, one density:** highest u falls from 0.975 (window edge, 343 MPa) to **0.780** (string-post
  foot, 274 MPa). Every spot over 0.80 today ends under the 0.85 target. The cam margin goes from 1.03 to 1.28, just short of
  the 1.3 he wants kept (u 0.77).
- **Not done:** the second density for the shot, and the dry fire of both cams with the corrected load. Acceptance is not met yet.
- **A sixth hot spot** turned up: the pocket's lower end, where the plate is only 0.1 mm thick, u 0.888 today.
- **Load error found:** the hook's cable load carried a false tilt moment that changed with the mesh (340 N mm on a good one, 4800
  on a bad one). It made today's hook foot read 154 MPa instead of 332. Earlier solves here are superseded by `run_fe_bal.py`.
  The CAM-FLOOR and CAM-H1-OVAL decks checked have a sound hook load (under 20 N mm).
- String clearance is unchanged (1.03 mm); bolt energy 12.65 -> 12.64 J, floor check 11.43 J (> 11).
- Not built in SolidWorks: Winder's bridge did not answer. The edit steps are below.

## The shape (trial s7, on a copy; part frame, mm, +z = string side)
Three additions; the outline, both tracks, bore, posts and floor-end ramp are untouched.
1. **Neck pad, cable side.** The plate between the hub and the cable-hook boss is 0.6 mm thicker: its face goes from z 0 to
   z -0.6, flush with the upper wall of the cable grooves. It thickens the raised floor at the window edges by 0.6 mm and swallows
   the 0.6 mm steps at the hook boss's foot and the hub. It runs out over R3 arcs on its three open sides.
2. **Post foot, string side.** R4 + R0.2 blend in place of the R0.5 round, same 0.5 mm height (the hub blend's profile).
3. **Pocket's lower end, string side.** The floor goes from z 0.1 to z 0.6 for y <= -6. Today the plate is only 0.1 mm thick
   at its edge there (5.8, -9.9).

## Numbers
u = shot stress x 0.9606 (Ts 1348.7 N, today's 190 gr shot) / 338 MPa; on BOLT-190's Ts (1404.3 N) read 4.1 % more.
Dry = Tp 1470 / Ts 3005 N against 460 MPa, linear. All simulated.

| Spot (corrected load, 0.06 mm at the peaks, one density) | Today | s7 | Target | Label |
|---|---|---|---|---|
| Window edge | 343 MPa / 0.975 | 220 MPa / 0.626 | 0.85 | simulated, one density |
| Raised floor round | 334 MPa / 0.950 | 224 MPa / 0.638 | 0.85 | simulated, one density |
| Raised floor end | 306 MPa / 0.869 | 244 MPa / 0.695 | 0.85 | simulated, one density |
| Under the window | 327 MPa / 0.930 | 207 MPa / 0.589 | 0.85 | simulated, one density |
| Hook boss foot | 332 MPa / 0.943 | 174 MPa / 0.496 | 0.85 | simulated, one density |
| Hub step | 327 MPa / 0.930 | 261 MPa / 0.741 | 0.85 | simulated, one density |
| String-post foot | 316 MPa / 0.898 | 274 MPa / 0.780 | 0.85 | simulated, one density |
| String-post groove | 164 MPa / 0.466 | 173 MPa / 0.492 | 0.85 | simulated, one density |
| Cable grooves | 217 MPa / 0.617 | 237 MPa / 0.674 | 0.85 | simulated, one density |
| Pocket's lower end | 313 MPa / 0.888 | 187 MPa / 0.530 | 0.85 | simulated, one density |
| Highest anywhere | 343 MPa / 0.975 | 274 MPa / 0.780 | 0.85 | simulated, one density |

Hook load's false moment (should be 0): 26 N mm today, 12 on s7. All values, keys: `fe_balanced.json`.


| Other quantity | Today | s7 | Limit | Label, file |
|---|---|---|---|---|
| String to the raised floor's rounds | 1.032 (1.074 in the CAD) | the same: no metal added above z 0.6 | 1.0 guideline | simulated poses, `clear_fe1212_*.json` |
| Cable lying in its groove to the pad | 0.24 to the groove wall | 0.24, same plane | 0.2 | geometry: 2.1 - 0.6 - 1.261 |
| Free cable, closest to the new metal | - | 0.92 (string-side fill, latch) ; pad 8.8 | 0.2 | simulated poses, `clear_s7.json` |
| String's fixed leg by the post, to the blend below | 0.58 to the floor | 0.51 | 0.2 | CAD strings in the Load pose, 12-07 export |
| Other parts in the swept bands | none | none (strings only) | - | geometry, `envelope.json` |
| Cam mass, inertia about the axle | 17.54 g, 6569 g.mm2 | 17.73 g (+0.20), 6615 (+0.7 %) | - | from the solids, `energy.json` |
| Bolt energy, 190 gr (shot_dynamics) | 12.65 J | 12.64 J | > 11 J | simulated, `energy.json` |
| Energy floor check (0.74 x stored) | 11.43 J | 11.43 J | > 11 J | simulated, same file |

## Trials (0.2 mm screens, load not corrected: a guide to the choice of shape, not results)
s1 pad only; s2 pad + post round; s3 pad + string-side floor filled flat to z 0.6; s4 pad stopped at z -0.5; s5 pad + post
blend + low end; s6, s7 = s5 with other pad run-outs. Values in `fe_results.json`: none of its u may be quoted
(moment errors in `load_check.json`).

## Tools: not harder to machine
| New face | Tool, set-up |
|---|---|
| Pad face z -0.6 | flat end mill, cable side up: today's pocket stopped 0.6 mm higher, so less is removed |
| Three R3 run-outs | ball end mill, same set-up (any ball up to R3) |
| R1 round on the pad's edge at the big window | as today's window edges |
| Post blend R4 + R0.2 | the r0.2 tool's corner round the post, then a small ball in 3D, string side up: the hub blend's method |
| Pocket lower end z 0.6 + R3 run-out | flat end mill at the track floor's height, then a ball, string side up |

Cut the pad before the cable grooves: the T-cutter's flat then trims the groove walls flush. **Do not stop the pad short of
z -0.6:** at z -0.5 a 0.1 mm sharp step is left at the hub (s4; its screen, load not corrected, read the hub worst). No knife edge on the new
metal: smallest material angle 74 deg (`knife.json`).

## Edit steps for the CAD task (LeftCam, then MirrorLeftCam)
Add at the end of the tree, check **Fillet4 keeps 14 edges** after each. Volumes start from his 6240.45 mm3 (+-0.05).
1. `Sketch_NeckPad` on Top Plane. Outline: window side, line (1.915, 11.302) - (1.735, 11.444), arc R0.75 centre (2.118, 12.088)
   to (1.655, 11.499), line to (0.434, 12.458), arc R4.5 centre (3.214, 15.997) to (-1.284, 16.138), line to (-1.263, 16.798),
   arc R0.75 centre (-0.513, 16.775) to (-1.211, 17.050), line to (-0.687, 18.362) (all converted from the plate); inside the
   hook boss (any path at less than 7.9 from its centre) to its left side; y 24.0 line to x -17.297; down to (-17.297, 11.533);
   big-window wall to (-13.290, 6.257), arc R2.5 centre (-15.281, 4.744) to (-12.966, 3.803); y 3.803 line to the hub;
   inside the hub (any path at r < 10.9) back to the start. `Boss_NeckPad_z06`: 0.6 mm toward -z, merge.
2. `Boss_NeckPad_Edge`: a 1.2 mm wide strip along the big-window wall of that outline, z 0 to +1.0, merge (fills the old R1
   edge round under the pad; keep it left of x -5, clear of the string side).
3. Three run-out cuts from side sketches, removing the pad below an arc R3 tangent to z 0:
   toward -x: from (x -17.297, z 0), centre (-17.297, -3), to (-15.5, -0.6); toward -y: from (y 3.803, z 0), centre (3.803, -3),
   to (5.6, -0.6); toward +x: from (x 0.4, z -0.6) to (2.197, 0), centre (2.197, -3). Cut only the pad (z -0.6 to 0), not the
   hub or the hook boss. Volume **6302.41 mm3**.
4. R1 round on the pad's new edge along the big window: about 6300.4 mm3 (estimate; this round was not in the FE).
5. `Sketch_PostBlend`, half-plane through the string post's axis (12.5805, 8.5594), r from that axis: line z 0.1 to r 5.679; arc
   R4 centre (5.679, 4.1) to (4.122, 0.416); arc R0.2 centre (4.2, 0.6) to (4.0, 0.6); close inside the post. Revolve 360 deg,
   merge, then cut away what stands outside the plate's outline (converted). **+1.57 mm3**.
6. `Sketch_PocketEnd` on the z 0.1 floor: that floor's outline for y <= -4.342. Boss 0.5 mm to z 0.6, then cut an arc R3
   tangent to z 0.1 at y -4.342, centre (y -4.342, z 3.1), to (y -6.0, z 0.6). **+6.51 mm3**.
7. Check: one body, no error, about **6308.5 mm3** with step 4's round (6310.55 without), 17.73 g, tracks and Fillet4 unchanged. Export the STEP and
   compare it with `docs/fe/inputs/LeftCam_STRONGER_s7.brep`. Rebuild MirrorLeftCam (MirrorStock, it follows); same volume - 0.007.
The old hub blend, ledge fill and their rounds are now inside the pad. They can stay. Suppressing them is optional tidying.

## Decisions
- 12-22 Decided: the copy is an OpenCASCADE one, not a SolidWorks one. Winder's SolidWorks bridge did not answer from 11:13 on
  and the local SolidWorks is off limits for this task. Base: the STEP that GAB-CAM-EDIT matched to his saved cam face for face.
  **The features have not been built in SolidWorks yet**; the CAD task's step 7 is the check.
- 12-22 Decided: thicken downward (cable side), not the raised floor upward. Above z 0.6 is the string's corridor and the
  T-cutter's way in; below z 0 there was 0.6 mm unused.
- 12-22 Decided: post blend instead of filling the whole string-side floor to z 0.6 (s3). s3 is simpler to mill, but it brings a flat edge 0.08 mm under the string's fixed leg; the blend keeps 0.51 mm. It stays an option.
- 12-22 Decided: pad runs out before the deep part of the plate (s7, not s6): ending against it made a sharp inside corner,
  a peak on s5's fine mesh at (1.63, 11.27) (490 MPa, load not corrected).
- 12-22 Decided: groove-floor strip left out of the maxima. It is a 0.02 mm flat between the two R1.49 rounds; one sliver
  node read 511 MPa beside 120 and 213 MPa 0.01 mm away. CAM-H1-OVAL converged 147 MPa on that floor.
- 12-22 Decided: no `data/fe_fields` entry: a study on a copy.

- 12-22 Decided: `run_fe.py`'s results are not used. The hook's cable load carried a false tilt moment of 340 to 4800 N mm
  depending on the mesh. `run_fe_bal.py` splits it equally over the groove's two halves, meshes the groove at 0.3 mm and
  refuses to solve a deck over 350 N mm. The other cords' smaller errors (under 600 N mm) are the same on both shapes.

## Next steps
1. `python docs/cam_stronger/run_fe_bal.py mid dry today,s7`: dry fire of both cams against 460 MPa. The shot solves of the same
   size took about 6 min on Winder (keys c0af20ffd3b6fbb2 today, 40d593c9bbbed792 s7; cached).
2. Second density: `... fine shot today,s7` (`check` at the end builds the deck without solving). s7's 0.03 mm deck builds in about
   4 min with a sound hook load (11 N mm) but has 374 000 nodes, over what Winder solves in memory (about 330 000): use 0.04 mm
   balls or fewer of them. Today's had not finished meshing in 5 min. Neither has been solved.
3. Add both to the table. Redraw the picture with `card.py "98 %" "78 %"` (over 3 min when the PC is busy): the committed one shows
   trial s6's outline, whose pad ends about 2 mm further right than s7's, with today's numbers written in.
4. For the last 0.01 to margin 1.3 (u 0.77), the post foot governs: try a slightly larger blend, keeping the string's fixed leg clear.
5. Build the steps above in SolidWorks on a copy when Winder's bridge answers; compare volume and STEP.

## Files
`docs/cam_stronger/`: `shapes.py` (trials), `run_fe_bal.py` -> `fe_balanced.json`, `load_check.py`, `run_fe.py` and
`fe_results.json` (uncorrected load), `clear.py`, `energy.py`, `envelope.py`,
`knife.py`, `card.py`. Shape: `docs/fe/inputs/LeftCam_STRONGER_s7.brep`. Picture: `docs/cards/CAM-STRONGER.png`.
