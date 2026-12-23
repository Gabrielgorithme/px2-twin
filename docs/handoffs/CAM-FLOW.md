# CAM-FLOW: the dry-fire cam redrawn as one smooth shape (f4), every inside corner millable, cable groove as his cutter leaves it

## Result (session 2, 2026-12-23)
Status: ready. Design only, no SolidWorks; CAM-FLOW-CAD draws it after his yes. The shape is `docs/cam_flow/geom/f4.step`.

- **Corners:** `tools/inside_corners.py` finds none on f4: 0 sharp, 0 under R1.1, no exception needed (saved cam: 30 rows).
- **Dry fire at its own load (cable 3434 N, string 1707 N per side), simulated, two densities:** post neck u 0.993 / 1.001 on 460 MPa (saved cam 0.978 / 1.007).
  As he accepted: at yield, nothing to spare. **The hub foot is about 5 % more loaded than on the saved cam, 0.946 / 0.952 against 0.90**; it does not govern.
- **Elastic-plastic:** the neck and the foot do not yield. The solve reports 0.015 % strain at one place, (9.89, 5.53, 0.50): a sliver element
  where every mesh reads 110 to 330 MPa within 0.2 mm, so I read it as mesh noise (`yield_spot.txt`); it is not a clean zero.
- **190 gr shot:** u 0.527 / 0.529 on 338 MPa, margin 1.89 (saved 1.93; 1.3 asked).
- **Grooves as machined (spec 2b, his words 12-23):** the cable groove is his cutter swept along one line: round the cable post, over a nose, along the hub, out.
  The string groove is one closed line. Checked apart from the CAD kernel: no metal inside head or shank on any of the three paths (0.00 mm).
- 18.91 g (saved 19.55), bolt energy 12.59 J at limb E 35 (upper value, simulated).

Auditor first: `passes.json`, `fe.json` rows `f4_*`, `yield_spot.txt`, `passes.py` (its paths are the claim).

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file (`docs/cam_flow/`) |
|---|---|---|---|---|---|
| Post neck, dry fire | 457 / 461 MPa | 460 (target 0.85 not met, accepted by him) | u 0.993 / 1.001 | simulated, two densities | `fe.json` |
| Hub foot (-1.3, 12.0, -0.67), dry fire | 435 / 438 MPa | 460 | u 0.946 / 0.952 | simulated, two densities | same, `mid`, `fine2` |
| Shot, 190 gr, Ts 1416 N | 178 / 179 MPa | 338 | margin 1.90 / 1.89 | simulated, two densities | same |
| Bolt energy 190 gr, limb E 35 / 37 | 12.59 / 13.19 J | > 11 J | -0.05 J on the cam before the dry-fire metal, +0.01 on d12 | simulated, before string losses | `price.json` |
| Same, best estimate | about 11.2 J (range 10.2 to 11.7) | > 11 J | about 0.2 J, as d12 | assumed losses, CAM-DRYPROOF | `docs/cam_dryproof/curve.json` |
| Mass, inertia about the axle | 18.907 g, 6872 g mm2 | - | - | geometry | `shape.json` |
| String eye / tail / cable eye / free cable to new metal | 0.23 / 0.29 / 0.29 / 0.59 mm | 0.2 guideline (#19) | met | geometry, cord poses simulated | `clear.json` |
| Cutter at the string post: shank / head to other metal | 0.25 / 0.08 mm | > 0 | - | geometry | `cutter.json` |
| Limbs, clamps, frame | new metal inside the radius the old cam sweeps, every height; z +-4.2 as before | - | gaps unchanged | geometry | `checks.json` |
| Bore, cable post's hole, posts, lobe | no metal added or removed there (boolean) | - | - | geometry | same |

**Old groove against cutter-made** (f2 = same cam with his grooves as drawn, f4 = cut by the cutter; `passes.json`, picture `groove_end.png`, left old, right new):

| Where | What changes |
|---|---|
| Cable groove's end by the arm (9.2, -2.5) | flat end becomes the head's round R3 end: 5.7 mm3 more is cut, up to 1.5 mm; the arm gets a shallow scallop |
| Hub under the neck, 96 to 146 deg | the head passing round the cable post takes 7.8 mm3 off the hub, 0.3 mm3 is left; this is what loads the hub foot more |
| String groove, whole loop, and both posts' grooves | no change (0.00 mm): the redrawn outline is already the cutter's own path |

His floor lines: no place where a cord lies has a gap. The new line parts from the old one only where no cord touches: neck, waist, hub's string side (redrawn outline), and hub's cable side
from about 95 to 131 deg (up to 2.7 mm further out; the cable lies from 173 deg on). Tightest inside curve R9.2, over the head's R3, so the cutter follows it all.

## Named dimensions of f4 (mm, deg; for CAM-FLOW-CAD)
| Name | Value | What |
|---|---|---|
| Waist_R | 100 | hollow arc, tangent to the hub's R7.5 and the dead end's R10 |
| Neck edge | none | straight, tangent to the cable post's R8 and to the arc round the string post |
| NeckArc | tangent | concentric with the string post, tangent to the hub's R7.5 (comes out at R7.72: a relation, not a typed size) |
| NeckToArm_R | 5 | neck plate into the arm's top edge |
| PostArm_HubRound_R, _Angle | 4, -10 deg | arm's pull side into the hub's R11; the arm edge is tangent to the post's R4 |
| Hub_R | 11 | full round on the cable side; his old groove there is filled, then cut again |
| HubFoot_R | 1.5 | under the neck plate, ball mill d 3 |
| Cutter | D6, edge R1.5, 3.0 thick, shank 2.7 | sweep solid; modelled with R1.49 as his grooves are (0.004 mm off at most, no knife edge) |
| CableGroove path | centre line 3.0 off his floor line | R9.5 full circle round the cable post; nose arc R8 (nose R5) on the 105 deg line, tangent to that circle; tangent line; R12.5 round the hub to the end of his floor line (-15.1 deg); out at -60 deg |
| StringGroove path | centre line 1.5 off the flange edge | closed loop round the string side; and R5.5 full circle round the string post |
| Window_Web, _Top, _CornerR, _EdgeR | 3, y -13, 2.5, 1 | window by the dead end: metal left to the groove's root, top edge, corners, edge rounds |
| Foot_R | 0.5 | flange feet, as his |

The mirror cam is the same shape mirrored.

## Decisions
- 12-23 Decided: start from the cam before the dry-fire metal (`docs/cad/DRYFIRE-GAINS/LeftCam_gr02.step`), so no patch is left under the new shape.
- 12-23 Decided: the string groove's depth carries on along neck and waist, so its path closes on itself and needs no run-out.
- 12-23 Decided: the waist is an R100 arc, not a straight line: the straight one left the string's tail 0.10 mm.
- 12-23 Decided: the window's top edge is level at y -13, its right side follows the waist. The other three windows are untouched.
- 12-23 Decided: his small ramp from the hub's disc to the old waist goes (0.99 mm3): it stuck out past the new edge.
- 12-23 Decided: f2's drawn nose is replaced by what the cutter leaves (f4). HubFoot R2 tried (f3): the head would touch it, 0.04 mm left on paper; R1.5 kept.
- 12-23 Decided: hub foot at u 0.95 is kept; it is 5 % under the neck, which governs; a stronger foot would not make the cam stronger.
- 12-23 Decided: f4 solved on Winder at the saved cam's own mesh settings, so the two compare like for like.

## Next steps
None here. After his yes, CAM-FLOW-CAD draws f4 from the table above and compares with `f4.step`.

## Open for Gabriel
"Are you okay for changing the cams to this smoother shape, for making them millable and in one flow?" Picture: `docs/cards/CAM-FLOW_shape.png`.
