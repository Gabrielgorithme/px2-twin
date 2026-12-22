# CAM-STRONGER: the thicker cam holds every spot at u 0.76 or less in the shot (1.02 today), margin 1.32, on a copy

## Result (session 2, 2026-12-22)
Status: ready. Decided: shape **s13** on an OpenCASCADE copy; his CAD is untouched (both SHA-256 re-read, unchanged).

- **190 gr shot, simulated, two densities:** highest u **1.02 today -> 0.76** (hub step, 254 MPa on 338). Every spot over 0.80 today
  ends at 0.76 or less: target 0.85 met, cam margin **1.32** (1.3 asked). Judged at Ts 1415.7 N, the design limb E 37.
- **One accidental dry fire still yields the cam** (linear, 3005 N, 460 MPa, one density): u 1.64 -> **1.23**. Far better, not under 1.
  Scaled, u 1.43 at 3481 N, the stiffest real cord. That load case is with Gabriel (DRYFIRE-REJUDGE).
- String clearance unchanged (1.03 mm); bolt energy -0.01 J (12.65 -> 12.64 J at limb E 35, floor check 11.43 J).
- **Not built in SolidWorks:** Winder's bridge still does not answer (14:09, 15:02). The edit steps are below; the CAD task's step 9 is the check.
- Auditor, check first: the load factor (1415.75 / 1404), `window_under` on s13 (the run-out by the window's tip, three densities), and
  that the solves use `run_fe_bal.py`, not session 1's `run_fe.py` (false hook moment).

## The shape (s13; part frame, mm, +z = string side)
Outline, both tracks, bore, posts and floor-end ramp are untouched. +72.5 mm3, 17.54 -> 17.74 g.
1. **Neck pad, cable side:** the plate between hub and cable-hook boss 0.6 mm thicker (z 0 -> z -0.6, flush with the cable grooves' upper wall).
   Runs out over R3 on three sides; toward the window's tip it starts at x 1.15, over an R4 + R0.4 foot at the hub.
2. **Post foot, string side:** a wide low blend, R8 + R0.2, 0.5 mm high, for the R0.5 round.
3. **Pocket's lower end, string side:** floor z 0.1 -> z 0.6 for y <= -6; the plate is 0.1 mm thick at its edge today.
4. **Raised floor's round against the lobe wall:** R0.5 opened to R1.5 where the wall curls round the hub, fading back at both ends.

## Numbers
u = stress x 1.0084 (Ts 1415.75 N on the solved 1404.0 N) / 338 MPa. All simulated, linear. Keys: `fe_balanced.json`.

| Spot | Today h 0.06 / 0.04 | u | s13 h 0.06 / 0.04 | u | Dry fire u, today -> s13 (460 MPa, one density) |
|---|---|---|---|---|---|
| Window edge (R4.5 corner) | 343 / 342 MPa | 1.02 | 220 / 220 MPa | 0.66 | 1.64 -> 1.06 |
| Raised floor round | 334 / 333 MPa | 1.00 | 224 / 224 MPa | 0.67 | 1.59 -> 1.08 |
| Raised floor end | 306 / 305 MPa | 0.91 | 243 / 247 MPa | 0.74 | 1.47 -> 1.18 |
| Under the window * | 327 / 327 MPa | 0.98 | 207 / 238 MPa | 0.71 | 1.56 -> 1.00 |
| Hook boss foot | 332 / 331 MPa | 0.99 | 171 / 172 MPa | 0.52 | 1.55 -> 0.80 |
| Hub step | 327 / 327 MPa | 0.98 | 254 / 254 MPa | 0.76 | 1.55 -> 1.20 |
| String-post foot | 316 / 317 MPa | 0.94 | 252 / 250 MPa | 0.75 | 1.55 -> 1.23 |
| Pocket's lower end | 313 / 318 MPa | 0.95 | 187 / 180 MPa | 0.56 | 1.55 -> 0.93 |
| Cable grooves | 217 / 220 MPa | 0.66 | 235 / 234 MPa | 0.70 | 1.01 -> 1.10 |
| String-post groove | 164 / 162 MPa | 0.49 | 174 / 170 MPa | 0.52 | 0.80 -> 0.85 |
| **Highest anywhere** | 343 / 342 MPa | 1.02 | 254 / 254 MPa | 0.76 | 1.64 -> 1.23 |

\* On s13 the h 0.04 value is the pad's run-out by the window's tip, (1.27, 11.25, -0.52): 236 MPa at h 0.025, so converged. The hub row is the hub step itself.
Sensitivity: with the cord 15 % stiffer (Ts 1438 N) u is 0.77, margin 1.30; at the top of its band (EA 272, 1449 N) margin 1.29.

| Other quantity | Today | s13 | Limit | Label, file |
|---|---|---|---|---|
| String to the raised floor's rounds | 1.032 | the same: the new R1.5 is over 4 mm from it | 1.0 guideline | simulated poses, session 1's `clear_fe1212_*.json` |
| Cable in its groove to the pad | 0.24 to the groove wall | 0.24, same plane | 0.2 guideline | geometry: 2.1 - 0.6 - 1.261 |
| Free cable to the new metal | - | 0.92 (pocket fill, latch); pad 8.8 | 0.2 | simulated poses, `clear_s13.json` |
| String by the post to the blend, Load pose | 0.86 to the floor | 0.51 | 0.2 | CAD strings, 12-07 export |
| Other parts in the swept bands | none | none (strings only) | - | geometry, `envelope.json` |
| Cam mass, inertia about the axle | 17.54 g, 6569 g.mm2 | 17.74 g, 6615 (+0.7 %) | - | from the solids, `energy.json` |
| Bolt energy 190 gr, limb E 35 | 12.65 J | 12.64 J | > 11 J | simulated, `energy.json` |

In the CAD's Preload pose the *drawn* string already dips 0.18 mm into today's cam beside the post (0.53 with the blend). It is the drawing:
nothing added there rises above z 0.6, the track floor the string lies on. STRING-PATH-REAL is queued for it.

## Tools: not harder to machine
| New face | Tool, set-up |
|---|---|
| Pad face z -0.6 | flat end mill, cable side up: today's pocket stopped 0.6 mm higher, less is removed |
| Three R3 run-outs; R4 + R0.4 foot at the hub | small ball end mill, same set-up |
| R1 round on the pad's edge at the big window | as today's window edges |
| Post blend R8 + R0.2 | the r0.2 tool's corner round the post, then a small ball in 3D, string side up: the hub blend's method |
| Lobe round R0.5 -> R1.5 -> R0.5 | small ball in 3D, string side up, same set-up |
| Pocket lower end z 0.6 + R3 run-out | flat end mill at the track floor's height, then a ball, string side up |

Cut the pad before the cable grooves: the T-cutter's flat then trims the groove walls flush. No knife edge: smallest material angle on the
CAD-like faces 74 deg (`knife.json`; its 11 deg at the lobe wall is a sliver of my loft, absent with a CAD fillet).

## Edit steps for the CAD task (LeftCam, then MirrorLeftCam)
Add at the end of the tree, check **Fillet4 keeps 14 edges** after each. Volumes start from his 6240.45 mm3 (+-0.05), without step 4's round.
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
   to (5.6, -0.6); toward +x: from (x 1.15, z -0.6) to (2.947, 0), centre (2.947, -3). Cut only the pad (z -0.6 to 0), not the
   hub or the hook boss. Volume **6302.70 mm3**.
4. R1 round on the pad's new edge along the big window: about -2.0 mm3 (estimate; this round was not in the FE).
5. `Boss_HubFoot`: sketch square to the hub's straight edge (-1.310, 10.922) - (1.636, 11.275), s = distance out of it: arc R4 centre (s 1.583, z -4)
   from (1.583, 0) to (0.269, -0.222), arc R0.4 centre (0.4, -0.6) to (0, -0.6). Extrude along the edge from x -1.0 past the window's tip,
   trim to the plate's outline. +0.005 mm3 (most of it lies in the pad). **Keep the metal off z -0.6 at the groove's end (1.61, 11.27)**: flush
   there reads 499 MPa (s12).
6. `Sketch_PostBlend`, half-plane through the string post's axis (12.5805, 8.5594), r from it: line z 0.1 to r 6.342; arc R8 centre
   (6.342, 8.1) to (4.145, 0.408); arc R0.2 centre (4.2, 0.6) to (4.0, 0.6); close inside the post. Revolve 360 deg, merge, then cut away what
   stands outside the plate's outline (converted). **+2.37 mm3**.
7. `Sketch_PocketEnd` on the z 0.1 floor: that floor's outline for y <= -4.342. Boss 0.5 mm to z 0.6, then cut an arc R3
   tangent to z 0.1 at y -4.342, centre (y -4.342, z 3.1), to (y -6.0, z 0.6). **+6.51 mm3**.
8. Lobe round: along the wall's arc (centre 0.8645, 11.4675, R4) make the raised floor's R0.5 round a variable one: R0.5 at (-2.85, 12.95),
   R1.5 from (-3.13, 11.28) to (-2.39, 9.15), R0.5 at (-1.14, 8.00), smooth transition. **+1.46 mm3**.
9. Check: one body, no error, **6313.04 mm3** without step 4's round (about 6311 with it), 17.74 g, tracks and Fillet4 unchanged. Export the
   STEP and compare it with `docs/fe/inputs/LeftCam_STRONGER_s13.brep`. Rebuild MirrorLeftCam (MirrorStock, it follows); same volume - 0.007.

The old hub blend, ledge fill and their rounds are now inside the pad. They can stay.

## Decisions
- 12-22 Decided: an OpenCASCADE copy, not a SolidWorks one (Winder's bridge down, the local SolidWorks off limits here). Base: the STEP that
  GAB-CAM-EDIT matched to his saved cam face for face.
- 12-22 Decided: thicken toward the cable side. Above z 0.6 is the string's corridor; below z 0 there was 0.6 mm unused.
- 12-22 Decided: post blend instead of filling the string-side floor to z 0.6 (s3: a flat edge 0.08 mm under the string's fixed leg).
- 12-22 Decided: judge at Ts 1415.75 N (coordinator; design limb E 37; DRYFIRE-REJUDGE's `shot_load.json`, not audited yet). Its E 35 value,
  1348.72 N, comes out the same in `energy.json` here.
- 12-22 Decided: s13 over s7. At that load s7 is u 0.82, and refining its run-out by the window's tip showed a sharp step at the hub: 337 MPa, u 1.00
  (seen on s9, same run-out). Trials s8 to s13 are listed in `docs/handoffs/_log/CAM-STRONGER.md`.
- 12-22 Decided: second density h 0.04 mm in smaller balls, not 0.03 (374 000 nodes, over Winder's memory).
- 12-22 Decided: groove-floor strip left out of the maxima, a 0.02 mm flat whose sliver nodes read noise; CAM-H1-OVAL converged 147 MPa there.
- 12-22 Decided: `run_fe.py`'s results are superseded: the hook's cable load carried a false tilt moment of 340 to 4800 N mm depending on the
  mesh (`load_check.json`). `run_fe_bal.py` refuses to solve a deck over 350 N mm; s13's decks have 13.
- 12-22 Decided: no `data/fe_fields` entry: a study on a copy.

## Files
`docs/cam_stronger/`: `shapes.py` (rebuilds any trial), `run_fe_bal.py` -> `fe_balanced.json`, `load_check.py`, `clear.py`, `energy.py`, `envelope.py`,
`knife.py`, `card.py`; `run_fe.py`, `fe_results.json`: superseded screens. Shape: `docs/fe/inputs/LeftCam_STRONGER_s13.brep`. Picture: `docs/cards/CAM-STRONGER.png`.
