# FE-CAM: CalculiX 3D FE Verification of the Cam (Latched, Shot Peak, Dry Fire)

Frame B, mm, N, MPa. Geometry: `docs/fe/inputs/LeftCam.step` (`CAD-FIX` latest export, `6170.73 mm³`, `17.34 g` at `2810 kg/m³`), 7075-T6 (`E = 71.7 GPa`, `nu = 0.33`, `Sy = 503 MPa`, `rows.json`). Every stress and load is `simulated` on `assumed` material and support models unless marked `measured` (CAD mass/volume checks). **No CAD files were edited.**

## Plain summary (for Gabriel)

- **Normal shots at E 35 GPa (`p2_sized` and `p2_pick`) pass everywhere on the cam.** At `154 gr`, `E 35 GPa` (`p2_sized`), the primary post root reaches `356.3 MPa` (margin `1.41`) and the H1 boss root reaches `429.4 MPa` (margin `1.17`); scaled to `BAL-04` `p2_pick` (`390.5` and `452.2 MPa`, margin `1.29` and `1.11`).
- **Normal shots at E 40 GPa at the harsh `(c)` knob setting yield the H1 boss root, not the primary post.** CalculiX flips the in-house warning: the primary post root actually passes at `489.3 MPa` (margin `1.03`, vs in-house `511.7 MPa`), while the H1 boss root is `21.3 %` hotter than the old isolated submodel (`657.1 MPa`, margin `0.77`, vs in-house `541.6 MPa`). Enlarging just the H1 boss root fillet from `R0.2` to `R0.55 mm` (`fixA`, zero track or hole changes, `+0.01 g`) drops the H1 peak to `492.1 MPa` (margin `1.02`, passing at E 40 `(c)`).
- **Dry fire (`DRY-PAST (b)`) yields both posts and the primary lobe permanently at every string stiffness checked (`EA 300` and `EA 1200 kN`).** At `EA 300 kN`, elastic-plastic 7075-T6 CalculiX shows `5778` yielded nodes (`3.86 %` max plastic strain at the H1 boss root and `0.11 %` at the primary post root). At `EA 1200 kN`, `37751` nodes yield (`41.2 %` plastic strain, gross plastic collapse).
- **Resizing the cam bosses alone does not survive EA 300 dry fire.** A clean `R5.2` primary post with a smooth tangent lug and `R0.28` root cuts the post stress in half (`1014.7 -> 509.0 MPa`, lug `388.7 MPa`), but enlarging H1 (`R8.0 -> R10.2`, `R0.55` root) still leaves `979.5 MPa` at the H1 root and `828.0 MPa` on the `4.2 mm` primary lobe because the H1 boss cantilevers below the lobe. Surviving `EA 300` without moving `ExtLimbClamp` requires either bridging H1 to the `R11` disc (blocking a looped cable eye) or a dry-fire stop.

## 1. Geometry and mirror verification

- `docs/fe/inputs/LeftCam.step` matches `data/cad_exports/2026-12-04_TWIN-1C_cam/cam_mass_properties.json` (`CAD-FIX` latest cam with `Fillet4` restored): STEP volume `6170.733 mm³` vs CAD `6170.655 mm³` (`+0.00126 %`), COM difference in frame B `0.00011 mm` vs CAD and `0.00497 mm` vs GLB (`px2_2026-12-04`).
- `MirrorLeftCam` is verified as the exact `y = 0` reflection of `LeftCam`: CAD volume difference `0.0078 mm³`, `com_y` sum `-0.00001 mm`, GLB bounding-box mirror error `0.000 mm`, GLB median vertex mirror distance `0.000000 mm` (`p95 = 0.162 mm` from tessellation).
- **Non-converged sharp inside corner:** the `z_part = 0` step where the `R11` disc/lug top meets the primary lobe/H1 hub flank (`(-3.085, 11.020, 0.000)` part frame; `B(-63.051, 73.702, 23.317)`) has no CAD fillet (`CAD-A.md`). Three-density probe (`latched_E35_p2_sized`, `h = 0.50 -> 0.25 -> 0.125 mm`): **`345.64 -> 481.92 -> 685.91 MPa`**. Flagged as `not_converged` in all field exports and never reported as a converged stress.

## 2. Load cases, equilibrium, and convergence

All baseline cases use the sized-string build `p2_sized` (merged) for latched & E 35 shot peak, `AS-SIZE-FE` `(c)` for E 40 shot peak, and `DRY-PAST (b)` for dry fire, with each pose's own wrapped string/cable paths and cord departure directions from the twin sims. Supports: frictionless radial pin (`fix cyl x, y`) on the `Ø10` bore plus midplane `z` lock.

| Case (`docs/fe/cam/results.json`) | `Tp` / `Ts` / `axle` (N) | Peak vM (MPa) & spot | Two-density check (`h_peak`) | Eq. err (%) | Margin (`503`) |
|---|---|---|---|---|---|
| `latched_E35_p2_sized` (`aaf8c882fe0ec4c3`) | `170.6` / `490.0` / `659.6` | `172.18` (H1 root) | `+2.48 %` (`0.035 mm`) ✔ | `0.0` | `2.92` |
| `latched_E40_p2_sized` (linear `× 40/35`) | `195.0` / `560.0` / `753.9` | `196.78` (H1 root) | `+2.48 %` (scaled) ✔ | `0.0` | `2.56` |
| `shot_154gr_E35_p2_sized` (`884117a1f7a848d0`) | `617.0` / `1245.0` / `1633.0` | `429.44` (H1 root) | `-0.43 %` (`0.037 mm`) ✔ | `0.0` | `1.17` |
| `shot_154gr_E35_post_root_conv` (`83ee9a53aa60e844`) | `617.0` / `1245.0` / `1633.0` | `354.83` (post root) | `+1.80 %` (`0.036 mm`) ✔ | `0.0` | `1.42` |
| `shot_154gr_E40_c` (`229154f440823dec`) | `848.5` / `1829.8` / `2297.9` | `657.07` (H1 root) | `+2.78 %` (`0.035 mm`) ✔ | `0.0` | **`0.77`** |
| `dry_fire_EA300_b_elastic` (`5e9f9dc0d9bb63a6`) | `1756.7` / `3442.8` / `4504.8` | `1188.78` (H1 root) | `-0.42 %` (`0.037 mm`) ✔ | `0.0` | **`0.42`** |
| `dry_fire_EA300_b_plastic` (`d20b1d424f541577`) | `1756.7` / `3442.8` / `4504.8` | `578.62` (peak `peeq 3.86 %`) | `7075-T6` plastic (`5778` nodes) | `0.0` | **yields** |
| `dry_fire_EA1200_b_elastic` (`04b5c732b4414145`) | `3616.4` / `7283.7` / `9450.4` | `2760.51` (H1 root) | `+4.03 %` (`0.042 mm`) ✔ | `0.0` | **`0.18`** |
| `dry_fire_EA1200_b_plastic` (`49435b2a85bea971`) | `3616.4` / `7283.7` / `9450.4` | `612.40` (`peeq 41.16 %`) | `7075-T6` plastic (`37751` nodes) | `0.0` | **collapse** |

Linear `BAL-04` / `STR-03` `p2_pick` bridge (`reference_p2_pick_bridge`):
- `latched_E35_p2_pick` (`Tp 179.8 / Ts 501.5 / axle 680.0 N`): post root `104.24 MPa` (`4.83`), H1 root `176.22 MPa` (`2.85`).
- `latched_E40_STR03` (`Ts 501` full draw / `640 N` rear stop): H1 root `176.04 MPa` (`2.86`) / `224.88 MPa` (`2.24`).
- `shot_154gr_E35_p2_pick` (`Tp 679.0 / Ts 1311.0 / axle 1702.0 N`): post root `390.49 MPa` (`1.29`), H1 root `452.21 MPa` (`1.11`).

## 3. Spot-by-spot comparison against `px2_twin/effort/rows.json`

Allowables (`rows.json`, `assumed`): `7075-T6 Sy = 503.0 MPa` for all rows except `cam_bore_shear_out`, which uses `290.231 MPa` (`7075-T6` shear yield).

### 154 gr shot peak at E 40 GPa `(c)` (`shot_154gr_E40_c`, `Tp 848.5 / Ts 1829.8 / axle 2297.9 N`)

| Spot (`rows.json` id) | FE (MPa) | In-house (MPa) | Ratio (FE / IH) | Gap (%) | Margin FE | Margin IH |
|---|---|---|---|---|---|---|
| Primary post root R0.2 (`cam_post_root`) | `489.34` | `511.74` | `0.956` | `-4.4 %` | `1.03` | **`0.98`** |
| Primary post groove (`cam_post_groove`) | `229.62` | `233.82` | `0.982` | `-1.8 %` | `2.19` | `2.15` |
| Post lug & pillar (`cam_post_lug`) | `357.01` | `379.92` | `0.940` | `-6.0 %` | `1.41` | `1.32` |
| H1 boss root R0.2 (`cam_h1_boss_root`) | **`657.07`** | `541.55` | `1.213` | **`+21.3 %`** | **`0.77`** | **`0.93`** |
| H1 cable groove (`cam_h1_groove`) | `189.61` | `174.47` | `1.087` | `+8.7 %` | `2.65` | `2.88` |
| `Ø6.97` hole wall (`cam_h1_hole_wall`) | `185.91` | `156.42` | `1.189` | **`+18.9 %`** | `2.71` | `3.22` |
| H1 lobe (`cam_h1_lobe`) | `500.52` | `403.96` | `1.239` | **`+23.9 %`** | `1.00` | `1.25` |
| Bore sleeve bearing `|s_rr|` (`cam_bore_sleeve_bearing`) | `49.92` | `34.83` | `1.433` | **`+43.3 %`** | `10.08` | `14.44` |
| Bore sleeve bearing vM (`cam_bore_sleeve_bearing`) | `87.94` | `34.83` | `2.525` | **`+152.5 %`** | `5.72` | `14.44` |
| Bore shear-out `tau_max` (`cam_bore_shear_out`, `290.2`) | `48.88` | `30.39` | `1.608` | **`+60.8 %`** | `5.94` | `9.55` |
| `1.0 mm` hub-groove wall (`cam_bore_hub_groove_wall`) | `47.19` | `108.87` | `0.433` | **`-56.7 %`** | `10.66` | `4.62` |

### Summary across remaining design cases (`FE MPa` / `ratio` / `FE margin`)

| Spot | Latched E 35 (`p2_sized`) | Latched E 40 (`p2_sized`) | 154 gr E 35 (`p2_sized`) | Dry fire EA 300 `(b)` (elastic) | Dry fire EA 1200 `(b)` (elastic) |
|---|---|---|---|---|---|
| `cam_post_root` | `98.9` (`0.96`, `5.08`) | `113.1` (`0.96`, `4.45`) | `356.3` (`0.96`, `1.41`) | **`1014.7`** (`0.96`, **`0.50`**) | **`2042.0`** (`0.94`, **`0.25`**) |
| `cam_post_groove` | `46.2` (`0.98`, `10.89`) | `52.8` (`0.98`, `9.53`) | `183.3` (`1.08`, `2.74`) | **`521.8`** (`1.08`, **`0.96`**) | **`968.9`** (`0.97`, **`0.52`**) |
| `cam_post_lug` | `72.2` (`0.95`, `6.97`) | `82.5` (`0.95`, `6.10`) | `260.0` (`0.94`, `1.94`) | **`740.3`** (`0.94`, **`0.68`**) | **`1534.3`** (`0.95`, **`0.33`**) |
| `cam_h1_boss_root` | `172.2` (`1.19`, `2.92`) | `196.8` (`1.19`, `2.56`) | `429.4` (`1.17`, `1.17`) | **`1188.8`** (`1.17`, **`0.42`**) | **`2760.5`** (`1.28`, **`0.18`**) |
| `cam_h1_groove` | `50.4` (`1.08`, `9.99`) | `57.6` (`1.08`, `8.74`) | `130.9` (`1.10`, `3.84`) | `362.1` (`1.10`, `1.39`) | **`783.9`** (`1.13`, **`0.64`**) |
| `cam_h1_hole_wall` | `49.0` (`1.17`, `10.27`) | `56.0` (`1.17`, `8.98`) | `126.6` (`1.19`, `3.97`) | `350.4` (`1.19`, `1.44`) | **`741.1`** (`1.19`, **`0.68`**) |
| `cam_h1_lobe` | `131.1` (`1.21`, `3.84`) | `149.8` (`1.21`, `3.36`) | `328.6` (`1.20`, `1.53`) | **`909.6`** (`1.20`, **`0.55`**) | **`2134.7`** (`1.33`, **`0.24`**) |
| `cam_bore_sleeve_bearing` (`|s_rr|`) | `19.4` (`1.94`, `25.89`) | `22.2` (`1.94`, `22.65`) | `35.7` (`1.44`, `14.08`) | `99.9` (`1.46`, `5.04`) | `241.2` (`1.68`, `2.08`) |
| `cam_bore_shear_out` | `15.0` (`1.72`, `19.31`) | `17.2` (`1.72`, `16.89`) | `33.4` (`1.55`, `8.70`) | `92.5` (`1.55`, `3.14`) | `212.0` (`1.70`, `1.37`) |
| `cam_bore_hub_groove_wall` | `8.7` (`0.28`, `57.82`) | `9.9` (`0.28`, `50.60`) | `34.4` (`0.44`, `14.63`) | `98.0` (`0.46`, `5.13`) | `215.5` (`0.48`, `2.33`) |

### Explanations for gaps > 15 %

- **`cam_h1_boss_root` (`+16.5 %` to `+28.1 %`), `cam_h1_lobe` (`+19.6 %` to `+32.8 %`), `cam_h1_hole_wall` (`+17.0 %` to `+19.1 %`):** `cam_h1_fe_r02.json` was a cut-out local submodel clamped `1 mm` into the lobe with only `Ts` applied, ignoring compliance of the primary lobe/R11 disc and the `Tp` load path around the R8 hub. In the full-cam sensitivity probe (`154 gr E35`), even `post_only` gives `429.4 MPa` at the H1 root vs `368.5 MPa` in-house (`+16.5 %`), confirming the submodel boundary clamping artificially stiffened the lobe. Additionally, at `latched` vs `shot_peak`, the cable angle shifts by `90°` (`a_s = 304.9°` vs `214.9°`), changing the R11-to-H1 load split.
- **`cam_bore_sleeve_bearing` (`+43 %` to `+94 %` in `|s_rr|`, `+83 %` to `+162 %` in vM) & `cam_bore_shear_out` (`+55 %` to `+72 %`):** `rows.json` uses uniform-thickness hand averages (`2*F/(pi*r*t)` cosine bearing and `F/(2*wall*t)` average shear), whereas the real cam is asymmetric in `z` (cable layer `z <= 0`, primary layer `z >= 0`), concentrating radial bearing and shear stress at the `z = -4.2 mm` bore edge. Both stay well below allowables (`margin >= 2.08` bearing, `>= 1.37` shear-out even at `EA 1200 kN`).
- **`cam_bore_hub_groove_wall` (`-52 %` to `-72 %`):** `rows.json` is an upper-bound fixed-fixed strip estimate for the unused `R7.5` hub groove that `CAD-A` removed.

## 4. Cam functions and smallest non-CAD fix checks

**Cam functions to preserve (`DESIGN_LOCK` §2 & `CAD-A`):**
1. Primary string track (`R10` dead-end / lobe track, `z_part = 0.6..3.6`) and `R4.0` solid primary post (`R2.5` groove bottom, `R1.49` corners);
2. Cable track (`R11` disc groove `140.76°..344.86°`, `z_part = -3.6..-0.6`, `-2.5°` lug edge keeping `1.45 mm` free-cable clearance) and H1 cable boss (`R8.0`);
3. Machining/assembly fixture bores: `Ø6.97` H1 through-hole and `Ø10` axle bore;
4. Groove fillets (`R1.49` / `R1.0` / `R0.2` roots) and `z_part` envelope `[-4.2, +4.2]` (`0.38 mm` clearance to `ExtLimbClamp` at `z_B = 27.9`);
5. Cam mass (`17.34 g`) and axle inertia (`Izz = 6557 g·mm²`) that feed the shot dynamics.

**FE-checked non-CAD geometry candidates (`docs/fe/cam/cam_fix_geom.py`, `cam_fixb_geom.py`):**

| Candidate | Change (functions kept) | Mass / `Izz` (`g` / `g·mm²`) | Before -> After peak stresses (MPa) | Margin & Verdict |
|---|---|---|---|---|
| `fixA_154_E40_h1r055` (`576bf4c2222efb14`, `154 gr E40 c`) | H1 root fillet `R0.2 -> R0.55 mm` only (all tracks, holes, post unchanged) | `17.34 -> 17.35` (`+0.08 %`) / `6557 -> 6567` (`+0.15 %`) | H1 root `657.1 -> 492.1`; post root `489.3 -> 465.0`; H1 lobe `500.5 -> 435.9` | **PASS** (`1.02` H1, `1.08` post; converged `+5.0 %`, eq `0.0 %`) |
| `fixB_dry_EA300_r52_h102` (`cd672c3ed1e04231`, `EA 300 dry fire b`) | Primary post `R4.0 -> R5.2` + smooth tangent lug + `R0.28` root; H1 `R8.0 -> R10.2` + `R0.55` root (`Ø6.97` & `Ø10` kept) | `17.34 -> 19.45` (`+12.2 %`) / `6557 -> 7575` (`+15.5 %`) | Post root `1014.7 -> 509.0`; lug `740.3 -> 388.7`; post groove `521.8 -> 288.2`; H1 root `1188.8 -> 979.5`; H1 lobe `909.6 -> 828.0` | **Primary post ~passes (`R5.3`/`R0.3`); H1 & lobe STILL FAIL (`0.51` / `0.61`)** |

**What `fixB` proves for Gabriel's dry-fire decision:** growing the primary post to `R5.2–5.3` with a tangent lug fixes the primary post, but growing the H1 boss radially (`R8.0 -> R10.2`) does not stop `EA 300` dry-fire yielding because the cantilevered `4.2 mm` primary lobe bends (`828–980 MPa`). Keeping the cam safe in dry fire without colliding with `ExtLimbClamp` (`+z`) or blocking a looped cable eye (`H1`) points to a physical dry-fire stop (`DRY-PAST` §5) or an axial/pin-type cable anchor rather than a minor boss resize.

## 5. Twin fields (`data/fe_fields/`)

Exported `px2.fe_field` v1.1 for `LeftCam#1` and `MirrorLeftCam#1` (by `y = 0` reflection) onto mesh set `px2_2026-12-04` (`glb_sha256: f4db1dad...`) and registered in `data/fe_fields/manifest.json` (`python -m tools.fe export-all` runs idempotently without calling `fe.solve`):
- `latched_E35_p2_sized` (`case_group: "latched"`, `scaling.mode: "linear"`, `channel: "Ts_N"`, `ratio_check` on `Tp_N` `tol = 0.15`);
- `shot_154gr_E35_p2_sized` (`case_group: "shot_peak"`, `scaling.mode: "linear"`, `channel: "Ts_N"`, `ratio_check` on `Tp_N` `tol = 0.15` — covers `154 / 250 / 400 gr` shots within `6.5 %` of ref `Tp/Ts`, well inside `tol = 0.15`);
- `dry_fire_EA300_b_plastic` (`case_group: "dry_fire"`, `scaling.mode: "none"` — nonlinear elastic-plastic, never scaled).
All three mark the `z = 0` R11 hub step sharp inside corner as `not_converged` (`[345.64, 481.92, 685.91] MPa`).

## Decisions

1. **Per-`case_group` linear scaling (`mode: "linear"` on `Ts_N` with `ratio_check` on `Tp_N`) instead of `superposition`:** `Tp/Ts` shifts `42 %` between `latched` (`0.348`) and `shot_peak` (`0.496`), but varies only `±6.5 %` across `154 / 250 / 400 gr` bolts and `E 35 / E 40` within `shot_peak` (`0.464..0.518`). Splitting `latched` and `shot_peak` into separate manifest fields keeps each within `tol = 0.15` with exact `mode: "linear"` scaling (`fe_stress.js` selects one field per `case_group`).
2. **`p2_sized` as the primary FE load set, bridged linearly to `BAL-04` `p2_pick` and `STR-03`:** `STR-MODEL` is merged, so `p2_sized` (`154 gr E 35`) is the active sized-string baseline; linear bridging gives `p2_pick` numbers directly (`452.2 MPa` H1 root, `390.5 MPa` post root).
3. **`fixA` (`H1 R0.55` fillet) and clean `fixB` (`R5.2` smooth tangent lug + `R10.2` H1) kept as FE-only verification (`docs/fe/cam/cam_fix_geom.py`, `cam_fixb_geom.py`), no CAD edited:** `fixA` passes `154 gr E 40 (c)` cleanly (`margin 1.02`); `fixB` proves that dry-fire survival at `EA 300 kN` cannot be achieved by boss enlargement alone without a dry-fire stop or cable-anchor redesign, leaving the dry-fire decision to Gabriel (`DESIGN_LOCK` §2).
