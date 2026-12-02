# PlateSliderV3 notch under the rear-stop side load: plate FE (STR-16)

Two studies. `plate_notch_fe` is the plate as the CAD has it today, with a sharp 90° outer notch edge:
`python -m px2_twin.sims.carriage_statics.plate_notch_fe --workers 4` writes `plate_slider_notch_metrics.json`.
`plate_notch_round` is the same plate with a round of radius r cut along the notch's outer edge (STR-15's edge break,
r 0.5 / 1.0 / 1.5): `python -m px2_twin.sims.carriage_statics.plate_notch_round --workers 4` writes
`plate_slider_notch_round_metrics.json`. `--summarise-only` rebuilds either summary from its JSON. Needs `triangle`,
`gmsh` and `pypardiso` (`pyproject.toml`, extra `fe`; `pyamg` where Windows allows it).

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

The rounded plate (§7) is meshed free in gmsh (OpenCASCADE body, TET10): h 0.4 / 0.2 / 0.1 mm on the round in every
direction (so also through the thickness), growing 0.3 per mm up to 1.0 mm; 2 h within 0.6 mm of the SliderSpacer's
rear and lower edges. 57 k / 139 k / 638 k dof for R1.5. Large solves use MKL PARDISO, because pyamg's DLL is blocked
by Windows Application Control on MSI. The strip checks pass with either solver.

## 6. Results: the plate as drawn (sharp outer notch edge)
Peak von Mises in the notch zone (radius 3.5 round the channel). 7075-T6 and 6061-T6 give the same stress (linear,
independent of E). E 35 rear stop, simulated:

| Seat | Level (h zone mm, layers) | dof | VM notch peak MPa | VM outside the bearing footprint | max principal |
|---|---|---|---|---|---|
| channel bottom | 0 (0.4, 2) | 42 945 | 277.9 | 190.5 | 136.2 |
| channel bottom | 1 (0.2, 4) | 83 754 | 394.5 | 267.0 | 258.4 |
| channel bottom | 2 (0.1, 8) | 246 279 | 384.9 | 297.6 | 204.2 |
| no sliding | 0 | 42 945 | 377.4 | 283.2 | 138.8 |
| no sliding | 1 | 83 754 | 473.6 | 397.5 | 152.5 |
| no sliding | 2 | 246 279 | 446.6 | 446.6 | 180.0 |

Every case at level 2, scaled from the E 40 solve by |F|. The scaling was checked against the direct E 35 solve
(0.01 %) and full draw (≤ 1.5 %):

| Case | channel bottom MPa | no sliding MPa | SF 6061-T6 (240) | SF 7075-T6 (503) |
|---|---|---|---|---|
| E 30 rear stop | 329.9 | 382.8 | 0.63–0.73 | 1.31–1.52 |
| E 35 rear stop | 384.9 | 446.6 | 0.54–0.62 | 1.13–1.31 |
| E 40 rear stop | 439.9 | 510.4 | 0.47–0.55 | **0.99**–1.14 |
| E 35 full draw | 360.9 | 418.7 | 0.57–0.66 | 1.20–1.39 |
| 600 N on the hooks | 377.8 | 438.4 | 0.55–0.64 | 1.15–1.33 |
| E 35 rear stop × 600/517 | 446.7 | 518.3 | 0.46–0.54 | **0.97**–1.13 |

**The sharp edge is not a sound design in either alloy.**
- 6061-T6 fails every case.
- 7075-T6 fails the no-sliding seat at E 40 and at the overload. Against the B209 plate minimum of 455 MPa it fails
  from E 35.
- The number is not a property of the plate. The peak sits at the corner of the cord's assumed bearing footprint on
  the edge. When that footprint d = w goes 0.25 → 0.5 → 1.0 → 1.9 mm, the peak moves 1017 → 541 → 284 → 270 MPa
  (no sliding, E 40, level 1). The value outside the footprint still rises 11–12 % on the last halving.

A cord on a 90° edge has no defined footprint, so this stress cannot be converged by meshing: only the geometry can
fix it. Other checks (level 1, E 40):
- x load alone 810 MPa, side load alone 621, both together 541 (they partly cancel).
- SliderSpacer bonded instead of contact: 540.2 against 541.3. The support model does not matter at the notch.

STR-12's hand bracket (225–450 MPa at E 35, 257–515 at E 40) is replaced by these numbers and by §7.

## 7. Results: the edge round (STR-15's edge break) and the minimum radius
The round is real geometry: the §2 section, with its outer notch edge rounded to r from −70° on the lower arc to
+60° on the upper arc. The cord wraps the round. The model is a uniform pressure over the cord's turn
φ_w = 2 atan(side/x) = 83.1° (E 40), resolved exactly into the STR-12 components.

Loads stay at STR-12's values. The round also moves the kink inward by up to r, which lowers the hook force (STR-09:
about 14 N per mm of kink y). That credit is **not** taken.

Peak VM in the notch zone, E 40 rear stop, levels 0 / 1 / 2 (h on the round 0.4 / 0.2 / 0.1 mm), simulated:

| r mm | Seat | dof L0 / L1 / L2 | L0 | L1 | L2 | last halving | verdict |
|---|---|---|---|---|---|---|---|
| 0.5 | channel bottom | 49 k / 78 k / 219 k | 373.9 | 433.9 | 505.4 | +16.5 % | not converged (rising) |
| 0.5 | no sliding | same | 526.3 | 506.5 | 537.7 | +6.2 % | not converged |
| 1.0 | channel bottom | 53 k / 105 k / 392 k | 217.1 | 265.9 | 300.1 | +12.8 % | not converged (rising) |
| 1.0 | no sliding | same | 259.8 | 260.5 | 278.0 | +6.7 % | not converged |
| **1.5** | channel bottom | 57 k / 139 k / 638 k | 224.4 | 227.1 | **226.9** | −0.1 % | **converged** |
| **1.5** | no sliding | same | 235.7 | 234.0 | **234.7** | +0.3 % | **converged** |

With R1.5 the peak leaves the cord's bearing. It sits on the inner face (s 0) beside the notch, at C(−0.22, 18.54)
and C(−0.65, 19.67): that is plate bending round the strut, a real stress that converges. With R0.5 and R1.0 the peak
stays on the bearing band of the round and keeps rising with the mesh. That is contact stress on a small radius,
with a 0.9–1.4 mm land between the round and the inner face.

R1.5, every case scaled from the level-2 E 40 solves by |F|. Full-draw direction checked by a direct level-2 solve:
E 35 full draw, no-sliding seat, solved directly at 192.3 MPa against 192.5 scaled (+0.08 %).

| Case | scale | VM channel bottom MPa | VM no sliding MPa | max principal MPa | SF 6061-T6 (240) | SF 7075-T6 (503) | SF 7075 vs B209 455 |
|---|---|---|---|---|---|---|---|
| E 30 rear stop | 0.750 | 170.1 | 176.0 | 179.3 | 1.36 | 2.86 | 2.59 |
| E 35 rear stop | 0.875 | 198.5 | 205.3 | 209.2 | 1.17 | 2.45 | 2.22 |
| E 40 rear stop | 1.000 | 226.9 | 234.7 | 239.0 | **1.02** | 2.14 | 1.94 |
| E 35 full draw | 0.820 | 186.1 | 192.5 | 196.1 | 1.25 | 2.61 | 2.36 |
| E 40 full draw | 0.938 | 212.7 | 220.0 | 224.1 | 1.09 | 2.29 | 2.07 |
| 600 N on the hooks | 0.859 | 194.8 | 201.6 | 205.3 | 1.19 | 2.50 | 2.26 |
| E 35 rear stop × 600/517 | 1.016 | 230.4 | 238.3 | 242.7 | **1.01** | **2.11** | 1.91 |

**Fatigue, 7075-T6.** 10⁵ cycles at R 0 (each shot loads and unloads the notch), on the worst-case max principal of
242.7 MPa. Allowable σ_max:
- smooth: 361.9 (SWT) / 353.6 (Goodman), SF 1.49 / 1.46;
- with the machined-surface factor ka 0.838: 303.4 / 312.1, **SF 1.25 / 1.29**.

Basquin σ'f 1466 MPa, b −0.143 (Dowling); all `assumed`.

**6061-T6** has 1–2 % static margin at E 40 and at the overload. At 10⁵ cycles R 0 it would need σ_ar ≈ 200 MPa
(Goodman, Su 290) against roughly 150–170 MPa for smooth 6061-T6 (handbook S-N, `assumed`). It fails in fatigue.

Sensitivity of the R1.5 result (level 1, against its level-1 row; simulated):

| Input (nominal, real range) | VM peak MPa | change | max principal | verdict |
|---|---|---|---|---|
| cord contact on the forward wall, no-sliding seat (1.0 mm, assumed): 0.5 mm | 355.9 | +52 % | 270.0 | governs, see below |
| same: 2.0 mm | 181.6 | −22 % | 181.3 | — |
| round's run-out on the lower arc (−70°): −60° | 227.1 | +0.0 % | 189.9 | negligible, checked |
| same: −80° | 227.8 | +0.3 % | — | negligible, checked |
| strut bonded instead of contact (channel bottom) | 215.9 | −4.9 % | 181.4 | contact is the conservative case |

The cord's contact length on the wall is the one input that matters.
- **Nominal 1.0 mm is conservative.** STR-15 took 3 mm for the same cord.
- **0.5 mm is not a physical case:** it puts about 470 N / (0.5 × 1.9 mm) ≈ 490 MPa of bearing on a fibre cord.
- Even so, R1.5 in 7075-T6 still passes at 0.5 mm. Worst case 361 MPa gives SF 1.39 (1.26 against 455). The max
  principal of 274 MPa gives fatigue SF 1.11 / 1.14 machined.

**Minimum edge break: R1.5 on the outer notch edge, in 7075-T6.**
- R1.0 and R0.5 give no converged stress, and their trend is above the R1.5 value.
- STR-15's saddle R ≥ 3 cannot be cut in the 1.9 mm plate (it needs y room outside the plate) and is not needed for
  the plate's strength. It stays STR-15's preference for the cord's life (D/d), not for the plate.

## 8. SliderSpacer (6061-T6 today): does it carry the side load?
The side load does go through the strut, but not spread over its 23.5 mm² outline. The plate pivots on the strut's
rear-lower edge and the M3 screw holds the other side. At E 40 (R1.5, levels 0 / 1 / 2):

| Seat | contact area mm² | strut reaction N | M3 reaction N | mean bearing on the contact MPa |
|---|---|---|---|---|
| channel bottom | 3.34 / 3.58 / 3.77 | 1164 / 1243 / 1256 | −857 / −932 / −945 | 348.5 / 347.2 / **333.2** |
| no sliding | 3.34 / 3.62 / 3.78 | 1018 / 1081 / 1095 | −708 / −770 / −785 | 304.6 / 298.7 / 289.4 |

- The strut takes about 4× the 310 N side load (a lever), and the M3 about 3× in tension.
- The mean bearing on the active strip converges within 4 %. The peak face pressure, and the plate's VM at the strut
  corner (300 → 460 → 780 MPa), are a rigid-punch corner singularity and are not judged.
- Bonded strut (a joint clamped hard): the strut still nets 921 N and the M3 597 N, so the lever is real.
- Worst case (E 35 × 600/517): mean bearing **338 MPa**.

**Verdict on the strut and the screw:**
- **6061-T6 strut: SF 240/338 = 0.71. It does not carry the side load elastically.** Its rear-lower edge yields at
  every rear-stop hit from E 35 up (E 35: 292 MPa, SF 0.82). Bedding-in of that edge relaxes the M3 clamp.
- **It must change: SliderSpacer to 7075-T6**, SF 503/338 = **1.49** (1.35 against 455). The plate side of the same
  contact is already 7075-T6 (CAD-14), with the same SF 1.49.
- This is with a rigid strut and no preload. An elastic strut spreads the contact, so 333 MPa is an upper value. A
  6061 strut would still need the mean to fall by a third to reach SF 1, with nothing left for 10⁵ hits.
- **M3 in the plate's tapped hole:** 960 N tension at the worst case (simulated). Over the 5.03 mm² stress area that
  is 191 MPa (class 8.8 proof 580, A2-70 yield 450: SF ≥ 2.3).
- **Thread stripping** in 1.9 mm of plate (≈ 3.8 threads, shear area ≈ 10.5 mm²): 91 MPa against 7075-T6 shear yield
  ≈ 290 MPa, SF 3.2. Screw preload is not modelled (`assumed` zero).
- **MidPlate:** the inner face moves at most 0.175 mm toward it (E 40), inside the 0.6 mm gap, so it never takes load.

## 9. What changes (CAD table: `docs/handoffs/STR-16.md`)
1. PlateSliderV3 and its mirror: R1.5 round on the outer notch edge along the cord-bearing contour.
2. PlateSliderV3: 7075-T6 (CAD-14, already set) is confirmed and required.
3. SliderSpacer: 6061-T6 → 7075-T6.
