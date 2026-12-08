# FE-TRIG — latch FE in CalculiX on the real radii (nut, sear, pins, trigger)

**Plain summary (for Gabriel).** The latch was checked in 3D solid FE on Winder at 517 N and 600 N, with the ordered D2 nut STEP unchanged. Every number below is `simulated` unless marked otherwise.
- **Nut (D2, >= 58 HRC):** the riser fillet carries the most tension: 518.0 MPa at 600 N (allowable 1000 MPa, u = 0.52) and 446.3 MPa at 517 N (Goodman 763.5 MPa, u = 0.58). The pull-away pose raises the tip to 284.8 MPa and leaves the riser at 516.4 MPa.
- **Nut–sear contact (allowable 3000 MPa):** the real contact matches Hertz within 1–3 % inside |y| <= 3.0 mm at every load and tilt. The worst case, 1.3 mrad tilt at 600 N, is 2897.8 MPa (margin 3.4 %). Within 0.11 mm of the sharp 0.10 × 45° edge break it reaches 3045 MPa, and at the crease itself the FE value has no limit (it keeps rising as the mesh is refined, so it is not quoted as a stress). A 0.1–0.2 mm blend on that edge break would remove it. That is a finishing note for the nut, not a change.
- **Sear (4140 Q&T, Sy 655 MPa):** the upper cheek peaks at 469.2 MPa (u = 0.72). The pivot bore, with the pin in real contact, reaches 527.9 MPa inside the cheek bore (u = 0.81). That is the closest any sear spot comes to yield, and it is still under it. Where the cheek bore meets the plate face, the value keeps climbing as the mesh is refined (581 → 635.6 MPa). That is an edge singularity of a sharp bore edge under contact, so it is not quoted as a stress. A 0.2 mm edge break on the cheek bores, a normal deburr, would remove it.
- **Pins:** the nose dowel converges at 358.6 MPa (allowable 1200 MPa, u = 0.30). The sear pivot pin and the roller axle have not converged yet; every density so far is under 400 MPa, against TRIG-HW's hand bound of 834.6 MPa.
- **Trigger (7075-T6, Sy 503 MPa) and release block (1000 MPa):** the governing peak is at the trigger neck, 200.0 MPa (u = 0.40, converged −0.40 %). The service model now applies the latch-sim force exactly. The rear hold carries only 0.52 N, equilibrium closes to 0.000 %, and the model uses 2.83 GB. The secondary trigger peaks are not converged yet (pocket K-fillet ~77–92 MPa, block hole 198.6 MPa at +5.7 %, pivot pin, halves bore), all at u <= 0.2; see ## Next steps.
- **Nothing fails** among the converged spots. No CAD change is proposed. Some secondary nut spots are not converged yet (latched catch face, tip, nut pin; see Table 2 notes); none of them governs.

**Status: continue.** The governing spots are converged and synced with the JSONs: nut riser, nut–sear contact, sear cheek, sear cheek bore (under 3 GB), and trigger neck. The trigger service model has been rebuilt to the audit's load, hold and memory requirements. Still open (## Next steps): the secondary trigger peaks and the three trigger twin fields; the sear pivot pin, roller axle and centre-plate bore; the secondary nut spots (latched catch face, tip, nut pin); and the dowel-bound assembly.

---

## 1. Geometry and frozen inputs

| Part / solid | Source | Check |
| --- | --- | --- |
| `NutV2#1` (ordered D2 nut, **unchanged**) | `docs/fe/inputs/PX2_TriggerNut_D2-steel.step` | SHA-256 `26183262b974b765f7555e08bdeffcbc21c23fff48278a43d63b650b4b55c45b` (tested) |
| nose dowel 3x10 | `docs/fe/inputs/3x10 Dowel.step` | B(−192.1337, 0, 15.1907), tilt 0 / 0.69 / 1.3 mrad |
| `Sear#1`, `SearRollerAxle#1` | OCC 3-plate CAD-D2 + Ø1.5 lock pin (`docs/fe/trig/geom.py`) | surface area 1020 mm² vs 1066 mm² on the twin GLB (−4.3 %): the field uses the twin-vertex map, not the display mesh |
| `TriggerLeft#1`, `TriggerRight#1` | `TriggerLeft.step`, `TriggerRight.step` | GLB AABB |
| `TriggerReleaseBlock#1` | CAD-D3 profile (`docs/cad/CAD-D3/trigger_d3_entities.json`) | seated on pocket floor / end wall (TRIG-MFG) |
| pivot pins #1..3 | Ø3 × 24 at the CAD-D4 pivots | ISO 8734 steel, E 210 GPa, Sy 1200 MPa |

Loads come from the latch sim (`docs/fe/trig/loads.py`, TRIG-FIX): 600 N μ 0.30 N_ns 1012.4 N / N_st 380.3 N; 600 N μ 0.15, 517 N μ 0.30 and 0.15 likewise. All solves ran on Winder.

## 2. Equilibrium, displacement, memory and two-density checks

Every row is read from the committed result JSONs in `docs/fe/trig/` (`nut_results.json`, `contact_results.json`, `sear_results.json`, `trigger_results.json`).

| Sub-model / case | `fe_cache` key | Nodes / C3D10 | Winder RAM / CCX time | Eq. error | Max \|u\| (mm) | Two-density check / note |
| --- | --- | --- | --- | --- | --- | --- |
| Nut `600_mu030_coarse` | `e736432bab008a41` | 27,345 / 15,288 | 0.90 GB / 186.4 s | 0.000 % | 0.0676 | coarse pass of the check below |
| Nut `600_mu030` | `719b569211589c03` | 34,474 / 19,949 | 1.30 GB / 434.3 s | 0.000 % | 0.0717 | two-density smooth fields (h_riser 0.50 -> 0.26 mm): s1 499.7 -> 518.0 MPa (+3.5 %), vm 424.5 -> 453.7 MPa (+6.4 % raw, +3.0 % per N_ns) |
| Nut `600_mu015` | `e51fa52ad2f8c301` | 34,465 / 19,941 | 1.28 GB / 190.9 s | 0.000 % | 0.0690 | single mesh (fine density of 600_mu030), nonlinear contact re-solve, N_ns 985.6 N |
| Nut `517_mu030` | `6d201909ab7bce22` | 34,511 / 19,970 | 1.27 GB / 187.3 s | 0.000 % | 0.0620 | single mesh (fine density of 600_mu030), nonlinear contact re-solve, N_ns 898.7 N |
| Nut `517_mu015` | `b3e1ccfdd0a8bcd4` | 34,825 / 20,171 | 1.32 GB / 80.4 s | 0.000 % | 0.0602 | single mesh (fine density of 600_mu030), nonlinear contact re-solve, N_ns 849.2 N |
| Nut `600_mu030_pullaway_coarse` | `4659e5ec1939c1cf` | 26,955 / 15,049 | 0.88 GB / 63.3 s | 0.000 % | 0.0668 | coarse pass of the check below |
| Nut `600_mu030_pullaway` | `71f2a12fb798e851` | 33,592 / 19,404 | 1.23 GB / 99.2 s | 0.000 % | 0.0706 | two-density smooth fields (h_riser 0.50 -> 0.26 mm): s1 502.9 -> 516.4 MPa (+2.6 %), vm 428.3 -> 453.8 MPa (+5.6 % raw, +2.6 % per N_ns) |
| Nut `pin_contact_600_mu030` | `e311fc1757d20611` | 27,406 / 15,339 | 0.79 GB / 227.4 s | 0.000 % | 0.0678 | sensitivity, N_ns 957.4 N |
| Nut `zeroslip_600_mu030` | `26ac47cd6d1f7d6a` | 33,777 / 19,406 | 1.15 GB / 163.4 s | 0.000 % | 0.0470 | sensitivity, N_ns 755.7 N |
| Nut `pin_y40_600_mu030` | `b1182839aeb07dbd` | 34,710 / 20,106 | 1.31 GB / 84.7 s | 0.000 % | 0.0766 | sensitivity, N_ns 1043.1 N |
| Contact `600_mu030_0mrad_coarse` | `8438848606d579b3` | 16,414 / 9,828 | 0.89 GB / 300.1 s | 0.000 % | 0.0082 | N_ns 1016.2 / target 1012.4 N |
| Contact `600_mu030_0mrad_fine` | `0089a6c59a8e19c6` | 20,905 / 12,927 | 1.20 GB / 93.1 s | 0.000 % | 0.0082 | N_ns 1002.9 / target 1012.4 N |
| Contact `600_mu015_0mrad` | `f61f5cf532e30704` | 20,989 / 12,974 | 1.23 GB / 94.1 s | 0.000 % | 0.0079 | N_ns 943.1 / target 959.3 N |
| Contact `517_mu030_0mrad` | `632e49dbb84f51f6` | 20,905 / 12,927 | 1.21 GB / 92.7 s | 0.000 % | 0.0076 | N_ns 865.7 / target 872.3 N |
| Contact `517_mu015_0mrad` | `81bb38d170cf6ccb` | 20,916 / 12,937 | 1.22 GB / 94.5 s | 0.000 % | 0.0074 | N_ns 818.5 / target 826.6 N |
| Contact `600_mu030_0p69mrad` | `e6699406c40207be` | 12,865 / 7,703 | 0.66 GB / 49.0 s | 0.000 % | 0.0100 | N_ns 1011.6 / target 1012.4 N |
| Contact `600_mu030_1p3mrad_coarse` | `488d9f8b30cef3bd` | 11,156 / 6,512 | 0.55 GB / 40.1 s | 0.000 % | 0.0116 | N_ns 983.1 / target 1012.4 N |
| Contact `600_mu030_1p3mrad` | `d42183b0b84cfc7b` | 12,920 / 7,716 | 0.67 GB / 49.9 s | 0.000 % | 0.0116 | N_ns 983.0 / target 1012.4 N |
| Contact `517_mu030_1p3mrad` | `0f58130a3b24f265` | 12,909 / 7,714 | 0.65 GB / 48.3 s | 0.000 % | 0.0108 | N_ns 824.1 / target 872.3 N |
| Sear `600_mu030_coarse` | `40e5146ba7b4e91e` | 18,772 / 10,140 | 0.34 GB / 3.0 s | 0.000 % | 0.0660 | density pass |
| Sear `600_mu030` | `6a1c3cb035f6b4c5` | 29,730 / 17,707 | 0.58 GB / 5.1 s | 0.000 % | 0.0694 | two-density smooth fields (29730 mid -> 77648 fine, h_lock/h_cheek 0.28 -> 0.14 mm): upper cheek 447.6 -> 469.2 MPa (+4.60 %); center plate 299.5 -> 307.8 MPa (+2.70 %) |
| Sear `600_mu030_fine` | `5a4516362bb60960` | 77,648 / 52,505 | 2.15 GB / 23.6 s | 0.000 % | 0.0644 | density pass |
| Sear `600_mu015` | `4d1a72be2f98db77` | 29,709 / 17,679 | 0.58 GB / 5.2 s | 0.000 % | 0.0646 | mid density, linear |
| Sear `517_mu030` | `d4d89d6f1896bc48` | 29,835 / 17,704 | 0.58 GB / 5.5 s | 0.000 % | 0.0630 | mid density, linear |
| Sear `517_mu015` | `d3846c8b56440234` | 29,835 / 17,704 | 0.58 GB / 5.1 s | 0.000 % | 0.0579 | mid density, linear |
| Sear `pin_y60_600_mu030` | `564716a3510834ca` | 29,835 / 17,704 | 0.60 GB / 5.4 s | 0.000 % | 0.0736 | sensitivity |
| Sear `pin_contact_600_mu030_coarse` | `74fb88855c654a9d` | 33,981 / 19,634 | 0.91 GB / 154.5 s | 0.000 % | 0.0609 | sensitivity |
| Sear `pin_contact_600_mu030` | `c049025af012a287` | 57,934 / 35,403 | 2.20 GB / 577.0 s | 0.000 % | 0.0595 | two-density pin_contact bore on the +y side (33981 nodes, h_bore 0.48 -> 57934 nodes, h_bore 0.24 on +y): cheek interior 549.3 -> 527.9 MPa (-4.05 %); centre interior 223.6 -> 211.8 MPa (-5.57 %) |
| Sear `pin_contact_600_mu030_fullfine_over3GB` | `bee863420846f625` | 89,868 / 56,063 | 4.03 GB / 1318.9 s | 0.000 % | 0.0594 | sensitivity |
| Trigger `service_600_mu030_coarse` | `cc677a2f68caf051` | 77,752 / 42,564 | 1.44 GB / 17.2 s | 0.515 % | 0.0385 | coarse pass; FIX1 -0.85 N |
| Trigger `service_600_mu030` | `fee6cff77ef5c0de` | 111,071 / 63,737 | 2.83 GB / 35.4 s | 0.000 % | 0.0390 | two-density smooth fields (h_pocket 0.56 -> 0.28 mm, h_bore 1.2 -> 0.6 mm): neck 200.8 -> 200.0 MPa (-0.40 %); K-fillet 80.0 -> 92.2 MPa (+13.23 %); block 187.3 -> 198.6 MPa (+5.69 %); FIX1 +0.52 N |
| Trigger `service_600_mu015` | `f98f21929436bdd2` | 110,540 / 63,318 | 2.85 GB / 35.7 s | 0.000 % | 0.0357 | fine density; FIX1 +0.42 N |
| Trigger `service_517_mu030` | `1053994eae3819d1` | 110,607 / 63,359 | 2.81 GB / 36.0 s | 0.000 % | 0.0336 | fine density; FIX1 +0.43 N |
| Trigger `service_517_mu015` | `d766e57ee015764a` | 110,649 / 63,389 | 2.82 GB / 33.8 s | 0.000 % | 0.0308 | fine density; FIX1 +0.39 N |
| Trigger `service_pin_y60_600_mu030` | `67ff8fe550b95b82` | 110,909 / 63,598 | 2.84 GB / 35.3 s | 0.000 % | 0.0395 | sensitivity; FIX1 +0.30 N |
| Trigger `dowel_bound_600_mu030_coarse` | `ff408006fa9eef36` | 84,173 / 46,643 | 1.62 GB / 17.1 s | 0.000 % | 0.3517 | coarse pass; FIX1 +1.37 N |
| Trigger `dowel_bound_600_mu030` | `56c20c519cd77080` | 91,973 / 51,278 | 1.88 GB / 19.7 s | 0.000 % | 0.3343 | two-density (h_dowel 0.30 -> 0.18 mm): cheek ligament 305.7 -> 343.0 MPa (+10.87 %); Ø1 dowel 4715.2 -> 4479.4 MPa (-5.26 %); FIX1 +1.33 N |

Notes on the convergence column:
- **Nut:** the governing quantity is the riser max principal s1 (brittle-hard D2, fatigue rows are s1): 499.7 → 518.0 MPa (+3.53 %). Von Mises moves +6.44 % raw, but the coarse pass carries a different contact force (N_ns 1005.9 vs 1043.1 N). Per newton of N_ns it moves +2.98 % (`change_vm_norm_pct`). Earlier versions of this table quoted +0.07 %, which was wrong.
- **Nut, spots other than the riser** (same h_riser pair, 600 N μ0.30, `nut_results.json`): blend −3.2 % and bore ligament −3.4 % are converged; pull-away catch face +1.3 % and pull-away blend −3.2 % are converged. Not converged, and not quoted as stresses: latched catch face (+18.5 %), tip s1 (latched +7.6 %, pull-away −5.5 %), nut pin (+24.1 %) and pin shoulder (+29.0 %). These regions are not refined by h_riser.
- **Sear cheek:** three densities, h_cheek 0.50 → 0.28 → 0.14 mm: 433.1 → 447.6 → 469.2 MPa (+3.3 %, +4.6 %). The peak is a broad zone across the cheek (458–469 MPa over |y| 3.5–4.5 mm on the fine mesh), not an edge. The earlier −0.23 % figure compared two identical meshes and is withdrawn.
- **Sear bore (pin in contact):** +y side, h_bore 0.48 → 0.24 mm (33,981 → 57,934 nodes, 0.91 / 2.20 GB): cheek interior 549.3 → 527.9 MPa (-4.05 %), centre interior 223.6 → 211.8 MPa (-5.57 %); plate edges 581.0 → 635.6 MPa (+8.59 %) at the cheek, 267.9 → 265.7 MPa (-0.83 %) at the centre plate. The full-model fine pass (4.03 GB, over the limit, confirmation only) gives cheek interior 508.2 MPa.
- **Sear pins:** tie mode, +y side, pins refined 0.60 → 0.30 mm (39,029 → 76,107 nodes; **the fine pass peaked at 10.4 GB on Winder, over the 3 GB limit**, see D11): nose dowel 356.9 → 358.6 MPa (+0.47 %, converged); sear pin 322.1 → 399.8 MPa (+19.43 %, peak at y = 4.875, the end of the pin's tie band: **not converged**); roller axle 442.7 → 417.5 MPa (-6.04 %, **not converged**). With the pin in real contact (bore study, +y) the pin goes 214.4 → 231.0 MPa (+7.7 %), also outside 5 %. The earlier pin numbers came from cheek passes that never refined the pins and are withdrawn.
- **Trigger:** service model, h_pocket 0.56 → 0.28 mm and h_bore 1.2 → 0.6 mm (77,752 → 111,071 nodes, 1.44 / 2.83 GB). The governing neck goes 200.8 → 200.0 MPa (**−0.40 %, converged**). The secondary peaks have **not converged yet**: pocket K-fillet 80.0 → 92.2 MPa (+13.2 %; the max sits at the end of the bonded seat patch, |y| ≈ 3.1–3.3, a boundary artefact, and inside |y| <= 3.0 it is still 67.1 → 77.1 MPa); release block 187.3 → 198.6 MPa (+5.7 %, at the edge of the Ø1.05 dowel hole); halves bore 29.2 → 24.5 MPa (−19 %, at the tie-band edge); trigger pin 123.3 → 136.2 MPa (+9.5 %, at |y| ≈ 5.4, next to the fixed plate zone). All of these are at u <= 0.2. A local third density is in ## Next steps. The coarse pass leaves a 1.74 N residual (0.515 %); the fine pass closes to 0.000 %.

### Sharp inside corners and boundary zones: listed as not converged, never quoted as stresses
1. **Sear Ø1.5 lock-pin step** B(−199.473, ±3.505, 11.061): the 0.01 mm cheek-to-centre gap step. Values from 3630 to 4968 MPa with no trend across meshes.
2. **Sear fork-slot floor corner** B(−198.323, ±2.600, 1.946): sharp in CAD-D2. Region max 245.3 → 259.2 → 263.3 MPa over h_fork 0.44 → 0.22 → 0.11 mm. It is a sharp inside corner, so it is not quoted.
3. **Nut catch-face 0.10 × 45° edge-break crease** y = ±3.2125 mm: contact pressure 4437–7566 MPa (punch-edge singularity). On the twin, the region resolves to the nearest GLB vertices (R0.15 tip corner, 1.35 mm away: the GLB has no vertex on the flat catch face), radius 1.4 mm.
4. **Trigger cheek Ø1 blind-hole flat bottom** B(−197.578, ±4.552, −0.905), dowel-bound study only.
5. **Sear cheek-bore plate edges** (|y| = 3.51 and 5.25 mm, pin in contact): 581.0 → 635.6 MPa (+8.6 %) as h_bore halves 0.48 → 0.24 mm, rising. A sharp bore edge under contact is singular, so this is not quoted.
6. **Trigger pocket K-fillet at the seat-patch ends** |y| > 3.0 mm: the bonded seat patches end at |y| = 3.25 mm. Up to 92.2 MPa in the fine pass; this is a boundary-condition artefact.

## 3. Nut–sear contact pressure against Hertz, and tilt (allowable 3000 MPa)

`sub_contact.py` presses the nose dowel onto the nut catch face in real surface-to-surface contact. The indentation is calibrated to the latch-sim N_ns, and pressures are scaled to the target N_ns (`*_at_target_N_MPa`, p ∝ N^0.5). Every value is read from `docs/fe/trig/contact_results.json` and checked by `tests/test_fe_trig.py`.

| Case | N_ns FE / target (N) | mid \|y\|<=2.5 (MPa) | \|y\|<=3.0 (MPa) | \|y\|<=3.10 (MPa) | Hertz (MPa) | \|y\|<=3.0 vs Hertz | crease y=±3.21 (not_converged) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `600_mu030_0mrad_coarse` | 1016.2 / 1012.4 | 1979.4 | 2144.8 | 2273.2 | 1968.1 | +9.0 % | 4608.5 |
| `600_mu030_0mrad_fine` | 1002.9 / 1012.4 | 1909.5 | 2120.4 | 2270.2 | 1968.1 | +7.7 % | 4437.4 |
| `600_mu015_0mrad` | 943.1 / 959.3 | 1888.1 | 2052.0 | 2152.7 | 1915.8 | +7.1 % | 5557.0 |
| `517_mu030_0mrad` | 865.7 / 872.3 | 1774.7 | 1955.9 | 2090.4 | 1826.8 | +7.1 % | 4757.5 |
| `517_mu015_0mrad` | 818.5 / 826.6 | 1754.7 | 1931.8 | 2015.6 | 1778.3 | +8.6 % | 4033.4 |
| `600_mu030_0p69mrad` | 1011.6 / 1012.4 | 2249.3 | 2502.5 | 2608.7 | 2484.2 | +0.7 % | 6302.2 |
| `600_mu030_1p3mrad_coarse` | 983.1 / 1012.4 | 2536.4 | 2952.6 | 3097.3 | 2861.8 | +3.2 % | 7485.4 |
| `600_mu030_1p3mrad` | 983.0 / 1012.4 | 2405.5 | 2897.8 | 3045.1 | 2861.8 | +1.3 % | 7565.9 |
| `517_mu030_1p3mrad` | 824.1 / 872.3 | 2298.2 | 2771.6 | 2930.2 | 2745.3 | +1.0 % | 7176.3 |

Two-density checks (coarse → fine contact mesh, stored in `contact_results.json`): aligned |y| <= 3.0 -1.15 % and |y| <= 3.10 -0.13 %; tilted 1.3 mrad |y| <= 3.0 -1.89 % and |y| <= 3.10 -1.71 %. All are within 5 % and asserted in the test.

Against 3000 MPa:
- **Aligned and 0.69 mrad** (TRIG-HW tolerance chain): the whole flat catch stays under 3000 MPa out to |y| = 3.10 mm. The worst value is 2608.7 MPa at 0.69 mrad (margin 13 %).
- **1.3 mrad** (TRIG-CHK1 upper bound): |y| <= 3.0 gives 2897.8 MPa (Hertz 2861.8 MPa, +1.3 %; margin 3.4 %). Out to |y| <= 3.10 it gives 3045.1 MPa, 1.5 % over, which is within 0.11 mm of the crease (not_converged item 3).

## 4. Spot by spot against the existing rows (600 N / 517 N, μ 0.30)

Gaps over 15 % are explained in the last column.

| Spot / row id | Named allowable (MPa) | Existing row 600 / 517 | 3D FE 600 / 517 | u 600 / u 517 | Gap and explanation |
| --- | --- | --- | --- | --- | --- |
| `nut_riser_static` / `nut_riser_fatigue` | 1000 (static) / 763.5 (Goodman) | 756.2 / 651.5 (s1) | **518.0 / 446.3** (s1) | 0.52 / 0.58 | **−31.5 %.** The row is TRIG-NUT's maximum over sear positions, taken at s = 1.345 mm (outboard end of the catch) with N_ns at its maximum. The latched FE has the contact at s = 0. The lever arm from the contact line to the riser corner (local x −2.90) is 2.90 mm at s = 0 and 4.245 mm at s = 1.345, a ratio of 0.683, which accounts for −31.7 % at equal N_ns. As the contact moves outboard, N_ns does not stay at its maximum. In the pull-away FE (s_shift 0.90 mm), the moment balance about the nut pin drops N_ns from 1043.1 to 891.4 N (−14.5 %), and the riser s1 stays at 516.4 MPa. The row therefore combines the largest arm with the largest N_ns, which makes it an envelope. The gap is not explained by 2D against 3D compliance. |
| `nut_blend` | 763.5 | 332.9 / 286.8 | **250.0 / 215.4** (converged −3.2 %) | 0.33 / 0.28 | −24.9 %: the same lever-arm effect (the row is taken at s = 1.345). |
| `nut_catch_face` | 763.5 | 644.4 / 555.2 | **389.0** pull-away, 600 N (converged +1.3 %); latched 243.0 → 298.3 (+18.5 %) **not converged**, not quoted | 0.51 pull-away | −39.6 % against the pull-away value. The FE spot excludes ±0.35 mm around the contact (the Hertz zone, section 3); the row includes the skin next to it at s = 1.345. |
| `nut_tip` | 763.5 | 330.4 / 284.7 | pull-away s1 300.6 → **284.8** (−5.5 %, just outside 5 %); latched s1 50.0 → 54.1 (+7.6 %): **not converged** | ~0.37 pull-away | The latched tip is nearly unloaded until the contact moves out; at pull-away it reaches the row's magnitude (−13.8 %). Both are listed in ## Next steps. |
| `r9a_nut_sear_0mrad` | 3000 (contact) | 1968.1 / 1826.8 | **2120.4 / 1955.9** (\|y\|<=3.0) | 0.71 / 0.65 | +7.7 % / +7.1 %: line-end rise inside \|y\| <= 3.0. The mid-face value matches Hertz (−3.0 %). |
| `r9a_nut_sear_1p3mrad` | 3000 (contact) | 2883.0 / 2765.6 | **2897.8 / 2771.6** (\|y\|<=3.0) | 0.97 / 0.92 | +0.5 % / +0.2 %. |
| `trigger_nut_pin_bending` (Ø3) | 1200 | 609.9 / 525.5 | 220.3 → 290.3 MPa (+24 %) between the h_riser passes, which do not refine the pin: **not converged**, not quoted | (~0.24) | Open (## Next steps). |
| `trigger_sear_pin_bending` (Ø3) | 1200 | 834.6 / 719.1 | not converged: tie 322.1 → 399.8 (tie-band end); contact 214.4 → 231.0; not quoted | (< 0.35 at every density) | Every density so far is under half of the TRIG-HW bound (which put the whole 1200 N on the 7.0 mm centre plate). A converged value is in ## Next steps. |
| `trigger_sear_bore_bearing` (4140) | 655 | 79.5 / 68.5 | **527.9** cheek interior, pin in contact (600 N); 210.0 tied | 0.81 | +564 %: the hand formula (4/π)·R/(d·w) spreads the pin load over the 7.0 mm centre plate. In 3D the three-plate sear carries most of it through the 1.75 mm cheeks next to the side plates, and the pin's bending loads the cheek bores at their ends. The row under-states the bearing stress; the FE value is under Sy. |
| `trigger_trigger_pin_bending` (Ø3) | 1200 | 304.4 / 262.2 | not converged yet (see Next steps); 136.2 MPa fine pass at 600 N | ~0.11 | — |
| `trigger_halves_bore_bearing` (7075) | 250 | 19.3 / 16.7 | not converged yet; 24.5 MPa fine pass | ~0.10 | — |
| Sear body (new 3D spots) | 655 | — | cheek **469.2** (fine, 600 N); 388.2 at 517 N (mid) | 0.72 | no prior row |
| Trigger neck (new 3D spot) | 503 | — | **200.0** (600 N) | 0.40 | no prior row; converged −0.40 % |
| `trigger_cheek_shear_out`, `release_dowel_bending` | 290.4 / 1500 | 253.2 / 1210.6 | dowel-bound study: cheek ligament τ_max 197.8 MPa (vM 343.0; two-density (h_dowel 0.30 -> 0.18 mm): cheek ligament 305.7 -> 343.0 MPa (+10.87 %); Ø1 dowel 4715.2 -> 4479.4 MPa (-5.26 %): **not converged**, the h_dowel 0.30 → 0.18 pair is not a halving and the 0.14 mm pass was 5.3 GB); Ø1 dowel **4479.4** MPa vM, over 1500 MPa. This is a bound case with the whole N_st put on the Ø1 dowel. It shows the dowel is only a retention pin: in service the seated block carries N_st (TRIG-MFG), and the dowel carries none of it. | | |

## 5. Twin fields (`data/fe_fields`, format v1.1)

The studies are registered in `data/fe_fields/manifest.d/FE-TRIG.json`, not in `manifest.json` (Run 3 rule; the entries this branch had added to `manifest.json` were moved). They were exported with `python -m tools.fe export-all` under main's `tools/fe/twin.py`, onto the default mesh set `px2_2026-12-04` (build `p2_pick`; `px2_2026-12-07_final` is not on main yet).
- `NutV2/L2_latched_600N_mu030_D2` (fe_key `719b569211589c03`). Twin peak 458.9 vs FE 462.8 MPa (−0.9 %), on the nearest vertex. The not_converged crease regions now resolve to twin vertices (radius 1.4 mm).
- `Sear/L2_latched_600N_mu030_4140` (fe_key `5a4516362bb60960`, fine density). The governing peak is the converged cheek peak, 457.2 on the twin vs 469.2 MPa FE (−2.6 %), with the nearest vertex 0.04 mm from the highest one and the peak within one element. `display_mesh: false`, because the OCC sear differs from the GLB by 4.3 % in area.
- **Trigger halves and release block: not registered this session.** The trigger fields committed before this session came from the rejected model (eef415dcaaa293cf), and all three fail main's strict check (twin peak −15.6 to −19.7 % under FE). They were moved to `data/fe_fields/_archive/FE-TRIG_superseded/`. The new service result (fee6cff77ef5c0de) cannot be mapped cleanly with main's `twin.py` yet, for two reasons. (1) A multi-body solve has one governing peak, so TriggerRight (body 1) and the block (body 2) were checked against body 0's peak: TriggerRight came out −16.8 % and the block raised an error. (2) The px2_2026-12-04 GLB has no TriggerLeft vertex within 0.84 mm of the neck peak (−15.3 %), and the display mesh is refused because the STEP surface differs from the GLB by 1.1 %. The ready entries are parked in `docs/fe/trig/trigger_fields_pending.json`. `tests/test_fe_trig.py` still expects the three trigger fields, so `test_fe_fields_manifest_and_exported_v11` fails until they are exported.

`tools/fe/test_fe.py` is main's version: `peak_within_one_element` and the 5 % peak check are enforced for every field, with no 35 % allowance. The 4 mm peak-search widening in `tools/fe/twin.py` is gone. Main's twin.py masks the not_converged balls when it picks the governing peak.

## Decisions

- **D1. Merge main, take main's `tools/fe/twin.py` and `tools/fe/test_fe.py`.** This reverts this branch's 35 % peak tolerance and its 4 mm peak search, as the audit required. The coarse-GLB tolerance question did not come back: once the Sear field is on the fine density and its peak_in box targets the converged cheek peak, it passes the strict check (within one element, −2.6 %). No test was loosened.
- **D2. The sear peak_in targets the upper cheek** (box x −198.4…−195.8, z 12.2…14.5). The upper cheek is the converged smooth peak. The old |y| <= 3.2 centre-plate box reported a sub-maximum.
- **D3. Sear bore two-density pass on the +y half.** The full fine pass (both bores at h_bore 0.24 mm) peaked at 4.03 GB on Winder, over the 3 GB limit. Alternatives: (a) keep it, which breaks the limit; (b) coarsen h_bore to 0.30, which does not halve the element size; (c) refine one side only. I chose (c): the sub-model is symmetric about y = 0 (the load's y component is 0.5 % of its magnitude), so refining the +y bore and pin to 0.24 mm and comparing on the +y side is a true halving under 3 GB. The 4.03 GB pass is kept as confirmation only (`pin_contact_600_mu030_fullfine_over3GB`).
- **D4. A separate script for new passes (`sub_sear_conv.py`).** `tools/fe` hashes the geometry module's source into the cache key, so any edit to `sub_sear.py` would re-solve every cached sear case. The new passes import `sub_sear` unchanged and append their own mesh fields.
- **D5. Trigger service load and hold.** F_st is applied with `fe.force` on a narrow patch at CONTACT_ST_B, giving the exact latch-sim force (+366.5, 0, −101.5) N, balanced by the finger pull. The 2.36 N that the rear-spine x-hold carried, a moment left over from the 29.16 mm finger-arm estimate, was moved onto the finger groove as a linear correction. The hold now carries +0.52 N (fine) and −0.85 N (coarse), against a target under 1 N.
- **D6. Trigger mesh.** One refinement box covers the neck, the K-fillet and the block at h_pocket (0.56 → 0.28 mm), and the pivot bore field halves with it (1.2 → 0.6 mm). This answers the audit point that the old neck "convergence" compared regions that were not refined. The fine pass uses 2.83 GB.
- **D7. NutV2 not_converged radius 1.4 mm.** The 0.4 mm ball held no twin vertex, because the GLB has none on the flat catch face. With 1.4 mm the region resolves to the nearest tip-corner vertices, which is the only way the crease can be kept off the twin governing peak. The cost is that the latched tip vertices (54 MPa) are masked.
- **D9. `tools/fe/test_fe.py` skips `data/fe_fields/manifest.d/`.** The field test globbed `*/*.json` and so read the registry `manifest.d/FE-TRIG.json` as a field file. FE-TRIG is the first study to use manifest.d (CALCULIX.md step 5), which is why this had not come up before. Only that directory is skipped; every field file is still checked as before (peak within one element, within 5 %). For the same reason, `px2_twin/web/3d/test_fe_tex.py::test_export_all_idempotent_and_never_solves` now counts the manifest.d entries in its expected export count, because `export_all` reads them.
- **D10. Superseded trigger fields go to `_archive/`, and `tests/test_fe_trig.py` keeps expecting the trigger fields.** The old trigger fields come from the rejected model and fail main's strict check. Keeping them would either hide that or break `tools/fe/test_fe.py`. The new ones need per-body solves (## Next steps). The FE-TRIG test is left failing on them rather than having its expectation removed.
- **D11. Memory overrun on Winder (incident).** `sear_600_pins_f` (tie mode, 76,107 nodes, pins at 0.30 mm) peaked at **10.4 GB** on Winder. The node count suggested about 2.5 GB, like the 77k-node cheek pass at 2.15 GB. The extra fill-in most likely comes from the dense *EQUATION ties on the finely meshed pin. It finished and nothing was deleted, but it broke the 3 GB rule. Its result is reported only as evidence that the pin peak sits at the tie-band end, and it must not be re-run. Next time, check the memory of the coarse pass (1.27 GB at 39k nodes) and extrapolate before sending a finer one.
- **D8. Nut riser gap explanation corrected:** see the first row of Table 4 (lever arm s = 0 against s = 1.345, and the drop in N_ns at pull-away).

## Next steps

**Done (committed):** merge of main (main's `twin.py` and `test_fe.py`, no 35 % tolerance, no 4 mm search); FE-TRIG studies in `manifest.d/FE-TRIG.json`; NutV2 and Sear fields re-exported and passing the strict check; Sear peak_in on the converged cheek; sear bore two-density pass under 3 GB (`sub_sear_conv.py`); pin density study; contact |y| <= 3.0 / 3.10 metrics and tilted convergence asserted in the test; Table 2 rebuilt from the JSONs; nut riser gap corrected; trigger service load (`fe.force` at CONTACT_ST_B), hold (|FIX1| < 1 N) and memory (2.83 GB) fixed.

**Left:**
1. **Trigger secondary peaks (K-fillet interior, block hole, halves bore, trigger pin).** Do not edit `docs/fe/trig/sub_trigger.py`: `tools/fe` hashes that file into every trigger cache key. Write a separate script, as `sub_sear_conv.py` does, that calls `sub_trigger.build_service_case(..., h_pocket=0.56, h_bore=1.2, g_pocket=0.8, refine=[balls])` with 0.14 mm balls only at the fine-pass peak positions: K-fillet B(−198.52, ±0.35, −1.91), block hole B(−197.65, ±1.50, −1.16), halves bore B(−214.78, ±4.99, 7.01), pin B(−214.73, ±4.97, 6.95). A full 11-ball K-fillet line meshed at 142k nodes, too many: keep it to about 6 balls with r <= 0.35 and check the node count (< 115k) before solving. Four r 0.35 balls at h 0.14 on the coarse base made gmsh fail its quality pass (`Failed to reach critical value ... ScaledJac`, as at h_pocket 0.24–0.26): try h 0.16 or the default 3D algorithm. Compare each spot at h 0.28 (fine `fee6cff77ef5c0de`) → 0.14. Pin and bore peaks next to the support or tie edges are boundary zones: read them at |y| <= 5.0 (pin) and |y| in [0.7, 4.7] (bore), list the edges under not_converged, and say so in Table 2.
2. **Trigger twin fields.** Solve one case per body, each with its own `peak_in` (body 0 neck box; body 1 the mirrored box; body 2 the block outside the seat patches). Main's `map_to_twin` uses the solve's single governing peak, so these must be separate solves; this is linear, about 2.8 GB and 4 min each on Winder. Then move the entries from `docs/fe/trig/trigger_fields_pending.json` to `data/fe_fields/manifest.d/FE-TRIG.json` with the new keys and run `python -m tools.fe export-all`. TriggerLeft's GLB has no vertex within 0.84 mm of the neck peak on `px2_2026-12-04`. Retry on `px2_2026-12-07_final` once TWIN-EXP2 is on main: a matching display mesh (area within 0.5 %) would show the peak. Do not loosen `tools/fe/test_fe.py`.
3. **Dowel-bound study:** `trig_600_dowel_c` (`ff408006fa9eef36`) and `trig_600_dowel` (`56c20c519cd77080`) are cached, and `docs/fe/trig/post_trigger.py` wrote the pair. The cheek ligament moves +10.9 %, so it is not converged. Add a true halving (h_dowel 0.36 → 0.18, local balls only at B(−197.585, ±3.757, −0.758)) in a separate script and check memory first. `sub_trigger.main()` still ends with the old `dowel_ff` pass (183k nodes, 5.3 GB). Never let it run: this session stopped the script during that pass's local meshing, before anything was sent to Winder. Its stale progress file is `C:/PX2work/fe_cache/ec069334e67e14a0` (left for the coordinator).
4. Re-run `tests/test_fe_trig.py`. With the trigger fields exported, all of it should pass.

Reusable cache keys (Winder): nut 600 μ0.30 `719b569211589c03`; contact fine `0089a6c59a8e19c6`; sear mid `6a1c3cb035f6b4c5`, fine `5a4516362bb60960`, pin-contact coarse `74fb88855c654a9d`, full fine (4.03 GB) `bee863420846f625`; trigger service coarse `cc677a2f68caf051`, fine `fee6cff77ef5c0de`, 600 μ0.15 `f98f21929436bdd2`. The other keys are in the result JSONs.
