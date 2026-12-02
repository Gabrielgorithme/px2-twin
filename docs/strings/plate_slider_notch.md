# PlateSliderV3 notch under the rear-stop side load: plate FE (STR-16)

DRAFT (session 1). Method sections are final; results are filled from `docs/strings/plate_slider_notch_metrics.json`
once the level-2 study has finished. Reproduce: `python -m px2_twin.sims.carriage_statics.plate_notch_fe --workers 4`
(about an hour on a loaded WINDER), then `--summarise-only` to rebuild the summary.

All stresses are `simulated` (linear-elastic FE). Loads are `simulated` (STR-12). Geometry is CAD. Materials, the cord's
bearing footprint and fatigue constants are `assumed`.

## 1. What replaces what
STR-12 bracketed the notch edge with a hand formula, σ = 6P/(k t²), k = 1 or 2: 225–450 MPa at E 35 and 257–515 MPa at
E 40. This is a 3D FE of the real plate with the real supports.

## 2. Geometry (CAD)
- Section: the two planar faces of `PlateSliderV3.SLDPRT` in the CAD-09 export
  `data/cad_exports/2026-12-01_CAD-09_raw/part2_PlateSliderV3.json`, 352.347 mm² (the mesh's polygon: 352.349).
  This is the finished body: Boss-FrontPinArm (to the front pin C(20, 11)), the Cut-Extrude1 scallop under the jaw,
  every fillet, the M3 tap drill Ø2.5 at C(5.636, 23.592). CAD-11's `hooks.hook_profile_C` is Sketch1 only and does not
  have these. Arcs are re-sampled exactly from the export's cylindrical faces.
- Part → C: fitted on the rear pin C(0, 0), the dowel stubs C(5.3225, 11.0) and the channel's lower R1.5 centre
  C(−2.6559, 18.6692), all from the merged CAD-11 snapshot `data/cad_snapshots/2026-12-01_cam_grooves_hooks.json`.
  Residual 2.3e-5 mm. The notch opens at x_C −1.156 at the channel-bottom height, as CAD-11 says (tested).
- Thickness 1.9 (s = 0 inner face, |y| 8.1; s = 1.9 outer face, |y| 10.0). Outer edge of the notch: sharp 90° (CAD-11
  `edge_break`).
- SliderSpacer outline: CAD-11's four sides and two R3 corners, 23.55 mm² on the plate.

## 3. Loads (simulated, STR-12, hook_outer, handoff seat x)
| Case | side per plate N (−s) | along C +x per plate N |
|---|---|---|
| E 30 rear stop | 232.3 | 262.0 |
| E 35 rear stop | 271.0 | 305.6 |
| E 40 rear stop | 309.7 | 349.3 |
| E 35 full draw | 250.9 | 289.4 |
| 600 N on the hooks, rear-stop direction (STR-09's reading) | 266.0 | 300.0 |
| E 35 rear stop × 600/517 | 314.5 | 354.7 |

The 600 N overload is read two ways because 600 N on the hooks is already below the nominal rear stop at E 35
(611.3 N); the second reading is the worst load in this study.

Where the load enters. CAD-11: the cord crosses the plate along y in the channel and turns forward round the sharp
edge between the notch surface and the outer face. A soft cord flattened round a corner presses normal to both faces:
the pull along +x as a pressure on the notch surface within d of the outer face, the side load as a pressure on the
outer face within w of the notch contour. Along the contour: cos θ over the lower arc from −60° to +10.18° (cord in
the channel bottom, μ < 0.1795) or 1.0 mm of the leaning forward wall (CAD-09 no-sliding seat, μ > 0.1795).
d = w = 0.5 mm nominal, `assumed`; 0.25, 1.0 and 1.9 as sensitivity.

A first version put the side load as a shear traction on the notch surface running up to the free outer face. That
is not compatible with a free corner (the conjugate shear on the outer face is zero) and is singular: 567 → 911 MPa
from level 0 to level 1. It was discarded.

## 4. Supports (CAD-11 backing read, merged)
- SliderSpacer against the inner face over its outline, compression only: faces whose reaction pulls are released and
  the solve repeated until the set is fixed (4–5 iterations). Only 10–13 faces stay in contact: the plate pivots on the
  spacer's rear-lower edge. Variant: bonded over the whole outline.
- M3x20 in the tapped hole: hole wall held along s.
- Rear pin hole held in x and z, front pin hole in z (slots). No support along s at the pins.
- MidPlate: 0.6 mm inside the inner face; not a support if |u_s| < 0.6 (checked on the result).

## 5. Mesh and convergence
TET10, 2D mesh extruded in layers. Zone of radius 1.6 round the channel middle: h 0.4 / 0.2 / 0.1 mm with 2 / 4 / 8
layers (halved twice, in plane and through the thickness). Outside, the size grows 0.3 per mm up to 1.0 mm and is not
halved: a full halving gives 0.85–1.4 M dof at level 2, and nothing is read there except the spacer-edge value.

FE checks (tests): plain strip L 20, b 5, t 1.9: face stress at mid-span 0.9982 → 0.9998 of 6Px/(bt²) when h halves,
tip 0.984 → 0.986 of PL³/3EI; TET10 patch test exact; load resultant exact; stress independent of the aluminium E;
linear in the load.

## 6. Results
(to fill from the JSON: convergence table, peak and location per level, the cases, SF per material, fatigue)

Level 0 and 1 at E 35 (rear stop), for orientation:

| Seat | Level | dof | VM notch peak MPa | VM outside the bearing footprint | max principal |
|---|---|---|---|---|---|
| channel bottom | 0 | 42 945 | 277.9 | 190.5 | 136.2 |
| channel bottom | 1 | 83 754 | 394.5 | 267.0 | 258.4 |
| no sliding | 0 | 42 945 | 377.4 | 283.2 | 138.8 |
| no sliding | 1 | 83 754 | 473.6 | 397.5 | 152.5 |

## 7. Geometry alternatives inside the y stack (if neither material passes)
Excluded by Gabriel: a spacer between the plates at string height, a raised seat. Candidates:
- A. Edge break R0.5 on the notch's outer edge. The cord wraps a radius instead of a corner: bearing p ≈ Tp/(r b).
  The kink moves inward by r (CAD-11 rule: centre on the edge's centre of curvature), which lowers the hook force
  (STR-09: about 14 N per mm of kink y).
- B. Edge break R1.0 (about half the thickness), same effect, larger.
- The FE's footprint sensitivity (d = w = 0.25 … 1.9) is the stand-in for these until the CAD has the round.
