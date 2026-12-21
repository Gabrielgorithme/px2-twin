# PLATE-R075-CHECK: one corner chain on each carriage plate relies on the r 0.75 cutter; note written, CAD untouched

## Result (session 1, 2026-12-21)
Status: ready.
Decided: the only rated corner that depends on a cutter is the lane-face-to-head-wall chain of PlateSliderV3_M (the
"window corner" of MARGIN-SWEEP and the "head pocket floor" of PLATE-FIX are the same edges). It is three CAD edges,
all sharp (radius 0): 0.69 mm and 2.88 mm straight, then 3.93 mm along the head's R3 end, at the foot of the 4.2 mm
head (measured from CAD, read-only). The left plate PlateSliderV3 has the same chain, same lengths. No rated corner is
drawn with a radius his cutters can't make, and r 0.75 reaches the whole chain (the lane face is open to the outline).
`docs/mfg/MACHINING_NOTES.md` (new) says: cut that floor with the r 0.75 corner-radius end mill, ≥ 4.2 mm flute, never
finish it with r 0.5 / r 0.2 / flat. Picture: `docs/cards/PLATE-R075-CHECK_corner.png`.
Re-rated at the 12-21 7075 values (ledger #24, 338 MPa fatigue): with r 0.75 the corner is u 0.951 (fatigue, E37,
simulated), **over the 0.85 design target** but under 1.0; with r 0.5 it is 1.09 and fails. The note can't get it below
0.85: r 0.75 is his largest cutter. A geometry change is needed for the target (idea below, his call).
CAD: both SLDPRT opened read-only, closed unsaved (dirty flag false), SHA-256 identical before and after; volumes
913.0306 / 959.9656 mm³ equal PLATE-FIX's 12-15 read, so the rated FE geometry is his current CAD.
Auditor: check `docs/mfg/PLATE-R075-CHECK_corners.json` (edges, hashes) against the table below.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Rated chain, PlateSliderV3_M: CAD radius | 0 (sharp) on all 3 edges | cutter decides | n/a | measured (CAD) | docs/mfg/PLATE-R075-CHECK_corners.json |
| Chain lengths (window edge / kink edge / R3 end) | 0.69 / 2.88 / 3.93 mm | n/a | n/a | measured (CAD) | same |
| Head height above lane face; lane thickness | 4.2 mm; 1.9 mm | flute ≥ 4.2 mm | n/a | measured (CAD) | same |
| Window corner, r 0.75, E37 peak | 321.6 MPa | 338 MPa fatigue (ledger #24); target u 0.85 | u 0.951 (×1.05 to failure; stress 11.9 % above the 287 MPa the target allows) | simulated, converged (PLATE-FIX) | docs/fe/platefix/corners.json |
| Window corner, r 0.5, E37 peak | 367.6 MPa | 338 MPa | u 1.09, fails | simulated, converged | same |
| Same, r 0.75, yield | 321.6 MPa | 460 MPa (ledger #24) | u 0.699 | simulated | same |
| Same, r 0.75 at E40 (not the design case) | 347.6 MPa | 338 MPa | u 1.03 | simulated, converged | same |
| Same, r 0.75 at the twin's hook load 371.7 N | about 291 MPa | 338 MPa | u about 0.86 | estimate (MARGIN-SWEEP's 0.81 at 358.9, rescaled) | docs/margin_sweep/REPORT.md:77 |
| Left plate, same corner, r 0.75 | about 0.65 × right | 338 MPa | u about 0.62 | estimate (FE-COCK ratio, not solved) | docs/handoffs/PLATE-FIX.md decision 11 |
| PlateSliderV3_M / PlateSliderV3 SHA-256 | 2ea9d6a4... / d0f6faed... | unchanged | identical before/after | measured | docs/mfg/PLATE-R075-CHECK_corners.json |

## Decisions
- 2026-12-21 Decided: the table covers one chain, because PLATE-FIX's "head pocket floor" and MARGIN-SWEEP's
  "window corner r0.75" are the same edges (MARGIN-SWEEP's row cites PLATE-FIX); alternatives: list every concave
  edge of the part (done in the JSON-producing read, unrated ones named in one line of the note); why: acceptance asks
  for the rated corners.
- 2026-12-21 Decided: re-rated with the 12-21 single 7075 value (338 / 460 MPa, ledger #24) rather than PLATE-FIX's
  358.9 / 503; why: the newer dated rule wins; material_7075.md already lists this corner at 0.95.
- 2026-12-21 Decided: no CAD fillet and no geometry change here; the 0.951 vs 0.85 gap is reported, not fixed; why: the
  spec is read-only and a new geometry change to a plate is Gabriel's (lock "Decide or ask"); r 0.75 is already the
  largest cutter, so the note cannot add margin.
- 2026-12-21 Decided: the left plate is covered by the same note without a solve; why: same chain measured, about
  0.65 × the load (PLATE-FIX decision 11), same tool costs nothing.
- 2026-12-21 Decided: concave edges found by a closest-point test (step 0.3 mm along each planar face's normal), not by
  normal signs; why: the sign-based test misread hole edges; the script is kept as `docs/mfg/sw_read_concave_edges.py`.
- 2026-12-21 Decided: picture is a SolidWorks screenshot (dark viewport, selected edges blue) on a light card with labels;
  why: changing the SolidWorks background is a system setting outside the task.

## Next steps
None for this task. Follow-up (idea): bring the corner under 0.85 with geometry, e.g. a thicker lane at the window or a
larger blend cut as a 3D toolpath with the r 0.75 mill (his 12-13 "fancy blends if machinable ok"); needs his OK.
