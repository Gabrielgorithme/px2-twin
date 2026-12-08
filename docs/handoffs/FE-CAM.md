# FE-CAM: CalculiX FE of the cam on its real radii (latched, 154 gr shot peak, dry fire)

Frame B, mm, N, MPa. Geometry `docs/fe/inputs/LeftCam.step` (CAD-FIX export with Fillet4), 7075-T6 (`E 71.7 GPa`, `nu 0.33`, `Sy 503 MPa`, rows.json). Stresses are **simulated** on **assumed** material and support models; volumes and COM are **measured** from the CAD. No CAD file was edited. Runner `docs/fe/cam/run_fe_cam.py`, results `docs/fe/cam/results.json`, tests `tests/test_fe_cam.py`.

Run 3 rework (this version) fixes the three blockers of the last audit:
1. The whole loaded H1 boss root fillet arc (part x = -10.8..-4.2 mm, z = 0 R11 sharp corner excluded) and the whole post root arc are refined by a tube size field (`h 0.055 -> 0.03 mm`); `peak_in` covers both arcs. Every linear peak now sits at `h_at_peak 0.031-0.042 mm` with `|change| <= 3.2 %`.
2. The primary wrap is loaded arc by arc on the real track (post tangent -> R10 dead-end corner -> R33 -> R6 -> R8), so the strings' torque matches the sims' `Mp + Ms` to `<= 1.8 %` of `Mp`; at latched the strings give `M_z = -92 N·mm` against `Mp = -5204 N·mm` (static `M_z ~ 0`).
3. The bore is a **true frictionless radial pin** (`fix cyl x` on the Ø10 bore only), plus a small anti-rotation lock (`cyl y`, 1.6 mm patch on the outer z = 0 flat, 25 mm from the axle) and an axial point lock. In shot and dry fire the unbalanced string torque spins the cam up: it is reacted by a D'Alembert angular-acceleration body force (`fe.rot_inertia`, zero net force, torque `-(Mp + Ms)`), not by the bore. Moment equilibrium about the axle closes to `<= 0.05 %` in every case and the anti-rotation lock carries `<= 1.3 %` of `Mp`.

## Plain summary (for Gabriel)

- **Latched at full draw the cam is comfortable**: 189 MPa at the H1 boss root (margin 2.66 at E 35, 2.32 at E 40).
- **The 154 gr shot at E 35 just passes**: H1 boss root 498 MPa (margin 1.01, p2_sized loads). With BAL-04's `p2_pick` loads (Tp 679 / Ts 1311 N) the same spot scales to 525 MPa (margin 0.96): a hair over yield.
- **The 154 gr shot at E 40 with knob setting (c) yields the H1 boss root**: 725 MPa (margin 0.69); the H1 lobe next to it 584 MPa (0.86). The primary post root passes (465 MPa, 1.08).
- **Dry fire (DRY-PAST b) yields the cam at both string stiffnesses**: EA 300 kN elastic 1365 MPa at the H1 root (0.37), post root 989 MPa (0.51); elastic-plastic 7075 gives 12 883 yielded nodes, 4.3 % peak plastic strain. EA 1200 kN: 2890 MPa elastic, 46 % plastic strain (gross collapse).
- The old FE (Run 2 first pass) under-reported the H1 root by 14-16 % (429 -> 498 MPa at 154 gr E 35) because its refinement missed most of the fillet arc.
- See section 4 for the smallest change that keeps every cam function.

## 1. Geometry and mirror

- STEP volume `6170.733 mm³` vs CAD `6170.655 mm³` (`+0.0013 %`), COM `0.0001 mm` from the CAD, `0.005 mm` from the twin GLB (`px2_2026-12-04`).
- `MirrorLeftCam` is the `y = 0` reflection of `LeftCam`: CAD volume difference `0.0078 mm³`, `com_y` sum `-0.00001 mm`, GLB bbox error `0.000 mm`, median vertex mirror distance `0.000 mm`.
- **Sharp inside corner, not converging, never quoted as a stress:** the z = 0 step where the R11 disc/lug top meets the primary lobe / H1 hub flank (part `(-3.085, 11.020, 0)`, B `(-63.05, 73.70, 23.32)`) has no CAD fillet. Three densities at 154 gr E 35: `h 0.50 / 0.25 / 0.125 mm -> 325.5 / 428.8 / 570.5 MPa` (grows without limit). It is masked as `not_converged` in all field exports. (EA 1200 elastic: 3535 MPa there, same singular corner.)

## 2. Cases, equilibrium, convergence

Loads from the existing sims (never re-derived): latched and 154 gr E 35 from `p2_sized` (DrawForceSim / STR-MODEL), 154 gr E 40 from AS-SIZE-FE setting (c), dry fire from DRY-PAST (b) peaks. Each pose's own wrap directions.

| Case | Tp / Ts / axle (N) | Peak vM (MPa), spot | Two-density (`h_at_peak`) | F eq. | M_z strings vs Mp+Ms | M_z eq. | Margin 503 |
|---|---|---|---|---|---|---|---|
| `latched_E35_p2_sized` (`f42e0dc239896c8a`) | 170.6 / 490.0 / 659.6 | 189.4, H1 root | +0.27 % (0.042 mm) | 0.00 % | -92 vs 0 N·mm (1.8 % of Mp) | 0.001 % | 2.66 |
| `latched_E40_p2_sized` (x 40/35, linear) | 195.0 / 560.0 / 753.9 | 216.5, H1 root | same mesh | 0.00 % | 1.8 % | 0.001 % | 2.32 |
| `shot_154gr_E35_p2_sized` (`13c2067c4c68972d`) | 617.0 / 1245.0 / 1633.0 | 498.3, H1 root | -0.43 % (0.031 mm) | 0.05 % | -3727 vs -3860 (0.8 %) | 0.022 % | 1.01 |
| `shot_154gr_E35_post_root_conv` (`cab014b033beb6ad`) | same | 343.6, post root | +3.2 % (0.031 mm) | 0.05 % | 0.6 % | 0.022 % | 1.46 |
| `shot_154gr_E40_c` (`465d829ad574d972`) | 848.5 / 1829.8 / 2297.9 | **724.5**, H1 root | -0.35 % (0.031 mm) | 0.03 % | 0.4 % | 0.026 % | **0.69** |
| `dry_fire_EA300_b_elastic` (`dd263967c4e3d73e`) | 1756.7 / 3442.8 / 4504.8 | **1365.3**, H1 root | -0.14 % (0.031 mm) | 0.00 % | 0.05 % | 0.030 % | **0.37** |
| `dry_fire_EA300_b_plastic` (`582bda7d381ec243`) | same | max PEEQ 4.29 %, 12 883 nodes yielded | single mesh (h 0.36 mm at the PEEQ peak): **not converged**, indicative | 0.00 % | 0.2 % | 0.025 % | **yields** |
| `dry_fire_EA1200_b_elastic` (`d8ba58f759c71a1e`) | 3616.4 / 7283.7 / 9450.4 | **2889.6**, H1 root | -0.11 % (0.031 mm) | 0.00 % | 0.1 % | 0.029 % | **0.17** |
| `dry_fire_EA1200_b_plastic` (`49c64b49aea6ceed`) | same | max PEEQ 46 %, 31 511 nodes yielded | single mesh: **not converged**, indicative | 0.00 % | 0.2 % | 0.051 % | **collapse** |

Pass A is ~66-89 k nodes, 2.06 GB peak memory. Plastic cases are single-mesh (the tool's two-density check is for linear runs); their PEEQ values only say "yields, a lot" and are not quoted as converged numbers.

Bridge to BAL-04 `p2_pick` (linear, `reference_p2_pick_bridge`): latched H1 root 193.9 MPa (2.59); STR-03 rear stop Ts 640 N 247.4 MPa (2.03); 154 gr E 35 `p2_pick` post root 378.1 (1.33), **H1 root 524.7 MPa (0.96)**.

## 3. Spot by spot against `px2_twin/effort/rows.json`

154 gr E 40 (c), the design case (`comparisons_vs_rows.shot_154gr_E40_c`):

| Spot (row id) | FE MPa | In-house MPa | FE / IH | Margin FE | Margin IH |
|---|---|---|---|---|---|
| Post root R0.2 (`cam_post_root`) | 465.2 | 511.7 | 0.91 | 1.08 | 0.98 |
| Post groove (`cam_post_groove`) | 244.0 | 233.9 | 1.04 | 2.06 | 2.15 |
| Post lug (`cam_post_lug`) | 342.2 | 379.8 | 0.90 | 1.47 | 1.32 |
| **H1 boss root R0.2 (`cam_h1_boss_root`)** | **724.5** | 541.5 | **1.34** | **0.69** | 0.93 |
| H1 cable groove (`cam_h1_groove`) | 200.3 | 174.4 | 1.15 | 2.51 | 2.88 |
| Ø6.97 hole wall (`cam_h1_hole_wall`) | 185.9 | 156.5 | 1.19 | 2.71 | 3.21 |
| **H1 lobe (`cam_h1_lobe`)** | **584.3** | 404.1 | **1.45** | **0.86** | 1.25 |
| Bore bearing, |s_rr| (`cam_bore_sleeve_bearing`) | 59.3 | 34.8 | 1.70 | 8.48 | 14.4 |
| Bore bearing, vM | 75.4 | 34.8 | 2.17 | 6.67 | 14.4 |
| Bore shear-out tau_max (`cam_bore_shear_out`, 290.2) | 50.4 | 30.4 | 1.66 | 5.76 | 9.55 |
| Hub-groove wall (`cam_bore_hub_groove_wall`) | 134.0 | 108.9 | 1.23 | 3.75 | 4.62 |

The ratios FE / in-house are nearly the same in every case (the cam is linear): post root 0.91-0.93, groove 1.04-1.09, lug 0.90-0.93, H1 root 1.31-1.35, H1 groove 1.15, hole wall 1.17-1.20, H1 lobe 1.41-1.46, bearing 1.68-2.17, shear-out 1.55-1.73, hub-groove wall 0.65 (latched) / 1.23-1.30 (shot, dry). All per-case rows are in `results.json` `comparisons_vs_rows`.

**Gaps over 15 %, explained:**
- **H1 boss root (+31 to +35 %), H1 lobe (+41 to +46 %), hole wall (+17 to +20 %), H1 groove (+15 to +16 %):** the in-house row comes from an isolated H1 submodel (`cam_h1_fe_r02.json`) clamped 1 mm into the lobe and loaded by Ts only. In the full cam the 4.2 mm primary lobe the boss hangs from is itself compliant and also carries Tp around the R8 hub, so the boss root bends more. The full-arc refinement also finds the true peak (the first pass had missed 14 % of it).
- **Bore bearing (+68 to +117 %) and shear-out (+55 to +73 %):** rows.json uses uniform-thickness averages (`2F/(pi r t)`, `F/(2 wall t)`). The cam is not symmetric in z (cable layer z <= 0, primary layer z >= 0), so the pin load concentrates at one bore edge. Still margin >= 3.4 (bearing) and >= 3.1 (shear-out) up to EA 300 dry fire; 1.64 / 1.43 at EA 1200.
- **Hub-groove wall (-35 % latched, +23 to +30 % shot/dry):** the row is a fixed-fixed strip estimate; the FE wall sees the real mix of bore bearing and lobe bending, which changes with the wrap angle between latched and shot.

## 4. Failing spots: cam functions first, then the smallest change

**What the cam must keep doing** (DESIGN_LOCK §2, CAD-A):
1. Primary string track: R10 dead-end / R33 / R6 / R8 path at z_part 0.6..3.6 (draw-force curve), solid R4.0 primary post (fixture rule).
2. Cable track: R11 disc groove (z_part -3.6..-0.6) and the H1 cable-eye boss R8 that the looped cable eye goes over; 1.45 mm free-cable clearance at the lug.
3. Machining fixtures: Ø10 bore (>= Ø10) and the Ø6.97 H1 through-hole (>= Ø6).
4. z envelope [-4.2, +4.2] (0.38 mm to ExtLimbClamp at z_B 27.9).
5. Mass 17.34 g / Izz 6557 g·mm² feeding the shot dynamics.

FIXES_PLACEHOLDER

## 5. Twin fields (`data/fe_fields/`, format v1.1)

Registered in `data/fe_fields/manifest.d/FE-CAM.json` (built by `docs/fe/cam/register_fields.py` from `results.json`), exported with `python -m tools.fe export-all` onto mesh set `px2_2026-12-04` (the default on main; `px2_2026-12-07_final` is not on main yet) for `LeftCam#1` and `MirrorLeftCam#1` (y = 0 reflection):
- `latched_E35_p2_sized` (`case_group latched`, linear on Ts_N, ratio_check Tp/Ts 0.348 tol 0.15): twin peak 170.3 vs FE 189.4 MPa;
- `shot_154gr_E35_p2_sized` (`shot_peak`, linear on Ts_N, ratio_check Tp/Ts 0.496): twin peak 437.3 vs FE 498.3 MPa;
- `dry_fire_EA300_b_plastic` (`dry_fire`, scaling none): twin 540.6 vs FE 572.5 MPa.
The twin GLB has 11.6 k vertices on the cam, so the R0.2 fillet peaks read 6-12 % low on the twin's own vertices; the FE numbers above are the ones to use. All three mask the z = 0 sharp corner as `not_converged`.

## Decisions

1. **Merged main's `tools/fe` and grafted only `fe.rot_inertia`** (plus the optional `second_order_linear` / `high_order_optimize` / `mesh_threads` case keys, which stay out of the cache key when unused). Alternative: keep this branch's older tools/fe changes (sub-facet peak projection, transformed CLOADs). Main's versions supersede them; the cam loads never touch fixed nodes, so the transformed-CLOAD fix is not needed here.
2. **Spin-up torque as a D'Alembert body force, not a bore lock.** In shot and dry fire the strings' torque `Mp + Ms` is not zero and the cam accelerates; a bore that also held tangential motion (the old `fix cyl x, y`) is not a frictionless pin and over-stated bore shear-out by ~30 %. The angular-acceleration body force (`fe.rot_inertia`, zero net force) is the physical reaction; the small anti-rotation lock away from the bore only removes the rigid-body mode (<= 1.3 % of Mp).
3. **Cam fields without the FE display mesh (`display_mesh: false`).** main's exporter checks the FE boundary area against the twin within 0.5 %; the cam's straight-edged far field (global h 2.5 mm) is 1.09 % smaller. Re-meshing every case finer in the far field would re-run all nine solves for a display overlay; the fields on the twin's own vertices are complete and checked, so the overlay is skipped and the check is left as it is.
4. **`p2_sized` loads as the FE baseline, bridged linearly to `p2_pick`** (STR-MODEL merged; the cam is linear up to yield).
5. **The 154 gr E 40 (c) and dry-fire verdicts are reported, not decided:** whether to keep knob setting (c), adopt a cam change or add a dry-fire stop is Gabriel's (DESIGN_LOCK §0/§2); this task only gives the numbers.
