# TENSIONER-RESOLVE: the Tensioner re-solved on his CAD (19 773 mm3); wing converged and well under; the root edge is sharp in CAD, singular

## Result (session 1, 2026-12-21)
Status: ready.
Decided: kept TENS-ROOT2's support and knob-load model and moved it onto the CAD solid. Each dry-fire row is given
twice: once at the twin's load, once at DRY-LOADS' true peak. The root edge stays as drawn and is reported singular,
with a band.
- **Geometry check:** STEP `Tensioner_2026-12-20.step` is 19 772.8 mm3 (SolidWorks 19 772.792, 0.0 %). His
  `Tensioner.SLDPRT` hashes c86d93de… today, the same hash as the STEP's source in CAD-RESYNC-1219 and in the 12-21
  cad_sync record. Placed in frame B by a rigid fit to the twin's Tensioner#1: every vertex is within 0.24 mm, the
  node spacing.
- **Shot, 190 gr, E37, Ts 1349 N (twin), fatigue 338 MPa:** wing 146 MPa, u 0.433 (converged). Root 169-202 MPa,
  u 0.50-0.60. Passes.
- **Dry fire at the twin's load, no yield 460 MPa** (the twin stops at the brace crossing; Ts 1466 / 1661 N at EA
  222.5 / 272): wing u 0.35 / 0.39. Root u 0.40-0.48 / 0.45-0.54. Passes.
- **Dry fire at the true peak** (DRY-LOADS' past-brace ratio, x1.91 / x1.88, Ts 2798 / 3117 N): wing u 0.66 / 0.74.
  Root u 0.76-0.91 / **0.85-1.02**. This is the one open spot. The top of that band is a sharp concave CAD edge,
  where the rear block's side face (y 10.5) meets the plate underside (z 17.9). The last halving there moved the peak
  +16 %, so it is singular and not a number. 0.6 mm away the stress converged at 125.6 MPa/kN (+0.5 %).
- No CAD change proposed (spec, G4). The picture is `docs/cards/TENSIONER-RESOLVE_rows.png`.
- M4 riser mount (hand check, `assumed` 0.7 Rp preload and mu 0.2): the screws slip at the true-peak dry fire (P 2348 N
  per screw against 1352 N friction for 12.9). Then each screw carries the load in shear, margin 2.37 (12.9) / 2.03
  (10.9) / 1.38 (8.8). Shot: 12.9 and 10.9 hold by friction; 8.8 slips (margin 3.19 in shear).
- Auditor, check first: the root band (`results.json` "root" and "root R2 corner"), the load-ratio step
  (`loads.py`), and that the cove variant (key 2ff59a81…) is not used.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| STEP volume / CAD hash | 19 772.8 mm3 / c86d93de… = record | 19 773 ±0.5 % | 0.0 % | measured (CAD read) | docs/cad/CAD-RESYNC-1219/fe_steps.json |
| Ts shot 190 gr E37 / dry EA 222.5 / dry EA 272 (twin) | 1349 / 1466 / 1661 N | - | - | simulated | docs/tens_resolve/loads.json |
| Ts dry true peak EA 222.5 / 272 | 2798 / 3117 N | - | - | simulated, scaled (DRY-LOADS ratio) | loads.json |
| Wing, per kN (b), at (-187.1, 35.5, 17.9) | 108.5 MPa/kN, +0.2 % | - | - | simulated, converged | results.json |
| Root edge as drawn, per kN | 149.9 MPa/kN, +16.2 % | - | - | simulated, NOT converged (singular) | results.json |
| Root 0.6 mm from the edge (R2 corner) | 125.6 MPa/kN, +0.5 % | - | - | simulated, converged | results.json |
| Shot: wing / root | 146 / 169-202 MPa | 338 (fatigue) | u 0.433 / 0.50-0.60 | simulated | results.json |
| Dry EA 222.5 twin: wing / root | 159 / 184-220 MPa | 460 | u 0.346 / 0.40-0.48 | simulated | results.json |
| Dry EA 272 twin: wing / root | 180 / 209-249 MPa | 460 | u 0.392 / 0.45-0.54 | simulated | results.json |
| Dry EA 222.5 true peak: wing / root | 304 / 351-419 MPa | 460 | u 0.66 / 0.76-0.91 | simulated, scaled | results.json |
| Dry EA 272 true peak: wing / root | 338 / 392-467 MPa | 460 | u 0.736 / 0.85-1.02 | simulated, scaled | results.json |
| Old per kN at (b): TENS-ROOT2 WLf / DRY-FIX T5 | wing 188.5 / 114.2; root 136.4 / 144.0 MPa/kN | - | shot old u wing 0.752, root 0.544 (TENS-ROOT2) | simulated (old shapes) | report2.json, HANDLES.md |
| M4 riser screw, true-peak dry fire | slips; shear 2.37 (12.9) / 2.03 (10.9) / 1.38 (8.8) | yield | as given | assumed (hand) | docs/tens_resolve/m4_joint.json |

Rules: row 24 (460 / 338 MPa, real limit), row 28 (dry fire: no yield, real limit; the load case waits for him),
row 23 (u 0.85 design target). Old vs new: the new wing is 0.58x TENS-ROOT2's (+2.5 mm wing, R10.45 leg end). The
root is about the same as before (125-150 against 136-144 MPa/kN).

## Decisions
- 2026-12-21 Decided: one linear solve per kN for each spot (wing, root), scaled to all five loads. The cable direction
  is TENS-ROOT's (b) brace direction for every case (`assumed`). The alternative, a solve per case, would cost 3x the
  Winder time for no change in a linear model.
- 2026-12-21 Decided: support is the cheek clamp, as in TENS-ROOT2. It was not re-run on the riser screws: HANDLES
  measured under 0.2 % difference at these spots.
- 2026-12-21 Decided: the knob load in tools/fe is a cosine bearing on the slot wall plus a flange/washer couple. Arm
  5.8 mm; the lever between the patch centroids is 9.80 mm (shapely, patches.json). Peaks within 4.5 mm of the knob
  axis are excluded, as TENS-ROOT2 defined its wing region. The bearing-edge artefact there reaches 166 MPa/kN.
- 2026-12-21 Decided: the dry fire is shown twice: at the twin's load (what the spec names) and at DRY-LOADS' true
  peak. The past-brace path no longer runs on today's p2_sized: the limb polyline counts differ, and with them
  resampled it returns nonsense (axle 170 kN). So the true peak is today's crossing load x DRY-LOADS' recorded ratio.
- 2026-12-21 Decided: mesh with straight mid-edge nodes and no high-order optimisation. With curved nodes on the
  STEP's B-spline faces, meshing passed the 2.8 GB guard.
- 2026-12-21 Decided: the root edge is reported as a band, not one number. Modelling the cutter's corner radius as a
  cove failed: the OCC fillet refused, the overlapping cove made slivers, and the coincident cove made a slit.
  Rounding the edge in his CAD is his call (G4).
- 2026-12-21 Decided: manifest.d holds the keys under `solved_not_exported` with `entries: []`. A registered entry
  without its field fails test_fe_export, and the field export belongs to TENSIONER-FIELD.

## Next steps
None for this task. For the coordinator, in order:
- G3 / DRYFIRE-EA-LOAD fixes the dry-fire load.
- If the true peak stands, the root edge needs a real number. Either round that edge in a copy of the CAD, or build an
  OCC model with the round (exact solid, as TENS-ROOT's geom_occ), then solve with the same `cases.py` loads.
- TENSIONER-FIELD can export keys 9c1bdc7b… (wing) and fc6aa3d2… (root, not converged at the edge).
