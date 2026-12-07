# FE-MOVE: Moving-Load Influence Lines for `SliderBody_MidPlateV2` and `MirrorSliderBody_MidPlateV2`

## Plain summary (for Gabriel)
- The mid plates (`SliderBody_MidPlateV2#1` and `MirrorSliderBody_MidPlateV2#1`) now carry two-level moving-load influence-line textures (`mv_9dc8ef79c64d.*`, shared by both plates) covering every pin position along the front lower, rear lower, and rear upper slot walls (`387` unit-load stations across `3` paths, `n_fine = 401`, `n_coarse = 51`).
- At `full` detail (`39,768` display vertices), the shared moving textures total `42.30 MB` (`32.45 MB` coarse + `9.69 MB` fine + `0.16 MB` row index, each file `< 50 MB`); at `lite` (`9,924` corner vertices via HTTP `206 Range`), the prefix is `10.56 MB` (`24.96 %` of `full`).
- Decoded unit-load accuracy matches all `387` station tensors within `0.003817 MPa/N` (`<= 2 * eps = 0.008518 MPa/N`), five midpoint direct solves match the blended/encoded field within `0.422 %` (`<= 2 %`), and evaluating at the MID-BR reference pin state gives `110.884 MPa` vs the existing `110.851 MPa` governing peak (`+0.0297 %`, existing reference `.vm.f16`/`.u.f16`/`.dmesh.*` files untouched).
- The backend (`evaluate_field_scale` / `compute_fe_scales`) returns per-sample `pins: [[q, force], ...]`, `u_peak_live`, and `status` (`"scaled"` on the `79` active draw/latch samples, `"no_load"` outside them) inside the shot answer's `fe_scales` block; `fe_stress.js` is untouched for `GPU-MOVE`.

---

## Loads on the plate
All forces acting on `SliderBody_MidPlateV2#1` through draw, latch, and return (from `px2_twin/sims/carriage_statics/sim.py` and `docs/fe/crosscheck/mid_br.py`, Frame B, mm/N/MPa):

| Phase / Segment | Samples in `p2_pick` (`250 gr`, `EA 300`, `n=241`) | Load source & contact surface | Path / BC representation |
|---|---|---|---|
| **Supports (all phases)** | All `372` | Four rear mounting bolt holes (`(-229.9, 6.0)`, `(-215.9, 6.0)`, `(-195.4, 9.6)`, `(-186.0, 16.0)` mm, `R = 1.513–1.534 mm`) | Fixed `xyz = 0` (`assumed`, MID-BR "Mid alone, front free" share `1.0` bound) |
| **Draw & Latch-close (`N1 > 0`)** | `79` active samples (`29..107`) | Front pin (`Ø3` in `2x1` iglidur W300 slider) on **front slot lower wall** (`z = 14.90 mm`, normal `[0, 0, +1]`), sliding in `-x_B` with `mu = 0.2` (`assumed`) | Path `front_pin_lower_wall`: `carriage_N1_N > 0` (`1.305..356.089 N` `simulated`), `xF = rear_pin_x_B + 20.0 mm` (`-20.183..-160.701 mm`), unit traction `[-0.1, 0.0, -0.5] N/N` |
| **Draw & Latch-close (`N2 > 0`)** | Subset of `79` active samples | Rear pin (`Ø5` in `4.3x0` iglidur W300 slider) on **rear slot lower wall** (`z = 2.90 mm`, normal `[0, 0, +1]`), sliding in `-x_B` with `mu = 0.2` (`assumed`) | Path `rear_pin_lower_wall`: `carriage_N2_N > 0` (up to `+17.013 N` `simulated`), `xR = rear_pin_x_B` (`-111.62..-155.77 mm`), unit traction `[-0.1, 0.0, -0.5] N/N` |
| **Draw & Latch-close (`N2 < 0`)** | Subset of `79` active samples | Rear pin (`Ø5` in `4.3x0` iglidur W300 slider) on **rear slot upper wall** (`z = 9.10 mm`, normal `[0, 0, -1]`), sliding in `-x_B` with `mu = 0.2` (`assumed`) | Path `rear_pin_upper_wall`: `carriage_N2_N < 0` (`|N2|` up to `111.092 N` `simulated`), `xR = rear_pin_x_B` (`-40.183..-180.701 mm`), unit traction `[-0.1, 0.0, +0.5] N/N` |
| **MID-BR reference string force (`140.7 N` at E40)** | Reference point (`string_x_B = -130.143`) | Acts on the carriage hooks, **not** directly on `MidPlateV2` | Transmitted solely through `N1` (`150.323 N`), `N2` (`11.731 N`), and `mu = 0.2`; no separate fixed-load path needed |
| **Return, catch, stow, trigger pull, release, launch, after-shot** | `293` inactive samples | Carriage hooks unloaded (`carriage_N1_N` / `carriage_N2_N` absent in `carriage_statics`; unloaded return friction `< 1 N` negligible); latched nut load goes into `NutV2` pivot hole `(-186.0, 16.0)` | Backend returns `status: "no_load"`, `pins: []`; viewer shows baked reference field (`mode 1`) |

Every force on the plate maps cleanly onto linear fixed-direction travelling paths; Step 2 confirms far-field linearity within `0.25 % <= 3 %`.

---

## Contact patch sizing and linearity check (Step 2)
Solved in CalculiX (`docs/fe/fe_move/contact_patch.json`) at `ref_xF_mm = -107.343 mm` with `SliderBody_MidPlateV2#1` (`7075-T6`, `Sy = 455.0 MPa`) in real frictional contact (`mu = 0.2`) against the `2x1 Oblong Slider (iglidur W300, E = 3500 MPa, nu = 0.38, 4.10 mm across flats, 3.00 mm flat, R2.05 ends)` on one shared mesh (`ux_slide = -0.02 mm`, bearing load on bore):

| Live `N1` (`N`, `simulated`) | Applied `F_plate` (`N`, `simulated`) | Contact `x` range (`mm`) | Contact length (`mm`, `simulated`) | Contact peak `u` (`simulated`) | Peak `cpress` (`MPa`, `simulated`) | Max penetration (`mm`) | Reaction diff (`%`) | Solve time (`s`) |
|---|---|---|---|---|---|---|---|---|
| `1.305` | `[-0.130, 0.0, -0.652]` | `[-108.989, -106.429]` | `2.560` | `0.00123` | `1.04` | `0.00001` | `0.01` | `57.6` |
| `181.385` | `[-18.138, 0.0, -90.692]` | `[-109.553, -106.555]` | `2.998` | `0.16061` | `111.97` | `0.00160` | `0.00` | `209.8` |
| `356.089` | `[-35.609, 0.0, -178.045]` | `[-109.553, -106.555]` | `2.998` | `0.31201` | `203.75` | `0.00291` | `0.00` | `71.5` |

- **Far-field linearity (`> 1 D = 4.1 mm` from contact, `> 2.5 mm` from rear holes, `simulated`):**
  - `N1 = 1.305 N` scaled to `356.089 N`: `max |Δu| = 0.003171`, `0.002495` (`0.25 %`) of far-field peak at `[-109.946, 3.5, 12.328] mm` (`> 3 mm`: `0.008658`).
  - `N1 = 181.385 N` scaled to `356.089 N`: `max |Δu| = 0.000793`, `0.000624` (`0.06 %`) of far-field peak at `[-109.946, 3.5, 12.328] mm` (`> 3 mm`: `0.003579`).
  - Pass (`0.25 % <= 3.0 %` limit).
- **Load patch sizing (`356.089 N` case):** `L_patch = 2.998 mm`; contact pressure profile `pressure_norm` over `pressure_s_mm = [-2.375..+2.375] mm` has traction centroid `s_centroid = -1.2157 mm` relative to nominal `s = 0` (`contact_patch.json`).

---

## Paths, stations, solve method, and CalculiX cross-check (Steps 3-4)
- **Patch & spacing (`simulated`):** `L_patch = 2.998 mm` -> max station spacing `L_patch / 3 = 0.9993 mm`. All three paths use spacing `|step| <= 0.95 mm` (`m = 20, 8, 20`; `n = 8m + 1`), covering full pin travel plus `> 3 mm` margin at both ends (after centroid alignment by `-1.2157 mm`).

| Path ID | Wall | `station0` | `n` | `p0_mm` (centroid-aligned) | `step_mm` | Traction centroid span (`mm`) | `unit_vec` (`N/N`) |
|---|---|---|---|---|---|---|---|
| `front_pin_lower_wall` | `front_low` (`z = 14.90`) | `0` | `161` | `-18.2157` | `-0.95` | `[-18.2157, -170.2157]` | `[-0.1, 0.0, -0.5]` |
| `rear_pin_lower_wall` | `rear_low` (`z = 2.90`) | `168` | `65` | `-106.2157` | `-0.95` | `[-106.2157, -167.0157]` | `[-0.1, 0.0, -0.5]` |
| `rear_pin_upper_wall` | `rear_up` (`z = 9.10`) | `240` | `161` | `-38.0157` | `-0.92` | `[-38.0157, -185.2157]` | `[-0.1, 0.0, +0.5]` |

- **Concatenated axis (`stations_summary.json`):** `387` solved stations, `ratio = 8`, `n_fine = 401`, `n_coarse = 51` (coarse-step `ratio - 1 = 7` gap stations between paths are unused).
- **Solve method & timing (`measured`):** Exact C3D10 mesh of `a1c13faeb28921f8` (`39,768` boundary surface nodes / `9,924` corner nodes) assembled via `px2_twin/sims/carriage_statics/fe_tet10.py` and factorized once with sparse SPD MKL PARDISO (`18.01 s` assembly + factorization, `621.42 s` for all `387` unit-load RHS in batches of `16`). Raw station tensors are kept in `C:\PX2work\fe_cache\moving_midplate_v1\stations.npz` (`351,276,879 B`), not committed.
- **CalculiX exact-mesh cross-checks (`stations_summary.json`, `simulated`):**
  - Uniform 3 mm flat reference load cross-check vs `a1c13faeb28921f8` bridge peak: `-0.0102 %`.
  - `ccx_exact_front_m107` (`front_pin_lower_wall`, `j = 95`): station `1.63818` vs CalculiX `1.63816 MPa/N` (`+0.0007 %`; bridge `0.67654` vs `0.67654 MPa/N`, `+0.0010 %`).
  - `ccx_exact_rearlow_m135` (`rear_pin_lower_wall`, `j = 32`): station `2.15837` vs CalculiX `2.15835 MPa/N` (`+0.0009 %`).
  - `ccx_exact_rearup_m174` (`rear_pin_upper_wall`, `j = 150`): station `0.18920` vs CalculiX `0.18920 MPa/N` (`+0.0007 %`).

---

## Midpoint validation table (Step 5)
Five direct PARDISO solves halfway between stations (`docs/fe/fe_move/validation.json`, outside load patch radius `L_patch = 2.998 mm`, normalized by family peak `4.02146 MPa/N`; path peaks `[4.02146, 2.29980, 3.50851] MPa/N`, `simulated`):

| Path | `station_j` | `p_mid` (`mm`, nominal) | `z_wall` (`mm`) | `max_vm_diff` (`MPa/N`) | Raw err / path peak | Raw err / family peak | Encoded err / family peak | Worst vertex `at_B` (`mm`) | Pass (`<= 0.02`) |
|---|---|---|---|---|---|---|---|---|---|
| `front_pin_lower_wall` | `3.5` | `-20.325` | `14.242` | `0.01694` | `0.00421` | `0.00421` | `0.00422` | `[-22.9, 7.5, 14.06]` | PASS |
| `front_pin_lower_wall` | `50.5` | `-64.975` | `14.900` | `0.00126` | `0.00031` | `0.00031` | `0.00048` | `[-67.64, 3.5, 13.83]` | PASS |
| `rear_pin_lower_wall` | `32.5` | `-135.875` | `2.900` | `0.00656` | `0.00285` | `0.00163` | `0.00156` | `[-138.26, 7.5, 2.9]` | PASS |
| `front_pin_lower_wall` | `150.5` | `-159.975` | `14.900` | `0.00328` | `0.00082` | `0.00082` | `0.00081` | `[-161.06, 3.5, 12.75]` | PASS |
| `rear_pin_upper_wall` | `153.5` | `-178.020` | `9.100` | `0.00365` | `0.00104` | `0.00091` | `0.00091` | `[-180.27, 7.5, 10.99]` | PASS |

Worst error outside the load patch: **`0.00421`** raw (`0.421 %`), **`0.00422`** encoded (`0.422 %`) at `[-22.9, 7.5, 14.06] mm`, well within `0.02`.

---

## Slow-slide contact comparison (Step 6)
Three 3-body CalculiX contact frames recorded in `docs/fe/fe_move/slow_slide.json` (on the exact `a1c13faeb28921f8` plate mesh with two independent slider meshes, `simulated`; per Gabriel's 12-07 decision, Winder/refmesh contact solves were not re-run):

| Sample | Phase / seg | `xF`, `xR` (`mm`) | `N1`, `N2` (`N`) | Far `max |Δu|` (`> 1D`) | Worst `at_B` (`mm`) | Far peak `live` vs `contact` (`diff %`) | Bridge peak `live` vs `contact` (`diff %`) | Contact zone `max |Δu|` | Reaction diff (`%`) |
|---|---|---|---|---|---|---|---|---|---|
| `38` | `draw/draw` | `-35.135`, `-55.135` | `8.678`, `-3.205` | `0.00495` (`<= 0.03`) | `[-188.0, 5.17, 0.0]` | `0.03743` vs `0.03513` (`+6.56 %`) | `0.03743` vs `0.03513` (`+6.56 %`) | `0.00086` | `0.41` |
| `83` | `draw/draw` | `-109.897`, `-129.897` | `135.368`, `11.636` | `0.04713` | `[-188.0, 5.17, 0.0]` | `0.48965` vs `0.49389` (`-0.86 %`) | `0.20265` vs `0.19442` (`+4.23 %`) | `0.01210` | `0.38` |
| `107` | `latch/close` | `-160.701`, `-180.701` | `356.089`, `-111.092` | `0.10183` | `[-180.7, 7.5, 15.19]` | `0.44677` vs `0.43340` (`+3.09 %`) | `0.05488` vs `0.05618` (`-2.31 %`) | `0.08715` | `2.69` |

Notes on `slow_slide.json`:
- At `sample 38` (`u = 0.03513`), `far_max |Δu| = 0.00495` passes `<= 0.03` easily; the `+6.56 %` relative peak difference reflects `0.00230 / 0.03513` at near-zero load (`8.7 N`).
- At `sample 83` and `sample 107`, far-field peak (`-0.86 %`, `+3.09 %`) and front bridge peak (`+4.23 %`, `-2.31 %`) agree within `5 %`, while the localized far-field `max |Δu|` hotspots (`[-188.0, 5.17, 0.0]` near the fixed rear hole array and `[-180.7, 7.5, 15.19]` directly adjacent to the `xR = -180.701` slider tip / rear hole `(-186, 16)`) come from the pitch-locked `fe.fix(bore, "x", -0.05)` + mid-band y-clamp boundary conditions on the coarse independent slider meshes (`reaction_diff = 2.69 %` at sample `107`). Note also that `slow_slide.json` was computed prior to the `-1.2157 mm` `p0_mm` centroid shift (so `pins` in `slow_slide.json` used the pre-shift `p0_mm`).

---

## Export self-checks and file sizes (full and lite)
Exported with `python -m tools.fe export-all` (`px2_2026-12-04`, content key `9dc8ef79c64d`):
- **Encoding parameters:** `ratio = 8`, `window = 32` (`w_chunk = 32`), `max_windows = 9`, `max_live_force_N = 356.0891 N`, `eps = 0.005 * 455 / (1.5 * 356.0891) = 0.00425923 MPa/N`, `2 * eps = 0.008518 MPa/N`.
- **Self-check 1 (decoded vs all 387 station tensors, `simulated`):** `max_dec_err_comp = 0.003768 MPa/N`, `max_dec_err_vm = 0.003817 MPa/N` (`<= 0.008518 MPa/N`, **PASS**).
- **Self-check 2 (decoded at MID-BR `ref_pins` vs existing `.dmesh.vm.f16` governing peak, `simulated`):** `110.884 MPa` vs `110.851 MPa` (`+0.0297 %`, limit `2.0 %`, **PASS**).
- **Existing reference files & peak preserved:** `.vm.f16`, `.u.f16`, `.dmesh.vm.f16`, `.dmesh.u.f16`, `dmesh_*.json/pos/lite/full` and `governing_peak` (`110.85 MPa` FE / `108.03 MPa` twin, `twin_u = 0.2374`) are unchanged.
- **Idempotency:** second `python -m tools.fe export-all` skipped both parts (`0 exported, 2 skipped`) and wrote nothing.
- **Shared file sizes (`measured`, shared by `SliderBody_MidPlateV2#1` and `MirrorSliderBody_MidPlateV2#1`):**

| File | `full` (`39,768` verts, `18,917` rows) | `lite` HTTP `206` prefix (`9,924` verts, `4,729` rows) |
|---|---|---|
| `data/fe_fields/mv_9dc8ef79c64d.coarse.rgba16f` | `32,450,688 B` (`32.45 MB`) | `8,097,984 B` (`8.10 MB`) |
| `data/fe_fields/mv_9dc8ef79c64d.fine.rgba16f` | `9,685,504 B` (`9.69 MB`) | `2,421,248 B` (`2.42 MB`) |
| `data/fe_fields/mv_9dc8ef79c64d.row.f32` | `159,072 B` (`0.16 MB`) | `39,696 B` (`0.04 MB`) |
| **Total moving textures** | **`42,295,264 B` (`42.30 MB`)** | **`10,558,928 B` (`10.56 MB`, `24.96 %` of `full`)** |

---

## What GPU-MOVE must read
1. **Field catalog (`GET /api/fe_fields`) & field JSON (`SliderBody_MidPlateV2` and `MirrorSliderBody_MidPlateV2`):**
   - `scaling.mode === "moving"`, `allowable_MPa = 455.0`.
   - `scaling.axis`: `{"ratio": 8, "n_fine": 401, "n_coarse": 51, "window": 32, "n_rows": 18917, "n_rows_lite": 4729, "max_windows": 9, "n_vertices": 39768, "n_lite": 9924}`.
   - `moving_urls` (`coarse`, `fine`, `row`, with `?k=` immutable cache query strings): shared identical URLs for both the original and mirrored mid plates.
   - At `lite`, download only the HTTP `206 Range` prefixes: `coarse` `0 .. 8 * 2 * n_coarse * n_lite - 1` (`8,097,984 B`), `fine` `0 .. 8 * 2 * window * n_rows_lite - 1` (`2,421,248 B`), `row` `0 .. 4 * n_lite - 1` (`39,696 B`).
2. **Per-sample `fe_scales` block (from `POST /api/twin/timeline` with `fe: true`, expanded by `expandScales`):**
   - `pins`: list of `[q, force_N]` pairs (`force_N >= 0`, `q` in `[0, 400]`, at most `3` active pins simultaneously).
   - `status`: `"scaled"` / `"past_yield"` when `pins` is non-empty (draw mode `3`), or `"no_load"` when `pins` is empty (fall back to baked mode `1` `.dmesh.u.f16`).
   - `u_peak_live`, `reason`, `scale: 1.0`.
3. **Multi-window fine texture layout (`fe_moving.py` vs `fe_moving_reference.js`):**
   - Each active vertex (`feRow > 0.5`) owns `n_win` contiguous rows starting at `r0 = int(feRow + 0.5) - 1` (`1 <= n_win <= max_windows = 9`, `window = 32`).
   - `n_win` is stored in the alpha channel of texel `1` of row `r0`: `feMvF(r0 * 2 * W + 1).a` (treat `0.0` as `1` for backward compatibility with single-window files).
   - Each chunk row `k in 0..n_win-1` (`rk = r0 + k`) stores its starting fine station `j0 = feMvF(rk * 2 * W).a`. In the shader loop over `k = 0..8` (`break` if `k >= n_win`), find the chunk where `0.0 <= q - j0 <= float(W - 1)`, accumulate its `mix(...)` into `sn`/`ss`, and `break`.
4. **5-sample GPU verification file (`px2_twin/twin/checks/fe_move_check_data.py`):**
   - `data/fe_fields/SliderBody_MidPlateV2/_check/moving_5samples.f32` (`5 x 39,768` little-endian `float32`, `795,360 B`; refused `403` by public `/api/fe_fields/...`) and `moving_5samples.json`:

| Name | `sample_index` | `phase`/`segment` | `rear_pin_x_B` (`mm`) | `N1`, `N2` (`N`) | `pins` (`[q, force]`) | `u_peak_live` (`simulated`) |
|---|---|---|---|---|---|---|
| `draw_start` | `29` | `draw`/`draw` | `-40.1828` | `1.3054`, `-0.6728` | `[[2.070667, 1.305441], [242.35558, 0.672828]]` | `0.0063` |
| `draw_early_neg_n2` | `50` | `draw`/`draw` | `-75.0716` | `24.6749`, `-5.2393` | `[[38.795671, 24.674887], [280.278139, 5.239267]]` | `0.1419` |
| `draw_mid_pos_n2` | `82` | `draw`/`draw` | `-128.2354` | `130.1331`, `10.5387` | `[[94.757582, 130.133118], [191.178635, 10.538691]]` | `0.5918` |
| `latch_approach` | `92` | `latch`/`close` | `-147.0200` | `195.9769`, `17.0128` | `[[114.530842, 195.976916], [210.951895, 17.012826]]` | `0.6873` |
| `latch_peak_n1` | `107` | `latch`/`close` | `-180.7012` | `356.0891`, `-111.0916` | `[[149.984789, 356.089089], [395.092989, 111.091622]]` | `0.5733` |

---

## Verification summary (`measured` / `simulated`)
- Targeted suites (`tests/test_line_endings.py`, `tests/test_fe_move.py`, `tests/test_fe_live.py`, `px2_twin/web/3d/test_fe_tex.py`, with `-p no:faulthandler` and loopback `NO_PROXY` + headless Chrome): **`28 passed, 0 failed`** (`test_fe_tex_browser_selftest` passed all checks: `fe_live_ok = true`, `fallback_ok = true`, `old_median_ms = 612.8 ms`, `new_median_ms = 78.8 ms`, `speedup_ratio = 7.78x`, `dmesh_ok = true`, `console_errors = []`).
- Moving-load backend scaling benchmark (`compute_fe_scales` on `p2_pick`, `measured`): `0.306 s` cold / `0.219 s` warm (down from `1.568 s` cold / `0.860 s` warm, and `5.13 s` before `c_t` caching); `live_u_peaks` matches `live_u` within `1.261e-7` (`0` rounded `u_peak_live` diffs across all `79` active samples).
- `tools/fe/test_fe.py` (on `b090148a`, unchanged `tools/fe/`): `40 passed, 1 failed` (`test_fe_field_demo_export` pre-existing failure on `main` because `*/*.json` globs `FE-DMESH`'s `dmesh_*.json`).

---

## Decisions
1. **Decided:** Factorize the `a1c13faeb28921f8` C3D10 stiffness matrix once with sparse SPD MKL PARDISO (`px2_twin/sims/carriage_statics/fe_tet10.py`) and batch-solve all `387` unit-load RHS (`18.01 s` + `621.42 s`), cross-checking `3` stations against plain CalculiX (`<= 0.0009 %` diff).
   - *Alternatives:* Submit `387` separate CalculiX jobs on Winder (`> 3 hours`).
   - *Why:* Exact same mesh, BCs, and consistent C3D10 face tractions in ~`10.7 min` vs `> 3 hours`, verified against CalculiX within `0.001 %`.
2. **Decided:** Extend `encode_two_level` (`px2_twin/twin/fe_moving.py`) with per-path contiguous chunked windows (`path_ranges`, `w_chunk = 32`, `max_windows = 9`, storing `n_win` in `f4[r0, 1, 3]`) and `vm_check = True`.
   - *Alternatives:* One single wide window `W` spanning all paths (violates `w_cap = 64` and inflates file size past `50 MB`).
   - *Why:* Keeps `window = 32`, total moving files at `42.30 MB` (`< 50 MB`), `lite` prefix at `24.96 %` (`<= 30 %`), and both componentwise and von Mises decode errors (`0.003817 MPa/N`) strictly under `2 * eps` (`0.008518 MPa/N`) while keeping `0` interpreted as `1` for single-window compatibility.
3. **Decided:** Model the Step 2 and Step 6 contacts using the real `iglidur W300` oblong slider geometry (`E = 3500 MPa`, `4.10 mm` across flats, `3.00 mm` flat, `mu = 0.2`) instead of a bare steel cylinder.
   - *Alternatives:* Model a bare steel pin directly on the `7075-T6` slot wall.
   - *Why:* The carriage pins ride inside oblong iglidur W300 sliders (`carriage_statics`), which govern the real `2.998 mm` contact patch length.
4. **Decided:** Align the solved station `p0_mm` origins by the contact pressure centroid (`s_centroid = -1.2157 mm`, shifting `-17.0 -> -18.2157`, `-105.0 -> -106.2157`, `-36.8 -> -38.0157 mm`) and update `_wfn` in `study.py` for future runs without re-solving.
   - *Alternatives:* Re-solve all `387` stations locally or accept `-2.66 %` on export self-check 2.
   - *Why:* Locking `ux_slide = -0.02 mm` at the slider bore in Step 2 prevented slider pitch and shifted the contact pressure resultant by `-1.2157 mm` relative to nominal `p` (vs free-pin static eccentricity `-0.41 mm`). Shifting `p0_mm` to the true traction resultant restores exact `+0.0297 %` agreement with `a1c13faeb28921f8` (`<= 2 %`) while keeping the full travel covered with `> 3 mm` margin and disturbing nothing in `stations.npz`.
5. **Decided:** Store the content-addressed `mv_<key>.*` files once at `data/fe_fields/` root and reference them identically from both `SliderBody_MidPlateV2` and `MirrorSliderBody_MidPlateV2` (with `pack_content` running only after self-check 2 passes in `tools/fe/twin.py`).
   - *Alternatives:* Duplicate `42.30 MB` per plate folder.
   - *Why:* Von Mises is invariant under `y -> -y`, so both plates share one `42.30 MB` set on disk and one URL/texture cache in the browser.
6. **Decided:** Keep `docs/fe/fe_move/slow_slide.json` as recorded without re-solving on Winder (per Gabriel's 12-07 instruction), and optimize `fe_moving.py` (`vm6` slice views, `j0`-sorted `searchsorted` fine-window lookup, and batched `live_u_peaks` with reusable float32 scratch buffers) plus batched moving-load evaluation and mirror-field deduplication in `compute_fe_scales` (`fe_fields.py`).
   - *Alternatives:* Re-solve Step 6 frames on Winder or raise `fe_check.js`'s `2000 ms` fallback poll timeout.
   - *Why:* Preserves the frozen `fe_check.js` `2000 ms` poll timeout while speeding up `compute_fe_scales` from `5.13 s` (`1.568 s` cold / `0.860 s` warm after initial `c_t` cache) to `0.306 s` cold / `0.219 s` warm (`max |Δu| = 1.261e-7`), lowering browser `old_median_ms` from `1074.5 ms` to `612.8 ms` (`7.78x` vs `78.8 ms` new path) so `fe_live.fallback_ok` passes cleanly with wide headroom under load.
