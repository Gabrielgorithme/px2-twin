# CAM-FEET: the smooth cam t5 stays; at the settled dry fire no small change brings it to u 0.85

## Result (session 1, 2026-12-24)
Status: ready. Decided: t5 confirmed, with the reason. **u 0.85 is not reached.** Design study only, no CAD touched.
`docs/cam_tracks/geom/t5.step` and its named dimensions stay the drawing for CAM-FLOW-CAD.

- **Load:** DRYFIRE-SETTLE's 5050 N cable (the spec was written at about 3500 N). t5 linear, two densities: string post neck 1.37 / 1.39,
  hub foot 1.30 / 1.30, cable post foot 1.30 / 1.29 (simulated, on 460 MPa).
- **Allowed or not:** rule 28 accepts "the cams keep a small permanent mark" after one dry fire. t5's is 0.40 % strain at the neck and 0.26 %
  by the cable groove (DRYFIRE-SETTLE, one density). So t5 misses the 0.85 target; its mark is of the kind he accepted.
- **Three small changes (shape c2, cable side):** t5's own hub foot falls to 0.88 and its post foot to 0.95, but the edge of the new hollow
  reads 1.16 (mid) and 1.32 (fine). That spot is not converged; a second place gets worse, 1.06 to 1.18 (converged). It also looks different. Not kept.
- **What the cam would need (shape n1):** neck about 3 mm wider, smaller window, cable post's hole filled, larger string seat (R3.25, was R2.5).
  +1.82 g, -0.14 J, clearly another look and a changed string track, and still 0.96 (cable) and 1.06 (string), one density. Parked, as the spec asks.
- **Picture:** `docs/cards/CAM-FEET_need.png`, t5 beside n1. The difference shows at arm's length.

Auditor first: `docs/cam_feet/fe.json` rows `c2_*` and `n1_*`, and "Why" below.

## Why 0.85 is out of reach here
- **Neck.** The worst place sits on the string's own seat. Of about 640 MPa, roughly 250 is the string pressing on its R2.5 seat and the rest is
  bending and pull in the neck (estimate from the stress directions). A rib between the string's legs gained about 4 % and loaded its own foot.
  The neck fell only on shapes with a wider neck *and* a larger seat; the two were never solved apart, so the share of each is not known.
  The first changes the outline, the second the string's track: both out of scope.
- **Cable side.** The plate under the cable's loop is 4.8 mm thick, between the cable's floor (z -0.6) and the cam's top (z 4.2, about 0.4 mm to the
  clamps). All the load from post to hub crosses it. Larger rounds move the peak along it: t5's third to sixth places are already 1.03 to 1.06.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source |
|---|---|---|---|---|---|
| String post neck (12.46, 11.06, 1.95), string 2630 N | 629 / 640 MPa | 460, target u 0.85 | 1.37 / 1.39 | simulated, two densities; solved on c2, whose string side is t5's | `cam_feet/fe.json` `c2_neck_*` |
| t5 hub foot (-1.4, 11.9, -0.7), cable 5050 N | 599 / 598 MPa | same | 1.30 / 1.30 | simulated, two densities | `dryfire/settle/parts_fe.json` |
| t5 cable post foot (-7.8, 12.5, -0.7) | 596 / 591 MPa | same | 1.30 / 1.29 | simulated, two densities | same |
| c2, worst on the cable side | 545 / 605 MPa | same | 1.19 / 1.32 | simulated, two densities, 11 % apart: **not converged** | `fe.json` `c2_cable_*` |
| c2, second place (-3.7, 15.4, -0.7) | 545 / 544 MPa | same | 1.19 / 1.18 | simulated, two densities (t5 there 1.06) | same |
| n1, cable / string case | 443 / 487 MPa | same | 0.96 / 1.06 | simulated, one density | `fe.json` `n1_*_mid` |
| 190 gr shot, t5 | 171 MPa | 338 | 0.507, margin 1.97 | simulated, two densities (CAM-TRACKS) | `cam_tracks/fe.json` |
| Mass t5 / c2 / n1 | 19.39 / 19.18 / 21.21 g | - | -0.21 / +1.82 g | geometry | `cam_feet/price.json` |
| Inertia t5 / c2 / n1 | 6969 / 6925 / 7810 g mm2 | - | - | geometry | same |
| Bolt energy 190 gr, limb E 35: t5 / c2 / n1 | 12.57 / 12.58 / 12.44 J | target > 11 J | +0.01 / -0.14 J | simulated on assumed inputs | same |
| Same, limb E 37 | 13.17 / 13.18 / 13.02 J | same | +0.01 / -0.15 J | same | same |
| t5: cords, cutter paths, inside corners, limbs | as CAM-TRACKS: gaps 0.20 mm or more, no metal in the tools, 0 bad corners | guideline 0.2 mm (#19) | met | geometry | `docs/handoffs/CAM-TRACKS.md` |

**Not done on the shapes that were dropped:** 190 gr shot, reach to limbs and frame. c2's inside corners were checked (0). Cutter paths and cord gaps were
run on c1, its near twin: 0.04 mm of metal in the hub pass at (-8.04, 11.52, -0.66), beside c2's unconverged spot; gaps 0.205 mm or more. n1 has sharp and
leaning inside corners: it shows size, it is not a drawing.

## Decisions
- 2026-12-24 Decided: t5 stays; alternatives c2 (cable side only), n1 (bulkier). c2 leaves the worst place alone, is not shown to gain and changes the
  look; n1 changes the look and the string's track and still misses.
- 2026-12-24 Decided: judged at DRYFIRE-SETTLE's two instants (string 150 / cable 5050 N; string 2630 / cable 2170 N), not both peaks at once.
- 2026-12-24 Energy: the coordinator's message during the task allowed up to about 0.15 J instead of the spec's 0.05. n1 uses it all, so energy is not
  what stops 0.85.
- 2026-12-24 c2's fine solve was not repeated to settle its new spot: the neck decides, and c2 does not touch it.

## Next steps
None for this task. Shapes rebuild with `python -m docs.cam_feet.shape c2 n1`; earlier tries (u, v, x, y, z) are kept only as rows in `fe.json`.
