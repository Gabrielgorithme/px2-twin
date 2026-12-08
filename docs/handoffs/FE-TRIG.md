# FE-TRIG — latch FE in CalculiX on the real radii (nut, sear, pins, trigger)

**Plain summary (for Gabriel).** The latch was checked in 3D solid FE on Winder at 517 N and 600 N, with the ordered D2 nut STEP unchanged. Every number below is `simulated` unless marked otherwise.
- **Nut (D2, >= 58 HRC):** the riser fillet carries the most tension: 518.0 MPa at 600 N (allowable 1000 MPa, u = 0.52) and 446.3 MPa at 517 N (Goodman 763.5 MPa, u = 0.58). The pull-away pose raises the tip to 284.8 MPa and leaves the riser at 516.4 MPa.
- **Nut–sear contact (allowable 3000 MPa):** the real contact matches Hertz within 1–3 % inside |y| <= 3.0 mm at every load and tilt. The worst case, 1.3 mrad tilt at 600 N, is 2897.8 MPa (margin 3.4 %). Within 0.11 mm of the sharp 0.10 × 45° edge break it reaches 3045 MPa, and at the crease itself the FE value has no limit (it keeps rising as the mesh is refined, so it is not quoted as a stress). A 0.1–0.2 mm blend on that edge break would remove it. That is a finishing note for the nut, not a change.
- **Sear (4140 Q&T, Sy 655 MPa):** the upper cheek peaks at 469.2 MPa (u = 0.72). The pivot bore, with the pin in real contact, reaches 473.5 MPa inside the cheek bore (u = 0.72), read 0.24 mm (one fine element) from the plate faces. Read closer, inside the first element layer at the face, it shows 527.9 MPa (u = 0.81); that is the edge effect below, so it is an upper bound and not a converged value. Either way it is under yield. Where the cheek bore meets the plate face, the value keeps climbing as the mesh is refined (581 → 635.6 MPa). That is an edge singularity of a sharp bore edge under contact, so it is not quoted as a stress. A 0.2 mm edge break on the cheek bores, a normal deburr, would remove it.
- **Pins:** all three sear pins are now converged. The nose dowel is 358.6 MPa (allowable 1200 MPa, u = 0.30). The sear pivot pin, pressed by the real bores, is 156.6 MPa in its interior (u = 0.13, +2.2 % between densities), far under TRIG-HW's hand bound of 834.6 MPa. The roller axle is 427.5 MPa (allowable 1000 MPa, u = 0.43, −1.3 %), which matches a simple beam check (~415–436 MPa). Where the pin passes the sharp plate faces, the value keeps rising with the mesh; it is the same bore-edge effect as on the sear, so it is not quoted. The trigger pivot pin and the halves bore are read only next to their bonded bands, which is a modelling boundary, so the hand rows (304.4 and 19.3 MPa) stay the reference for them (FE 136.2 and 24.5 MPa, both u <= 0.11).
- **Trigger (7075-T6, Sy 503 MPa) and release block (1000 MPa):** the governing peak is at the trigger neck, 200.0 MPa (u = 0.40, converged −0.40 % when the whole pocket box halves). The neck is, however, sensitive to how finely the bonded block seat is meshed. Refining only the seat patches moves it to 213.1 MPa (+5.1 %, u = 0.42), so read the neck as 200–213 MPa. Either way it is far under yield. The release block converges at 172.6 MPa (u = 0.17) 0.6 mm or more from its bonded seat. Closer to the seat edges the model's bonded patches set the value, so those zones are not quoted. The service model applies the latch-sim force exactly, the rear hold carries under about 1 N, and equilibrium closes to 0.000 %.
- **Nothing fails** among the converged spots. No CAD change is proposed. Some secondary nut spots are not converged yet (latched catch face, tip, nut pin; see Table 2 notes); none of them governs.

**Status: one twin field waits on Gabriel or on a twin-mesh change (continuation 4).** Converged and synced with the JSONs: nut riser, nut–sear contact, sear cheek, sear cheek and centre bore (one 0.24 mm plate-face exclusion, D17), all three sear pins, the dowel-bound dowel, the release block (>= 0.6 mm from its seat) and the trigger neck (200–213 MPa with the seat sensitivity). Twin fields registered and exported: NutV2, Sear, TriggerLeft and TriggerRight (D19). Only the release-block field is parked. Its numbers map correctly (peak −2.3 %, its 10 coinciding points within 0.13 %), but the twin's 3D mesh of the block is too coarse for main's rule of at least 20 coinciding points (D18). The secondary nut spots are listed as not converged (none governs). `tests/test_fe_trig.py`: every test passes except the field test, which still expects the block field. No test was edited.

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
| Sear `pin_contact_600_mu030` | `c049025af012a287` | 57,934 / 35,403 | 2.20 GB / 577.0 s | 0.000 % | 0.0595 | two-density pin_contact bore on the +y side (33981 nodes, h_bore 0.48 -> 57934 nodes, h_bore 0.24 on +y): bands 0.24 mm off every plate face (D17): cheek interior 476.9 -> 473.5 MPa (-0.72 %); centre interior 198.5 -> 206.6 MPa (+3.92 %) |
| Sear `pin_contact_600_mu030_fullfine_over3GB` | `bee863420846f625` | 89,868 / 56,063 | 4.03 GB / 1318.9 s | 0.000 % | 0.0594 | sensitivity |
| Trigger `service_600_mu030_coarse` | `cc677a2f68caf051` | 77,752 / 42,564 | 1.44 GB / 17.2 s | 0.515 % | 0.0385 | coarse pass; FIX1 -0.85 N |
| Trigger `service_600_mu030` | `fee6cff77ef5c0de` | 111,071 / 63,737 | 2.83 GB / 35.4 s | 0.000 % | 0.0390 | two-density smooth fields (h_pocket 0.56 -> 0.28 mm, h_bore 1.2 -> 0.6 mm): neck 200.8 -> 200.0 MPa (-0.40 %); K-fillet 80.0 -> 92.2 MPa (+13.23 %); block 187.3 -> 198.6 MPa (+5.69 %); FIX1 +0.52 N |
| Trigger `service_b28` (curvature off, balls 0.28) | `f3e1b3901319f7bb` | 72,480 / 41,677 | 2.10 GB / 34.3 s | 0.000 % | 0.0394 | local ball pair, coarse; FIX1 −0.04 N |
| Trigger `service_b14` (curvature off, balls 0.14) | `5885358ba6b68331` | 77,900 / 45,066 | 2.34 GB / 41.1 s | 0.000 % | 0.0403 | block >= 0.6 mm 170.0 -> 172.6 MPa (+1.51 %); neck 202.2 -> 213.1 (+5.1 %, not refined: seat sensitivity); FIX1 +1.02 N |
| Trigger `service_600_mu015` | `f98f21929436bdd2` | 110,540 / 63,318 | 2.85 GB / 35.7 s | 0.000 % | 0.0357 | fine density; FIX1 +0.42 N |
| Trigger `service_517_mu030` | `1053994eae3819d1` | 110,607 / 63,359 | 2.81 GB / 36.0 s | 0.000 % | 0.0336 | fine density; FIX1 +0.43 N |
| Trigger `service_517_mu015` | `d766e57ee015764a` | 110,649 / 63,389 | 2.82 GB / 33.8 s | 0.000 % | 0.0308 | fine density; FIX1 +0.39 N |
| Trigger `service_pin_y60_600_mu030` | `67ff8fe550b95b82` | 110,909 / 63,598 | 2.84 GB / 35.3 s | 0.000 % | 0.0395 | sensitivity; FIX1 +0.30 N |
| Trigger `dowel_bound_600_mu030_coarse` | `ff408006fa9eef36` | 84,173 / 46,643 | 1.62 GB / 17.1 s | 0.000 % | 0.3517 | coarse pass; FIX1 +1.37 N |
| Trigger `dowel_bound_600_mu030` | `56c20c519cd77080` | 91,973 / 51,278 | 1.88 GB / 19.7 s | 0.000 % | 0.3343 | two-density (h_dowel 0.30 -> 0.18 mm): cheek ligament 305.7 -> 343.0 MPa (+10.87 %); Ø1 dowel 4715.2 -> 4479.4 MPa (-5.26 %); FIX1 +1.33 N |
| Trigger `dowel_bound_ball_b18` (curvature off) | `d5772b132b048a35` | 59,799 / 33,132 | 1.44 GB / 19.4 s | 0.000 % | 0.3373 | true halving at the dowel peak, ball 0.18 mm (edge 0.233 mm) |
| Trigger `dowel_bound_ball_b09` (curvature off) | `fbe675236b113fd3` | 63,134 / 35,264 | 1.52 GB / 18.2 s | 0.000 % | 0.338 | ball 0.09 mm (edge 0.101 mm): Ø1 dowel 4513.5 -> 4549.0 MPa (+0.78 %, converged); beam check 4551.6 MPa |

Notes on the convergence column:
- **Nut:** the governing quantity is the riser max principal s1 (brittle-hard D2, fatigue rows are s1): 499.7 → 518.0 MPa (+3.53 %). Von Mises moves +6.44 % raw, but the coarse pass carries a different contact force (N_ns 1005.9 vs 1043.1 N). Per newton of N_ns it moves +2.98 % (`change_vm_norm_pct`). Earlier versions of this table quoted +0.07 %, which was wrong.
- **Nut, spots other than the riser** (same h_riser pair, 600 N μ0.30, `nut_results.json`): blend −3.2 % and bore ligament −3.4 % are converged; pull-away catch face +1.3 % and pull-away blend −3.2 % are converged. Not converged, and not quoted as stresses: latched catch face (+18.5 %), tip s1 (latched +7.6 %, pull-away −5.5 %), nut pin (+24.1 %) and pin shoulder (+29.0 %). These regions are not refined by h_riser.
- **Sear cheek:** three densities, h_cheek 0.50 → 0.28 → 0.14 mm: 433.1 → 447.6 → 469.2 MPa (+3.3 %, +4.6 %). The peak is a broad zone across the cheek (458–469 MPa over |y| 3.5–4.5 mm on the fine mesh), not an edge. The earlier −0.23 % figure compared two identical meshes and is withdrawn.
- **Sear bore (pin in contact):** +y side, h_bore 0.48 → 0.24 mm (33,981 → 57,934 nodes, 0.91 / 2.20 GB): with every band 0.24 mm (one fine element) off the plate faces (D17): cheek interior 476.9 → 473.5 MPa (−0.72 %), centre interior 198.5 → 206.6 MPa (+3.92 %). With 0.20 mm (the earlier bands, inside the first fine element layer) they were 549.3 → 527.9 (−4.05 %) and 223.6 → 211.8 (−5.57 %); the full table over 0.20–0.60 mm is `pin_contact_bore_face_exclusion_study`; plate edges 581.0 → 635.6 MPa (+8.59 %) at the cheek, 267.9 → 265.7 MPa (-0.83 %) at the centre plate. The full-model fine pass (4.03 GB, over the limit, confirmation only) gives cheek interior 508.2 MPa.
- **Sear pins (superseded by the next two lines for the pivot pin and the axle):** tie mode, +y side, pins refined 0.60 → 0.30 mm (39,029 → 76,107 nodes; **the fine pass peaked at 10.4 GB on Winder, over the 3 GB limit**, see D11): nose dowel 356.9 → 358.6 MPa (+0.47 %, converged); sear pin 322.1 → 399.8 MPa (+19.43 %, peak at y = 4.875, the end of the pin's tie band: **not converged**); roller axle 442.7 → 417.5 MPa (-6.04 %, **not converged**). With the pin in real contact (bore study, +y) the pin goes 214.4 → 231.0 MPa (+7.7 %), also outside 5 %. The earlier pin numbers came from cheek passes that never refined the pins and are withdrawn.
- **Sear pivot pin, pin in contact** (`sub_sear_axle.py`, read from the cached pin-contact pair `74fb88855c654a9d` / `c049025af012a287`, no solve; `pin_contact_interior_study`): interior (|y| <= 3.0 under the centre plate, 4.0 <= |y| <= 4.6 inside the cheek) 152.5 → 156.6 MPa (**+2.24 %, converged**). Its centre-span sub-maximum goes 121.5 → 112.5 MPa (−8.0 %, falling, not the governing value). The bands at the plate faces rise: |y| 3.0–4.0 +8.9 %, |y| 4.6–5.5 +21.4 % (not_converged item 7). The tie-mode pin peak at y = 4.88–5.39 was the end of the tie band, a modelling artefact; it is withdrawn.
- **Roller axle** (`sub_sear_axle.py`, `axle_density_study`): the axle alone refined, pins and dowel left at 0.60 mm so the pin ties stay coarse (D11). Edge at the peak 0.353 → 0.186 mm (42,799 → 48,448 nodes, 1.39 / 1.50 GB): 433.1 → 427.5 MPa (**−1.31 %, converged**), at the bearing side of midspan. Both passes lose 1.2–1.4 % of the applied force (16 N in z), the same in both, so the comparison holds; scaled to the full load the axle is <= 434 MPa. Beam check (assumed simply supported at the lug centres ±3.05 mm, N_st over |y| <= 2.5 mm): M = 190.2 × 1.8 = 342 N·mm, σ = 32M/(πd³) = 436 MPa, about 415 MPa von Mises with the bearing pressure. `cases.600_mu030.converged` is now true on that basis (`converged_basis` in `sear_results.json`).
- **Trigger:** service model, h_pocket 0.56 → 0.28 mm and h_bore 1.2 → 0.6 mm (77,752 → 111,071 nodes, 1.44 / 2.83 GB). The governing neck goes 200.8 → 200.0 MPa (**−0.40 %, converged**). The secondary peaks have **not converged yet**: pocket K-fillet 80.0 → 92.2 MPa (+13.2 %; the max sits at the end of the bonded seat patch, |y| ≈ 3.1–3.3, a boundary artefact, and inside |y| <= 3.0 it is still 67.1 → 77.1 MPa); release block 187.3 → 198.6 MPa (+5.7 %, at the edge of the Ø1.05 dowel hole); halves bore 29.2 → 24.5 MPa (−19 %, at the tie-band edge); trigger pin 123.3 → 136.2 MPa (+9.5 %, at |y| ≈ 5.4, next to the fixed plate zone). All of these are at u <= 0.2. A local third density is in ## Next steps

**Done (committed), continuation 4:** merged main (its `peak_to_nearest_vertex` opt-in), and registered TriggerLeft and TriggerRight in `data/fe_fields/manifest.d/FE-TRIG.json` and exported them (D19, section 5). `docs/fe/trig/trigger_fields_pending.json` now holds the release block only. Continuation 3: sear bore bands at d = 0.24 mm (D17), release-block per-body solve `42b850cdc6ae98d2` (D18). Earlier: see the Decisions and the git log.

**Left:**
1. **TriggerReleaseBlock twin field.** It is blocked by the twin mesh, not by FE (D18). Its peak maps (twin 160.8 against FE 164.6 MPa, −2.3 %, within one element), but the 242-vertex GLB block has 10 vertices that coincide with FE nodes above 20 % of the peak, and main's field test needs 20. It needs a finer tessellation of TriggerReleaseBlock in the twin mesh set. After that, move the entry in `docs/fe/trig/trigger_fields_pending.json` (fe_key `42b850cdc6ae98d2`, body 2) into `data/fe_fields/manifest.d/FE-TRIG.json` and run `python -m tools.fe export-all`. Its export from continuation 3 is in `data/fe_fields/_archive/FE-TRIG_block_pending/`. Do not loosen `tools/fe/test_fe.py`. This is the only thing keeping `tests/test_fe_trig.py::test_fe_fields_manifest_and_exported_v11` red. If Gabriel wants it in the twin now, the Run 3 rule allows it only by his decision for this field, with `"accuracy": {"level": "approximate", ...}`.
2. Nut secondary spots (latched catch face, tip, nut pin) are listed as not converged and not quoted (`sub_nut_conv.py` not written). None of them governs.

Reusable cache keys (Winder):
- Nut: 600 μ0.30 `719b569211589c03`.
- Contact: fine `0089a6c59a8e19c6`.
- Sear: mid `6a1c3cb035f6b4c5`, fine `5a4516362bb60960`, pin-contact coarse `74fb88855c654a9d`, pin-contact +y fine `c049025af012a287`, full fine (4.03 GB) `bee863420846f625`. Axle pair: coarse `eb561ea77a23723d`; the fine key is in `sear_results.json` `axle_density_study`.
- Trigger: service coarse `cc677a2f68caf051`, fine `fee6cff77ef5c0de`, 600 μ0.15 `f98f21929436bdd2`. Dowel bound: `ff408006fa9eef36` / `56c20c519cd77080`. Local balls: `f3e1b3901319f7bb` / `5885358ba6b68331`. Block field: `42b850cdc6ae98d2`.

Never re-run `sub_trigger.main()` to its end (the old `dowel_ff` pass is 5.3 GB), nor `sub_sear_conv.py`'s pin study (10.4 GB, D11). `sub_sear_conv.py --rebase-bore` only reads the cache.
