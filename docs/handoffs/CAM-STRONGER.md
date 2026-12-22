# CAM-STRONGER: @@TITLE@@

## Result (session 1, 2026-12-22)
@@RESULT@@

## The shape (trial s7, on a copy; part frame, mm, +z = string side)
Three additions; the outline, both tracks, bore, posts and floor-end ramp are untouched.
1. **Neck pad, cable side.** The plate between the hub and the cable-hook boss is 0.6 mm thicker: its face goes from z 0 to
   z -0.6, flush with the upper wall of the cable grooves. It doubles the 0.6 mm raised floor at the window edges and swallows
   the 0.6 mm steps at the hook boss's foot and the hub. It runs out over R3 arcs on its three open sides.
2. **Post foot, string side.** R4 + R0.2 blend in place of the R0.5 round, same 0.5 mm height (the hub blend's profile).
3. **Pocket's lower end, string side.** The floor goes from z 0.1 to z 0.6 for y <= -6. Today the plate is only 0.1 mm thick
   at its edge there (5.8, -9.9).

## Numbers
u = shot stress x 0.9606 (Ts 1348.7 N, today's 190 gr shot) / 338 MPa; on BOLT-190's Ts (1404.3 N) read 4.1 % more.
Dry = Tp 1470 / Ts 3005 N against 460 MPa, linear. "mid" = 0.06 mm, "fine" = 0.03 mm at the peaks. All simulated.

@@TABLE@@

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

## Trials (0.2 mm screen, shot, u at 190 gr; the screen reads small rounds low, compare columns only)
@@TRIALS@@

## Tools: not harder to machine
| New face | Tool, set-up |
|---|---|
| Pad face z -0.6 | flat end mill, cable side up: today's pocket stopped 0.6 mm higher, so less is removed |
| Three R3 run-outs | ball end mill, same set-up (any ball up to R3) |
| R1 round on the pad's edge at the big window | as today's window edges |
| Post blend R4 + R0.2 | the r0.2 tool's corner round the post, then a small ball in 3D, string side up: the hub blend's method |
| Pocket lower end z 0.6 + R3 run-out | flat end mill at the track floor's height, then a ball, string side up |

Cut the pad before the cable grooves: the T-cutter's flat then trims the groove walls flush. **Do not stop the pad short of
z -0.6:** at z -0.5 a 0.1 mm sharp step is left at the hub and the screen reads u 0.82 there (s4). No knife edge on the new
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
- 12-22 Decided: post blend instead of filling the whole string-side floor to z 0.6 (s3). s3 is simpler to mill and lower at the
  post (u 0.59, mid mesh), but it brings a flat edge 0.08 mm under the string's fixed leg; the blend keeps 0.51 mm. It stays an option.
- 12-22 Decided: pad runs out before the deep part of the plate (s7, not s6): ending against it made a sharp inside corner,
  490 MPa on s5's fine mesh at (1.63, 11.27).
- 12-22 Decided: groove-floor strip left out of the maxima. It is a 0.02 mm flat between the two R1.49 rounds; one sliver
  node read 511 MPa beside 120 and 213 MPa 0.01 mm away. CAM-H1-OVAL converged 147 MPa on that floor.
- 12-22 Decided: no `data/fe_fields` entry: a study on a copy.

## Files
`docs/cam_stronger/`: `shapes.py` (trials), `run_fe.py`, `fe_results.json` (cache keys), `clear.py`, `energy.py`, `envelope.py`,
`knife.py`, `card.py`. Shape: `docs/fe/inputs/LeftCam_STRONGER_s7.brep`. Picture: `docs/cards/CAM-STRONGER.png`.
