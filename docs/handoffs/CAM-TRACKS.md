# CAM-TRACKS: the smooth cam has a groove only where the string, the cable or the cutter's way in needs one (shape t5), and it is stronger than f4

## Result (session 1, 2026-12-24)
Status: ready. Design only, no SolidWorks. `docs/cam_tracks/geom/t5.step` and the named dimensions below replace f4 for CAM-FLOW-CAD.

- **Filled:** the string groove along neck, hub and waist; both posts between the two legs of their eye; the cable groove's last stretch by the arm.
  198 mm3 of groove filled in all, 28 mm3 cut elsewhere. Every stretch left has its reason in the table.
- **Dry fire at its own load (cable 3421 N, string 1705 N per side), simulated, two densities:** worst place u 0.90 on 460 MPa (f4 1.00).
  Post neck 0.87 / 0.90 (f4 0.99 / 1.00), hub foot 0.90 / 0.90 (f4 0.95). Still over the 0.85 target.
- **String post's foot, bigger round (R1.5, was R0.2):** u 0.794 at h 0.035 and 0.792 at 0.022 (f4 0.94, CAM-FLOW's audit).
- **190 gr shot:** u 0.507 / 0.507 on 338 MPa, margin 1.97 (f4 1.89).
- **Cost:** 19.39 g (f4 18.91), bolt energy 12.57 J at limb E 35, upper value (f4 12.59).
- **Three leaning notches gone;** `tools/inside_corners.py` now reads leaning edges: finds them on f4, nothing on t5.
- **To judge:** cords clear other metal by 0.20 mm or more, except where the string's eye rests on its own groove's lower wall. My wider foot
  makes that wall 0.5 mm wider, and the foot just under its edge is 0.05 mm from the eye (f4, same measure: 0.02).
- **Rework 12-24 (merge tests, cam unchanged):** `gmsh.initialize` cuts the process PATH to about 260 characters, so later tests in the same
  process could not start git. `tools/inside_corners.py`, `tools/fe/field_shape.py` and the test's plate maker now put it back, with a test.

Auditor first: `shape.py` (`paths`), `tracks.json`, `fe.json` rows `t5*`, and the point above.

## Every stretch of groove that stays (angles seen from the arc's own centre, part frame)
| Stretch | Needed for | Allowance, way in and out |
|---|---|---|
| String: cable post's flange 60 to 132 deg, rim, lobe, dead end to +3.1 deg | string lies on all of it at brace; it leaves the flange between 73.6 and 118.5 deg over draw, latch, shot and dry fire (timelines); the tail leaves the dead end at -3.9 | 13.6 and 7 deg. Then straight on along the tangent: the groove fades out where the edge curves away |
| String post, far side 325 over 86 to 207 deg, and both legs | the string's eye and its two legs (they leave the post 70.9 deg either side of the pull, 266 deg) | 12 deg each side, so 0.2 mm is open where new metal starts. In along the right leg, out along the left |
| Shallow scallop on neck and hub edge beside the string post, up to 0.9 deep | no cord: the head's way round the post and out. Backing out the same way would leave a blunt pocket end in the edge | f4 had 1.5 there |
| Cable post, far side 220 over 86 to 306 deg, and both legs | the cable's eye and legs (50.5 deg either side of 263) | 8 and 7 deg |
| Straight line cable post to hub, hub 126 to 168 deg | no cord: one straight pass. Two separate passes would leave a 4 mm tooth of full wall between two scallops | - |
| Hub 168 to 308.5 deg, then along the tangent | cable from 173 deg to where it leaves: 213.9 (past brace) to 300.3 deg (latch peak, over-travel) | 5 and 8 deg; straight until clear of the R11 edge |

Slack, unstrung or being fitted: the cords carry no load and need no groove. Both eyes still go on over the same R4 and R8 post tops.

## Groove that went (f4 to t5)
| Place | Length along the edge | Filled | Why nothing needs it |
|---|---|---|---|
| String: post flange past 60 deg, neck, hub, waist to the dead end | 53 mm | 147 mm3 (net of the scallop) | string leaves at 73.6 deg or more, tail at -3.9 deg; no cord between them |
| String post between the legs | 8 mm | 14 mm3 with the new foot | inside the eye |
| Cable post between the legs | 12 mm | 20 mm3 with its R1.5 foot | inside the eye |
| Hub by the arm | about 6 mm (to 339 deg on the R11 edge) | 17 mm3 | cable is already straight there; the scallop in the arm goes too |

Volumes from booleans; filled minus cut equals the volume difference within 0.3 mm3. Cut: 23 mm3 at the thin step, 5 mm3 where the straight line replaces f4's nose.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source (`docs/cam_tracks/`) |
|---|---|---|---|---|---|
| Hub foot (-1.2, 12.0, -0.7), dry fire | 416 / 415 MPa | 460 (target u 0.85) | 0.90 / 0.90 | simulated, two densities | `fe.json` mid, fine |
| Post neck (12.4, 11.1, 1.9) | 402 / 414 MPa | 460 | 0.87 / 0.90 | simulated, two densities | same |
| Cable post's new foot (-7.8, 12.5, -0.7) | 400 / 397 MPa | 460 | 0.87 / 0.86 | simulated, two densities | same |
| String post's foot | 365 / 364 MPa | 460 | 0.794 / 0.792 | simulated, h 0.035 / 0.022 mm | rows `t5@35`, `t5@22` |
| 190 gr shot, string 1416 N | 171 / 171 MPa | 338 | margin 1.97 | simulated, two densities | same |
| Bolt energy 190 gr, limb E 35 / 37 | 12.57 / 13.17 J | > 11 J | -0.02 J on f4 | simulated, before string losses | `price.json` |
| Mass, inertia about the axle | 19.386 g, 6969 g mm2 | - | +0.48 g, +1.4 % | geometry | `shape.json` |
| Tail / cable eye / cable to hub / free string / free cable to new metal | 0.23 / 0.23 / 0.24 / 0.37 / 0.20 mm | 0.2 guideline (#19) | met | geometry, cord poses simulated | `clear.json` |
| Metal inside head or shank on the three paths | 0.00 mm | 0 | - | geometry | `tracks.json` |
| Sharp, leaning, or under-R1.1 inside corners, t5 and its mirror | 0 | 0 | - | geometry | same |
| Limbs, clamps, frame | new metal inside the radius the old cam sweeps, every height | - | gaps unchanged | geometry | same, `swept` |

Past brace the timelines stop early; the cam turns about 6.5 deg further (DRY-PAST), and 13.6 deg are kept.

## Named dimensions that change from f4 (the rest: `docs/handoffs/CAM-FLOW.md`)
| Name | Value | What |
|---|---|---|
| StringGroove path | centre line 1.5 off the flange edge, no longer closed | from 60 deg on the cable post's flange, along his track, to +3.1 deg on the dead end; tangent straight run-outs |
| StringPost path | R5.5 from 325 over the top to 207.2 deg | plus the straight tangent at each end; full R4 between them |
| StringPost_Foot | R1.5, upright at z 1.7, tangent to the R8 | was R0.2 at z 0.6; under the string cut off flat at z 0.6 |
| CableGroove path | R9.5 from 220.4 over the top to 306.3 deg; one straight tangent; R12.5 to 308.5 deg; tangent 5.5 long; out at -60 deg | f4's R5 nose goes; the line is tangent to both circles (relation) |
| CablePost_Foot_R | 1.5 | between the legs, on the neck plate, ball mill d 3 |
| ThinStep_R | 25 | hollow edge of the 0.6 step, tangent to hub R11 and cable post R8, foot R0.5 |
| Window by the cable post | outline unchanged, edges R1 both faces | cut after the thin step, so its edge is even |

## Decisions
- 12-24 Decided: fill between the legs of both eyes too, not only the long run: it is what unloads the post neck.
- 12-24 Decided: R1.5 feet with those fills. Without the cable one and with R0.3 on the string post (t4, screen mesh) the feet read u 1.04 and 1.02.
- 12-24 Decided: the allowance is the angle that leaves 0.2 mm where new metal starts (first try 5 deg gave 0.06 to 0.17 mm).
- 12-24 Decided: accept the string eye's wider seat; alternative a stepped foot. The eye does not move against its post, and guideline #19 is about parts that do.
- 12-24 Decided: keep the 0.48 g: it costs 0.02 J, under the spec's 0.05 J.
- 12-24 Decided: worst place 0.90 is kept; it is the hub foot, already lower than f4, on a peak he accepted at yield.
- Screen row `t5_own_scr` ran on t4's load (0.02 % off) only to place the fine meshes.

## Next steps
None here. CAM-FLOW-CAD draws t5 and compares with `t5.step`. Picture for him: `docs/cards/CAM-TRACKS_grooves.png`.
