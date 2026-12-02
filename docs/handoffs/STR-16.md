# STR-16 handoff: PlateSliderV3 notch under the rear-stop side load

Full write-up: `docs/strings/plate_slider_notch.md`. Numbers: `docs/strings/plate_slider_notch_metrics.json` (plate as
drawn, sharp edge) and `docs/strings/plate_slider_notch_round_metrics.json` (with the edge round). Code:
`px2_twin/sims/carriage_statics/plate_notch_{geom,fe,round}.py`, `fe_tet10.py`, tests in `test_plate_notch_fe.py`.
Stresses `simulated` (linear TET10 FE), loads `simulated` (STR-12), material data and cord contact `assumed`.

## Verdict
- **Sharp edge (today's CAD): fails.** Peak VM 510 MPa at E 40 and 518 MPa at E 35 × 600/517 (level 2, no-sliding
  seat). It cannot be converged because it is the cord's bearing on a 90° corner: 1017 → 270 MPa as the assumed
  footprint goes from 0.25 to 1.9 mm. 6061-T6 fails everywhere; 7075-T6 SF 0.97–0.99 at E 40 and at the overload.
- **R1.5 round on the outer notch edge: passes in 7075-T6, converged.** E 40 peak 226.9 / 234.7 MPa (two seats).
  Levels 0/1/2 move by ≤ 1 %, and the last halving by −0.1 / +0.3 %. Worst case (E 35 × 600/517): 238.3 MPa, so
  SF 2.11 against 503 MPa and 1.91 against B209's 455. Fatigue at 10⁵, R 0, machined: SF 1.25 (SWT) / 1.29
  (Goodman). In 6061-T6 the same plate has SF 1.01 static and fails in fatigue.
- **Minimum edge break R1.5.** R1.0 and R0.5 do not converge (the peak rises 13–17 % on the last halving and stays
  on the bearing band). STR-15's saddle R ≥ 3 does not fit in a 1.9 mm plate and is not needed for the plate. It
  remains STR-15's preference for the cord's D/d.
- **SliderSpacer must change to 7075-T6.** The plate pivots on the strut's rear-lower edge. At E 40 the strut takes
  1256 N over about 3.8 mm² and the M3 takes 945 N in tension, against a 310 N side load. Mean bearing 333 MPa at
  E 40, 338 MPa at the worst case. That gives 6061-T6 SF 0.71: the edge yields at every rear-stop hit from E 35.
  7075-T6 gives SF 1.49.

## CAD table (for the CAD task; nothing was edited in SolidWorks by STR-16)
Plate frame C (CAD-11): rear pin C(0, 0); notch lower arc centre C(−2.6559, 18.6693), upper arc centre
C(−3.0253, 20.7268), both R1.5; forward wall normal (0.9843, 0.1767). Outer face = the face at |y| 10.0 (s 1.9).

| # | Part | What | Value | Why (number) |
|---|---|---|---|---|
| 1 | `PlateSliderV3` | Fillet on the outer-face edge of the notch (lower R1.5 arc, forward wall, upper R1.5 arc; tangent chain) | **R1.5** (minimum; was sharp 90°) | sharp edge: 510–518 MPa, not converged. R1.5: 238 MPa worst case, converged |
| 2 | `PlateSliderV3_M` | Same fillet. It is a derived mirror part, so it should inherit #1; check | R1.5 | as #1 |
| 3 | `PlateSliderV3`, `_M` | Material | 7075-T6 (CAD-14, already set): **keep, required** | 6061-T6 static SF 1.01, fails fatigue |
| 4 | `SliderSpacer` | Material | **6061-T6 → 7075-T6** | edge bearing 338 MPa: SF 0.71 in 6061, 1.49 in 7075 |
| 5 | `SliderSpacer` | Geometry: none. It is derived from PlateSliderV3 (in-context Stock, CAD-14), so check that #1 does not reach it | unchanged | — |

The FE modelled the round from −70° on the lower arc to +60° on the upper arc. Moving the lower run-out to −60° or
−80° changes the peak by +0.0 % / +0.3 % (227.1 / 227.8 against 227.1 MPa, level 1): negligible, checked. A fillet over the whole edge chain covers it.

## Open, not done here
- Loads are kept at STR-12's values. The round moves the cord's kink inward by up to 1.5 mm, which lowers the hook
  force (STR-09: about 14 N/mm). That credit is not taken, and the kink after the round is not solved (STR-15 noted it).
- M3 preload is not modelled (zero). A preload above about 1 kN closes more of the strut outline and lowers the edge
  bearing.
