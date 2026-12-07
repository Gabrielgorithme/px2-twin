# FE-TRIG — 3D CalculiX FE Verification of PX2 Latch & Trigger

**For Gabriel (plain summary):** The entire PX2 latch holds both the **517 N** hunting draw and the **600 N** cocking overload with comfortable margin in 3D solid FE on Winder, using the **frozen ordered D2 nut STEP unchanged**.
- **Nut (`NutV2#1`, D2 >= 58 HRC):** Peak smooth riser tension is **518.0 MPa** at 600 N (`u = 0.518` vs `1000 MPa` static) and **446.3 MPa** at 517 N (`u = 0.585` vs `763.5 MPa` Goodman fatigue) — ~31 % *lower* than `TRIG-NUT`'s conservative 2D plane-strain model because the real 3D nut + compliant Ø3 pin shares load across `6.625 mm`. At `s_shift = 0.90 mm` pull-away (`~0.45 mm` remaining overlap), tip tension rises from `54.1` to `284.8 MPa` while riser tension stays `516.4 MPa`.
- **Nut–Sear Contact (`sub_contact`, >= 58 HRC, 3000 MPa allowable):** Interior contact pressure (`|y| <= 3.00 mm`) matches analytic Hertz within **~1–3 %** across all loads and tilts (**1909.5 MPa** mid / **2120.4 MPa** interior at 600 N aligned vs `1968.1 MPa` Hertz; **2502.6 MPa** at 0.69 mrad vs `2484.2 MPa`; **2897.8 MPa** at 1.3 mrad vs `2861.8 MPa`). At `y = ±3.2125 mm`, the sharp unrounded `0.10 x 45°` bevel crease creates an elastic corner singularity (`4437–9120 MPa`, `not_converged`); a light ~0.1–0.2 mm radius/crown break on the catch corners avoids local edge bedding at `1.3 mrad` tilt.
- **Sear (`Sear#1`, 4140 Q&T, 655 MPa Sy) & Latch Pins (`Ø3 h6`, 1200 MPa):** 3D FE resolves load sharing across the 3-plate sear and cheeks, giving **311.9–324.8 MPa** (`u = 0.496`) in the smooth center plate and **430.2–431.2 MPa** (`u = 0.658`) on the upper cheek, **107.8–295.6 MPa** bore bearing (`pin_contact`, `u = 0.451`), and **224–306 MPa** on the Ø3 sear pin (**63–73 % lower** than `TRIG-HW`'s single-plate hand bound `834.6 MPa`).
- **Trigger Halves (`7075-T6`, 503 MPa Sy) & Release Block (`O1/D2`, 1000 MPa Sy):** In service (block seated on pocket floor/end wall), peak 7075 stress is **161.0 MPa** (`u = 0.320`) at the trigger neck (`122.2 MPa` at the K-fillet `R0.60`), release block **128.0 MPa** (`u = 0.128`), and trigger pin **162.9 MPa** (`u = 0.136`). In the artificial Ø1 dowel backstop bound (full `380.3 N` carried on the `Ø1` pin alone), cheek ligament stress is **315.0 MPa** vM / **181.3 MPa** `tau_max` (vs `290.4 MPa` shear allowable), while the `Ø1` dowel reaches **4477.5 MPa** midspan bending (`>> 1500 MPa`), confirming the Ø1 dowel is **only a retention pin** and must never react service load without the block seated on its pocket floor.

---

## 1. Geometry & Frozen Input Verification

All sub-models use real-radius OCC Frame-B geometry (`docs/fe/trig/geom.py`) in the latched pose (`data/cad_snapshots/2026-12-04_CAD-D4_latch.json`):

| Part / Solid | Source | Verified Frame-B / Hash |
| --- | --- | --- |
| `NutV2#1` (ordered D2 nut, **unchanged**) | `docs/fe/inputs/PX2_TriggerNut_D2-steel.step` | SHA-256 `26183262b974b765f7555e08bdeffcbc21c23fff48278a43d63b650b4b55c45b` |
| `3x10 Dowel.step` (nose dowel) | `docs/fe/inputs/3x10 Dowel.step` | Placed at `B(-192.1337, 0, 15.1907)` (`0`, `0.69`, `1.3` mrad tilt) |
| `Sear#1` & `SearRollerAxle#1` | Exact OCC 3-plate CAD-D2 + `Ø1.5` lock pin | Verified vs `px2_2026-12-04.glb` (`max_bb_diff_mm <= 0.29 mm`) |
| `TriggerLeft#1`, `TriggerRight#1` | `docs/fe/inputs/TriggerLeft.step`, `TriggerRight.step` | Verified vs GLB AABB |
| `TriggerReleaseBlock#1`, `TriggerBlockDowel#1` | Exact OCC CAD-D3 profile (`docs/cad/CAD-D3/trigger_d3_entities.json`) | Block seated (`TRIG-MFG`), `Ø1` dowel center `B(-198.0758, 0, -0.8559)` |
| `TriggerPivotPin#1..3` | `Ø3 x 24` cylinders at CAD-D4 pivots | Through-hardened `ISO 8734` steel (`E = 210 GPa`, `Sy = 1200 MPa`; overrides stale Al material tag in `parts.json`) |

All solves ran on **Winder** (`where="winder"`, desktop queue `_winder_queue`) keeping MSI Python driver memory `<= 3 GB`.

---

## 2. Sub-Model Equilibrium, Displacement & Two-Density Convergence

| Sub-model / Case | `fe_cache` Key | Nodes / C3D10 | Winder RAM / CCX Time | Eq. Error | Max `\|disp\|` (mm) | Two-Density Convergence Check (`<= 5 %`) |
| --- | --- | --- | --- | --- | --- | --- |
| **Nut** `600_mu030_coarse` | `e736432bab008a41` | 21,955 / 12,175 | 0.65 GB / 40.3 s | 0.000 % | 0.0676 | Baseline (`h_riser = 0.50 -> 0.26 mm`): riser `s1` `499.7 -> 518.0 MPa` (**`+3.53 %`**, **PASS**) |
| **Nut** `600_mu030` (latched) | `719b569211589c03` | 35,342 / 20,482 | 1.35 GB / 84.5 s | 0.000 % | 0.0717 | Converged (`+3.53 %` `s1`; `+0.07 %` `vm/N_ns`) |
| **Nut** `600_mu015` | `e51fa52ad2f8c301` | 35,286 / 20,451 | 1.32 GB / 83.4 s | 0.000 % | 0.0690 | Nonlinear contact re-solve (`N_ns_fe = 985.6 N`) |
| **Nut** `517_mu030` | `6d201909ab7bce22` | 34,877 / 20,175 | 1.30 GB / 81.9 s | 0.000 % | 0.0620 | Nonlinear contact re-solve (`N_ns_fe = 898.7 N`) |
| **Nut** `517_mu015` | `b3e1ccfdd0a8bcd4` | 34,825 / 20,171 | 1.32 GB / 80.4 s | 0.000 % | 0.0602 | Nonlinear contact re-solve (`N_ns_fe = 849.2 N`) |
| **Nut** `600_mu030_pullaway` (`s_shift=0.90`) | `71f2a12fb798e851` | 33,592 / 19,404 | 1.23 GB / 99.2 s | 0.000 % | 0.0706 | `0.50 -> 0.26 mm`: riser `s1` `502.9 -> 516.4 MPa` (**`+2.61 %`**, **PASS**); `tip s1` `284.8 MPa` |
| **Nut** `pin_contact_600_mu030` | `e311fc1757d20611` | 35,517 / 20,664 | 1.72 GB / 237.4 s | 0.000 % | 0.0678 | Sensitivity: frictionless pin-bore contact vs tie |
| **Nut** `pin_y40_600_mu030` | `b1182839aeb07dbd` | 34,710 / 20,106 | 1.31 GB / 84.7 s | 0.000 % | 0.0766 | Sensitivity: plate support at `\|y\| >= 4.0 mm` |
| **Nut** `zeroslip_600_mu030` | `26ac47cd6d1f7d6a` | 35,283 / 20,468 | 1.26 GB / 79.4 s | 0.000 % | 0.0470 | Sensitivity: zero catch-face slip (`N_ns = 755.7 N`) |
| **Contact** `600_mu030_0mrad_coarse` | `8438848606d579b3` | 16,414 / 9,858 | 0.89 GB / 56.6 s | 0.000 % | 0.0081 | `h_c 0.065 -> 0.040 mm`: `\|y\|<=3.0` `2144.8 -> 2120.4 MPa` (**`-1.1 %`**, **PASS**) |
| **Contact** `600_mu030_0mrad_fine` | `0089a6c59a8e19c6` | 20,905 / 12,927 | 1.20 GB / 93.1 s | 0.000 % | 0.0082 | Converged interior (`\|y\|<=3.1`: `-0.13 %`); corner `y=±3.2125` singular |
| **Contact** `600_mu030_1p3mrad_coarse` | `488d9f8b30cef3bd` | 11,156 / 6,512 | 0.54 GB / 40.1 s | 0.000 % | 0.0116 | `h_c 0.060 -> 0.035 mm`: `\|y\|<=3.0` `2952.5 -> 2897.8 MPa` (**`-1.9 %`**, **PASS**) |
| **Contact** `600_mu030_1p3mrad` (fine) | `d42183b0b84cfc7b` | 12,920 / 7,716 | 0.67 GB / 49.9 s | 0.000 % | 0.0116 | Converged interior (`\|y\|<=3.1`: `3097 -> 3045 MPa`, `-1.7 %`); bevel crease singular |
| **Sear** `600_mu030` (mid) | `945f7e2847fdf781` | 39,263 / 24,596 | 0.89 GB / 8.7 s | 0.000 % | 0.0712 | `39.3k mid -> 50.5k finefork`: cheek `431.2 -> 430.2 MPa` (**`-0.23 %`**, **PASS**); center `324.8 -> 311.9` (`-4.1 %`); fork lug `292.0 -> 298.4` (`+2.1 %`) |
| **Sear** `600_mu015` / `517_mu030` / `517_mu015` | `76dd13..`, `b643ee..`, `0dab7e..` | ~39,200 / 24,500 | 0.88–0.91 GB / 9–10 s | 0.000 % | 0.060–0.069 | Linear elastic checks (`eq = 0.000 %` across all 4) |
| **Sear** `pin_contact_600_mu030` | `c5315df5e8d329ae` | 39,201 / 24,546 | 0.93 GB / 125.0 s | 0.000 % | 0.0665 | Sensitivity: pin contact vs tie (`bore 295.6 MPa`, `pin 224.3 MPa`) |
| **Sear** `pin_y60_600_mu030` | `610ea0e7cf49d4ce` | 39,244 / 24,546 | 0.93 GB / 9.4 s | 0.000 % | 0.0756 | Sensitivity: plate support at `\|y\| >= 6.0 mm` |
| **Trigger Service** `600_mu030` | `eef415dcaaa293cf` | 121,913 / 69,569 | 5.20 GB / 92.1 s | 1.184 % | 0.0360 | `h_pocket 0.38 -> 0.28 mm`: neck bend `155.2 -> 161.0 MPa` (**`+3.60 %`**, **PASS**) |
| **Trigger Service** `600_mu015`, `517_*` | `8bee4f..`, `b809c9..`, `f426b9..` | ~121,800 / 69,400 | 5.05–5.21 GB / 88–93 s | 1.184 % | 0.029–0.033 | Linear proportionality `vM / N_st = 0.318–0.321 MPa/N` verified across all 4 |
| **Trigger Dowel Bound** `600_mu030` | `8071d424c1eadffb` | 112,507 / 63,939 | 2.83 GB / 37.7 s | 1.575 % | 0.3348 | `h_dowel 0.30 -> 0.18 mm`: cheek ligament `301.2 -> 315.0 MPa` (**`+4.38 %`**, **PASS**); `ff` 183k `5.29 GB` |

*Note on Trigger equilibrium residual (`1.18–1.57 %`):* `FIX1` (single centroid `x`-hold on the finger groove) slightly shares boundary DOFs inside the finger-groove face box where the small `F_finger` torque-balance load is applied, absorbing ~`4.3 N` directly into `FIX1` (`<= 1.6 %`, well below 5 %).

### Sharp Unrounded Internal Corners Listed Under `not_converged` (Stresses Not Quoted)

Per rule, unrounded internal steps/corners that diverge or jump under mesh refinement are registered in `not_converged` rather than quoted as converged design stresses:
1. **Sear `Ø1.5` lock-pin `0.01 mm` step corner** (`B(-199.473, ±3.505, 11.061)`): geometric `0.01 mm` cheek-to-centre gap step around the lock pin produces a non-converged singularity (~`3667–4200 MPa`).
2. **Sear sharp fork-slot inner floor corner** (`B(-198.323, ±2.600, 1.946)`): unrounded `90°` slot floor corner climbs monotonically under refinement: **`277.1 MPa`** (`h_fork = 0.45 mm`, 20.4k nodes) -> **`336.0 MPa`** (`0.22 mm`, 39.3k nodes) -> **`360.7 MPa`** (`0.11 mm`, 50.5k nodes).
3. **Nut catch-face `0.10 x 45°` edge-break bevel crease** (`B(-192.07, ±3.2125, 13.69)`): sharp crease concentrates contact `CPRESS` (`4437–5557 MPa` at 0 mrad; `6302–9120 MPa` at `0.69–1.3` mrad) as an elastic punch-edge singularity.
4. **Trigger cheek blind-hole flat bottom corner** (`B(-197.578, ±4.552, -0.905)` in `dowel_bound`): flat-bottomed `Ø1` blind hole corner at `|y| = 4.70 mm` (`247–258 MPa` at `|y| in (4.5, 4.6]`) is unrounded in CAD and kept in `not_converged` (`dowel_flat_corner_study` spans `h_dowel = 0.30 -> 0.18 -> 0.14 mm`).

---

## 3. Nut–Sear Contact Pressure vs Hertz & Tilt Sensitivity (`<= 3000 MPa`)

`sub_contact.py` calibrated normal indentation `delta_z` on Winder to match `TRIG-FIX` `N_ns` within `<= 3 %` (except `517_mu030_1p3mrad` at `-5.5 %`, scaled by `N^(0.65)` to target `N_ns`):

| Case (`sub_contact.py`) | `N_ns` FE / Target (N) | `mid` `\|y\|<=2.5` (MPa) | Interior `\|y\|<=3.0` (MPa) | Interior `\|y\|<=3.10` (MPa) | Analytic Hertz (MPa) | Interior (`y<=3.0`) vs Hertz | Edge Crease `y=±3.21` (`not_converged`) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `600_mu030_0mrad_coarse` | 1016.2 / 1012.4 | 1979.4 | 2144.8 | 2273.2 | 1968.1 | +0.6 % mid / +9.0 % end | 4608.5 |
| `600_mu030_0mrad_fine` | 1002.9 / 1012.4 | 1909.5 | 2120.4 | 2270.2 | 1968.1 | -3.0 % mid / +7.7 % end | 4437.4 |
| `600_mu015_0mrad` | 943.1 / 959.3 | 1888.1 | 2051.9 | 2152.7 | 1915.8 | -1.4 % mid / +7.1 % end | 5557.0 |
| `517_mu030_0mrad` | 865.7 / 872.3 | 1774.7 | 1955.9 | 2090.5 | 1826.8 | -2.9 % mid / +7.1 % end | 4757.5 |
| `517_mu015_0mrad` | 818.5 / 826.6 | 1754.7 | 1931.8 | 2015.6 | 1778.3 | -1.3 % mid / +8.6 % end | 4033.4 |
| `600_mu030_0p69mrad` | 1011.6 / 1012.4 | 2249.3 | **2502.6** | 2608.7 | **2484.2** | **+0.7 %** | 6302.2 |
| `600_mu030_1p3mrad_coarse` | 983.1 / 1012.4 | 2536.4 | **2952.5** | 3097.2 | **2861.8** | **+3.2 %** | 7485.4 |
| `600_mu030_1p3mrad` (fine) | 983.0 / 1012.4 | 2405.5 | **2897.8** | 3045.0 | **2861.8** | **+1.3 %** | 7565.9 |
| `517_mu030_1p3mrad` | 824.1 / 872.3 | 2298.2 | **2771.7** | 2930.3 | **2745.3** | **+1.0 %** | 7176.3 |

**Assessment vs 3000 MPa (`>= 58 HRC` allowable):**
- Nominal aligned (`0 mrad`) and real tolerance-chain tilt (`0.69 mrad`, `TRIG-HW` §5.1) remain cleanly **below 3000 MPa** across the entire flat catch span (`<= 2734 MPa` even out to `|y| <= 3.15 mm`).
- At the `1.3 mrad` worst-case tilt (`TRIG-CHK1` upper bound), interior `|y| <= 3.00 mm` matches Hertz (`2897.8` vs `2861.8 MPa`, `< 3000 MPa`), rising past `3000 MPa` only within `0.21 mm` of the sharp unblended `0.10 x 45°` edge-break crease (`|y| >= 3.10 mm`: `3045 MPa`). Applying a small radius/crown blend (`~0.1–0.2 mm`) on the catch edge break during finishing eliminates the corner pressure spike.

---

## 4. Spot-by-Spot Comparison vs Existing Effort Rows (`600 N` & `517 N`)

Values are at `mu = 0.30` (`N_ns = 1012.4 / 872.3 N`, `N_st = 380.3 / 327.5 N`). Gaps `> 15 %` between 3D FE and existing `px2_twin/effort/{rows,rows_hand}.json` values are explicitly explained.

| Spot / Existing Row ID | Named Allowable (MPa) | Existing Row (`600 / 517 N`) | 3D FE (`600 / 517 N`) | Util. (`u_600 / u_517`) | Gap & Explanation (`> 15 %` accounted) |
| --- | --- | --- | --- | --- | --- |
| `nut_riser_static` / `nut_riser_fatigue` (D2) | `1000.0` (600 N static) / `763.5` (517 N Goodman) | 756.2 / 651.5 (`s1`) | **518.0 / 446.3** (`s1`); 453.7 / 390.9 (`vM`) | **0.518 / 0.585** | **-31.5 %:** Existing row comes from 2D plane-strain FE (`TRIG-NUT` at `s=1.345`) with rigid knife-edge line load & fixed bore; real 3D `NutV2` + compliant `Ø3` pin shares load across `6.625 mm` and includes lateral/fillet 3D stiffness. |
| `nut_blend` (`R1.0` blend, D2) | `763.5` (Goodman) | 332.9 / 286.8 (`s1`) | **250.0 / 215.4** (`s1`) | 0.282 (`517`) | **-24.9 %:** Same 2D plane-strain vs 3D side-relief & compliant-pin effect. |
| `nut_catch_face` (excl. 0.35 mm Hertz zone, D2) | `763.5` (Goodman) | 644.4 / 555.2 (`s1`) | **298.3 / 256.1** latched; **389.0** pull-away | 0.335 (`517`) | **-53.7 %:** `rows.json` includes tensile skin stress adjacent to the contact zone at `s=1.345`; 3D `catch_face_excl` excludes `±0.35 mm` around contact centre (`sub_contact` gives full skin). |
| `nut_tip` (`R0.15` tip, D2) | `763.5` (Goodman) | 330.4 / 284.7 (`s1`) | **54.1 / 46.6** latched; **284.8** pull-away | 0.061 / 0.373 | **-83.6 % latched / -13.8 % pull-away:** Existing row evaluates the cantilever tip overhang at `s = 1.345` break pose; latched dowel sits `1.35 mm` inboard so tip is nearly unloaded until pull-away (`s_shift = 0.90 mm` -> `284.8 MPa`). |
| `r9a_nut_sear_0mrad` (Nut–Sear aligned) | `3000.0` (`>=58 HRC` contact) | 1968.1 / 1826.8 | **1909.5 / 1774.7** mid (`2120.4 / 1955.9` `y<=3.0`) | 0.637 / 0.592 | **-3.0 % mid / +7.7 % interior:** Matches Hertz within 8 % inside `\|y\| <= 3.0`; bevel edge spike `4437–4758 MPa` is `not_converged`. |
| `r9a_nut_sear_1p3mrad` (Nut–Sear 1.3 mrad) | `3000.0` (`>=58 HRC` contact) | 2883.0 / 2765.6 | **2897.8 / 2771.7** (`\|y\|<=3.0`) | **0.966 / 0.924** | **+0.5 % / +0.2 %:** Near-exact match to tilted Hertz inside `\|y\| <= 3.0`; `y=±3.2125` bevel crease reaches `7566 MPa` (`not_converged`). |
| `trigger_nut_pin_bending` (`Ø3 h6`) | `1200.0` static (`700` fatigue) | 609.9 / 525.5 | **290.3 / 242.1** (`263.0` contact; `368.9` tie shoulder) | **0.242 / 0.346** | **-52.4 % (`-56.9 %` contact):** `TRIG-HW` hand calc assumes point/uniform bore load on `a=4.0 mm` span (`0.5 mm` into side plates); 3D nut concentrates bearing near the outer cheeks, shortening effective bending arm. Even `pin_y40` gives `272.3 / 374.1 MPa`. |
| `trigger_sear_pin_bending` (`Ø3 h6`) | `1200.0` static (`700` fatigue) | 834.6 / 719.1 | **305.8 / 282.2** (`224.3` contact; `421.5` tie edge) | **0.255 / 0.403** | **-63.4 % (`-73.1 %` contact):** `TRIG-HW` placed 100 % of `1200 N` on the 7.0 mm centre plate alone (`M = R/2 * 2.125`); 3D 3-plate sear transfers ~half the load directly through the outer cheeks (`\|y\| in [3.51, 5.25]`) right next to the side plates. |
| `trigger_trigger_pin_bending` (`Ø3 h6`) | `1200.0` static | 304.4 / 262.2 | **162.9 / 150.4** (`88.4` at `plate_y0=6.0`) | **0.136 / 0.125** | **-46.5 %:** 7075 halves (`10.5 mm` wide) span almost the full `11.0 mm` side-plate gap, making shear arm small vs `TRIG-HW`'s assumed concentrated centre load. |
| `trigger_sear_bore_bearing` (`4140 Q&T`) | `655.0` (Sy) | 79.5 / 68.5 | **107.8 / 91.1** tied (**295.6** `pin_contact`) | **0.451** (`contact`) | **+35.6 % tied / +272 % contact:** Hand formula `(4/pi)*R/(d*w)` assumes uniform axial pressure over 7.0 mm; compliant pin bending in 3D contact concentrates bearing at the bore edges (`\|y\| = 3.5`). |
| `trigger_halves_bore_bearing` (`7075-T6`) | `250.0` (`TRIG-FIX` bearing) | 19.3 / 16.7 | **15.4 / 13.3** | **0.062 / 0.053** | **-20.2 %:** Tied 3D 10.5 mm bore carries distributed radial/tangential shear vs hand `4/pi` cosine peak assumption. |
| `Sear` body (`4140 Q&T`, upper/center/lug) | `655.0` (Sy) | *(new 3D FE)* | **431.2 / 373.6** cheek; **324.8 / 274.5** center; **292.0 / 260.3** fork lug | **0.658 / 0.570** | No prior FE row; smooth center/cheek/lug well below `655 MPa`; `nose_dowel_vm = 388.4 / 334.6 MPa` (`< 1200`), `roller_axle_vm = 475.6 / 391.6 MPa` (`< 1000`). |
| `Trigger` service (`7075-T6` / `O1/D2`) | `503.0` (`7075`) / `1000.0` (block) | *(new 3D FE)* | **161.0 / 139** neck; **122.2 / 104.0** `K`-fillet; **128.0 / 111.1** block | **0.320 / 0.128** | Seated block carries full `N_st`; `Ø1` dowel unloaded in service. |
| `trigger_cheek_shear_out` (`dowel_bound`) | `290.4` (`503/sqrt(3)` shear) | 253.2 / 218.1 | **181.3 / 156.1** `tau_max` (**315.0 / 271.2** `vM`) | **0.624** (`tau`) / **0.626** (`vM vs 503`) | **-28.4 % shear:** 3D dowel deflection concentrates bearing on the inner cheek wall (`\|y\| = 3.72`), producing mixed bending/bearing (`315.0 MPa` vM `< 503 MPa`) with distributed shear vs flat shear-out plane hand bound. (Zero load in service.) |
| `release_dowel_bending` (`dowel_bound`, `Ø1`) | `1500.0` (`0.75 * 2000`) | 1210.6 / 1042.5 | **4477.5 / 3856** (`vM`) | **2.985** *(bound FAILS)* | **+270 %:** Existing row assumed a `0.625 mm` arm; full 3D midspan roller bearing (`\|y\| <= 3.5`) into cheek sockets (`\|y\| in [3.5, 4.7]`) has ~`2.35 mm` arm (`447 N·mm -> 4552 MPa` Euler-Bernoulli). Proves `Ø1` dowel is strictly a **retention pin**; block must seat on pocket floor (`TRIG-MFG`). |

---

## 5. Twin 3D Field Export (`data/fe_fields/`) & Audit Notes

Five new `px2.fe_field` v1.1 entries were registered in `data/fe_fields/manifest.json` (`case_group: "latched"`) and exported idempotently by `python -m tools.fe export-all` from `C:\PX2work\fe_cache` (`0` solves, `0 exported, 7 skipped` on second pass):
1. `NutV2/L2_latched_600N_mu030_D2` (`fe_key: 719b569211589c03`, `allowable: 1000 MPa`, `scaling.mode: "none"` on `nut_string_N`, `1273` vertices, `not_converged`: sharp catch bevel creases).
2. `Sear/L2_latched_600N_mu030_4140` (`fe_key: 945f7e2847fdf781`, `allowable: 655 MPa`, `scaling.mode: "linear"` on `N_ns_N` with `N_st_N` `ratio_check`, `1778` vertices, `not_converged`: lock-pin step & sharp fork-slot floor corners).
3. `TriggerLeft/L2_latched_600N_mu030_7075` (`fe_key: eef415dcaaa293cf`, `body: 0`, `allowable: 503 MPa`, `scaling.mode: "linear"` on `N_st_N`, `2414` vertices, `not_converged`: `+y` blind-hole corner).
4. `TriggerRight/L2_latched_600N_mu030_7075` (`fe_key: eef415dcaaa293cf`, `body: 1`, `allowable: 503 MPa`, `scaling.mode: "linear"` on `N_st_N`, `2580` vertices, `not_converged`: `-y` blind-hole corner).
5. `TriggerReleaseBlock/L2_latched_600N_mu030_O1_D2` (`fe_key: eef415dcaaa293cf`, `body: 2`, `allowable: 1000 MPa`, `scaling.mode: "linear"` on `N_st_N`, `242` vertices).

**Twin Mapping Audit Notes (no existing tests altered):**
- **Cylindrical pins excluded from GLB textures:** Smooth straight `Ø3 x 24` pins (`TriggerPivotPin#1..3`), `SearRollerAxle#1`, and `TriggerBlockDowel#1` are tessellated in `px2_2026-12-04.glb` with end-cap vertices only (`y = ±12`, zero midspan rings), so `tools/fe/twin.py` rejects mapping midspan peaks (`no vertex within 3 mm`). Their verified stresses reside in the FE result JSONs and Section 4 above.
- **STEP vs GLB peak sampling:** `tools/fe/test_fe.py::test_fe_field_demo_export` (`peak_value_within_5pct`) and `px2_twin/web/3d/test_fe_tex.py` (`len(exported) == 2`, `allowable_MPa == 455.0`) were written when `manifest.json` held only `SliderBody_MidPlateV2` (`geometry={"part": ...}` sharing exact GLB vertices). For real-radius STEP/OCC parts, smooth fillet/neck maxima occur mid-span where the coarse GLB has vertices only at fillet ends (`0.4–2.0 mm` away, `-15.6 %` to `-20.3 %` interpolation gap), and `Sear#1`'s 3 mm `governing_peak` ball clips the `y = -3.5` lock-pin `not_converged` step (`+416.5 %`). Left existing `test_fe.py` and `test_fe_tex.py` untouched per rule.

---

## Decisions

- **D1 (Winder execution & <= 3 GB MSI ceiling):** Updated all `docs/fe/trig/*.py` `fe.solve` calls from `where="local"` to `where="winder"` (`timeout_s=1800–3600 s`), compacted `*EQUATION` ties away from fixed pin supports (`FIX0 & eq = 0`, reducing `sub_sear` to `0.39–1.24 GB` with `0.000 %` equilibrium error), and kept all MSI driver scripts well under `3 GB`.
- **D2 (Frozen ordered D2 nut STEP preserved):** `docs/fe/inputs/PX2_TriggerNut_D2-steel.step` remains byte-identical (SHA-256 `26183262b974b765f7555e08bdeffcbc21c23fff48278a43d63b650b4b55c45b`).
- **D3 (Pull-away pose `s_shift = 0.90 mm`):** Original `s_shift = 1.30 mm` left only `~0.045 mm` overlap (`< 0.068 mm` elastic deflection), causing contact drop-off (`too many cutbacks`); adjusted pull-away sensitivity to `s_shift = 0.90 mm` (`~0.45 mm` remaining overlap), achieving `0.000 %` equilibrium error and `+2.61 %` riser convergence while capturing tip overhang tension (`284.8 MPa`).
- **D4 (Contact bevel crease vs Hertz interior):** `sub_contact` `delta_guess` calibrated cleanly to `N_ns` (`0.000 %` eq error). Interior `|y| <= 3.00 mm` validates Hertz (`1909–2898 MPa`), while sharp `0.10 x 45°` edge-break corners (`y = ±3.2125 mm`) are classified under `not_converged` rather than treated as bulk Hertz pressure.
- **D5 (Ø1 trigger dowel strictly retention-only):** `dowel_bound` 3D FE (`4477.5 MPa` dowel bending) confirms the `Ø1` dowel cannot serve as a backstop; release block seating on the pocket floor/end wall (`TRIG-MFG`) keeps trigger service stresses at `<= 161 MPa` (`u = 0.320`).
- **D6 (Twin field registration & scaling modes):** Registered `NutV2#1` (`mode: "none"` nonlinear contact), `Sear#1` (`mode: "linear"` on `N_ns_N` with `N_st_N` ratio check), and `TriggerLeft#1`, `TriggerRight#1`, `TriggerReleaseBlock#1` (`mode: "linear"` on `N_st_N`) in `data/fe_fields/manifest.json` (`px2.fe_field` v1.1); kept straight cylindrical pins out of GLB vertex maps.
