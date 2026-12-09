# FE-MOVE: Moving-Load Influence Lines for `SliderBody_MidPlateV2` and `MirrorSliderBody_MidPlateV2`

## Plain summary (for Gabriel)
- **The real-slide check (step 6) FAILED and stays failed.** Away from the pins the twin's moving stress differs from a real sliding-contact solve by up to `0.099` of the allowable (limit `0.03`, unchanged) at the rear end of the front slot, and it over-reads the bridge peak by `9-12 %`; the plate-wide peak agrees within `3.05 %` (limit `5 %`). **Gabriel's decision 12-08, option (a):** the field goes into the twin as it is, marked approximate (`"accuracy": {"level": "approximate", "note": "slot rear end and rear hole up to 0.10 of peak off; bridge reads 9-12 % high"}` in `data/fe_fields/manifest.d/FE-MOVE.json`); the station-mesh refinement is the later task FE-MOVE2. No threshold or test changed.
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

## Slow-slide contact comparison (Step 6): FAILED (accepted as approximate, Gabriel 12-08 option (a))
Re-run on 12-08 after the audit, against the **final exported field** (`data/fe_fields/mv_9dc8ef79c64d.*` decoded with `load_moving_encoded`, pins from the backend's `_moving_pins_for_sample` on the same timeline sample, so the `-1.2157 mm` `p0` shift is included). Truth model (`docs/fe/fe_move/study.py slow_slide`, `simulated`, CalculiX local): plate + two iglidur W300 oblong sliders in frictional contact (`mu = 0.2`), each slider driven `-0.05 mm` in x by six nodes on its bore's horizontal diameter, so it is **free to pitch** about its pin; pin force as a bearing load on the bore; mesh h `2.5 mm`, bridge ball r `14` h `0.6`, contact balls h `0.5` (about `92.5 k` nodes, `3-4 min` and `2.5 GB` per frame). The 12-07 frames (pitch-locked bore, h `3`, pre-shift pins) are replaced. Far field = farther than one pin diameter from the slider footprint and > `2.5 mm` from the clamped rear holes' centres. Full rows: `docs/fe/fe_move/slow_slide.json` (`pass_all = false`).

| Sample | Phase | `xF`, `xR` (mm) | `N1`, `N2` (N) | Far field max `|du|` (limit `0.03`) | worst vertex (B, mm), live / contact | Plate peak outside contacts, live vs contact (limit `5 %`) | Bridge-window peak (`MID-BR` governing location), live vs contact | Contact zones max `|du|` | Plate reaction vs expected |
|---|---|---|---|---|---|---|---|---|---|
| 38 | draw | -35.1, -55.1 | 8.68, -3.21 | **0.0057 pass** | (-180.9, 5.8, 15.3), 0.019 / 0.024 | 0.0382 vs 0.0375, **+1.78 % pass** | 0.0382 vs 0.0375, +1.78 % | 0.0010 | 0.44 % |
| 83 | draw | -109.9, -129.9 | 135.37, 11.64 | **0.0994 FAIL** | (-180.9, 5.8, 15.3), 0.329 / 0.429 | 0.4957 vs 0.4932, **+0.49 % pass** | 0.2084 vs 0.1907, **+9.27 % FAIL** | 0.0112 | 0.24 % |
| 107 | latch | -160.7, -180.7 | 356.09, -111.09 | **0.0366 FAIL** | (-185.3, 7.5, 18.8), 0.048 / 0.085 | 0.1564 vs 0.1518, **+3.05 % pass** | 0.0613 vs 0.0545, **+12.42 % FAIL** | 0.0917 | 4.45 % (x friction 42.5 vs 46.7 N) |

What the numbers show (diagnosis only, nothing retuned):
- **Rear end of the front slot, (-181, 15.3).** The plate's highest stress during draw sits here (`u` about `0.5`), on the station mesh's coarse `h 2.5` zone. Vertices `0.35 mm` apart scatter by `0.05-0.09` in both fields (sample 83: live `0.33 / 0.42 / 0.37`, contact `0.43 / 0.39 / 0.44`), so most of the `0.099` is two unconverged meshes disagreeing at a notch, not the load model; the peaks there agree (`+0.49 %`). Neither field is trustworthy pointwise there until the station mesh is refined at that slot end.
- **Above the rear hole (-186, 16) at sample 107.** Live is lower than contact by a steady `35-45 %` over a `1 mm` neighbourhood (`0.048` vs `0.085`): a real load-model difference with the rear slider `5 mm` from that hole on the upper wall; beyond `6 mm` from every hole edge the worst `|du|` is still `0.037` (107) and `0.042` (83).
- **Bridge window.** The live field over-reads the bridge peak by `9-12 %` (on the safe side). About `7 %` of it is the truth run's mesh: the reference solve `a1c13faeb28921f8` read `102.8 MPa` at h `0.6` and `110.85 MPa` at h `0.15` at that notch (`-7.3 %`), and the slow-slide meshes have h `0.57-0.71` there. The rest (`2-5 %`) is unexplained by a solve.
- The pitch-locked 12-07 frames are no longer used: with the slider free to pitch the contact resultant sits where a pin-carried slider puts it, which is the physical case.

Result: **FAILED** (far field `0.0057 / 0.0994 / 0.0366` vs `0.03`; plate peak `+1.78 / +0.49 / +3.05 %` vs `5 %`, pass; bridge `+1.78 / +9.27 / +12.42 %`). Gabriel 12-08 chose option (a): merge the field as it is with the error bands written in its `accuracy` note; the station-mesh refinement at (-181, 15.3) and (-186, 16) is FE-MOVE2. Nothing retuned. What the fix takes is in `## Next steps`.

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
- Targeted suites on `26184b0b` (12-08): `tests/test_line_endings.py tests/test_fe_move.py tests/test_fe_live.py` `13 passed`; `px2_twin/web/3d/test_fe_tex.py` (headless Chrome, `NO_PROXY` loopback) `15 passed` in `266.6 s`; **`28 passed, 0 failed`**. The step-6 failure is not covered by a test; it is in `slow_slide.json` (`pass_all = false`).
- After the merge with main (12-08, `8dabc302`): `tests/test_line_endings.py tests/test_fe_move.py tests/test_fe_live.py tools/fe/test_fe.py` `58 passed, 1 failed`; `px2_twin/web/3d/test_fe_tex.py` `14 passed, 1 failed`. Both failures are the `manifest.json`-only entry count described in Decision 8; no assertion about a value fails.
- After the `manifest_entries()` test edit (12-08, `273ad848`): `tests/test_line_endings.py tests/test_fe_move.py tests/test_fe_live.py px2_twin/web/3d/test_fe_tex.py tools/fe/test_fe.py` `74 passed, 0 failed` (one earlier run had `test_fe_tex_browser_selftest` time out under PC load; it passed alone and in the full re-run). Then merged main `d3bae6a3` (coordinator files only). The coordinator's `coord/run3-fix` (`eb6c685d`, same `manifest_entries()` change to `test_fe_tex.py`) was not yet on main; if it conflicts at merge, main's version wins.
- After merging main `eb6c685d` (12-09): conflict in `px2_twin/web/3d/test_fe_tex.py` was only the entry-count lines, both sides calling `manifest_entries()`; kept main's wording, kept this branch's moving-field assertions (`mode == 'moving'`, `pins`, `u_peak_live`). The merge brings no runtime code (queue, specs, `tests/test_fe_dmesh.py`, `tests/test_slow_list.py`). `tests/test_line_endings.py tests/test_fe_move.py tests/test_fe_live.py px2_twin/web/3d/test_fe_tex.py tools/fe/test_fe.py`: `73 passed, 1 failed`; the failure is `test_fe_tex_browser_selftest` timing out (300 s wait for `#va-fe-check`) with the PC at 100 % CPU and 4.6 GB free; it failed again in two solo reruns under the same load. Viewer and backend code are byte-identical to `789f552f`, where it passed.
- After merging main `2e121407` (12-09, auditor note: `test_fe_tex_browser_selftest` timed out at the 300 s wait once merged): main's `7ead9ebf` raised that load-only wait to 600 s (every assertion unchanged), so the fix is the merge itself. Conflicts in `px2_twin/twin/fe_fields.py` (main's `registry_accuracy` beside this branch's moving-file helpers) and `tools/fe/twin.py` (main's `peak_to_nearest_vertex='fe_node'` beside this branch's `moving_root`/`moving_cache`) kept both sides. `tests/test_line_endings.py tests/test_fe_move.py tests/test_fe_live.py px2_twin/web/3d/test_fe_tex.py`: all non-browser tests pass, `tools/fe/test_fe.py` passes; `test_fe_tex_browser_selftest` passed alone (call 626 s, the in-page check ended at 581 s, PC at 99 % CPU, 4.4 GB free). The heaviest phases are the old/new timeline timing (about 105 s) and the sample-step timing (about 107 s); the margin to the 600 s wait under that load is small (19 s), so a busier merge suite may still need the coordinator's wait.
- Moving-load backend scaling benchmark (`compute_fe_scales` on `p2_pick`, `measured`): `0.306 s` cold / `0.219 s` warm (down from `1.568 s` cold / `0.860 s` warm, and `5.13 s` before `c_t` caching); `live_u_peaks` matches `live_u` within `1.261e-7` (`0` rounded `u_peak_live` diffs across all `79` active samples).
- `tools/fe/test_fe.py` (on `b090148a`, unchanged `tools/fe/`): `40 passed, 1 failed` (`test_fe_field_demo_export` pre-existing failure on `main` because `*/*.json` globs `FE-DMESH`'s `dmesh_*.json`).

- 12-09 rework (targeted run `pass: false`): three self-test runs under the current load (three other agents). Two passed (`sample_step_ratio` `1.089`, speedup `7.56`). Run 3 failed on `fe_live.fallback_ok` (`fallback_scale_calls 0`, old path `4757 ms` median vs about `1000 ms` idle): the simulated old-server `/api/fe_fields/scale` answer missed `fe_check.js`'s 2 s fallback wait. `sample_ratio_ok` was not the cause (`1.089`, `1.107` against `1.15`). The moving-load peaks were `0.24` of the endpoint's `0.33 s` warm time (`measured`, cProfile), recomputed for the same pins on every request. After Decision 9: `0.10 s` warm (`measured`). The run that followed failed earlier, at server warm-up (`p2_pick did not warm`), while my own timing script and test run were loading the PC; the targeted run after the commit is below.
- 12-09 after Decision 9 (`c082ad6f`): `tests/test_line_endings.py tests/test_fe_move.py tests/test_fe_live.py px2_twin/web/3d/test_fe_tex.py` **`29 passed, 0 failed`** in `416 s`. Self-test: `fallback_scale_calls 1`, `fallback_ok true`, old path `892 ms` median, speedup `7.73`, `sample_step_ratio 1.093`, `pass true`.
- After merging main (12-09 13:00, auditor note: conflict in `tools/fe/twin.py`): the only conflict was `map_to_twin`'s signature, main's new `mirror_y0` (mirror plane offset) beside this branch's `moving_root`/`moving_cache`; kept both. Main's `mirror_y0` threading through `export_all`/`_is_up_to_date`/`_nc_matches` merged cleanly next to the moving-scaling check. The moving export reads the display mesh after mirroring, so `mirror_y0` reaches it unchanged. `tests/test_line_endings.py tests/test_fe_move.py tests/test_fe_live.py px2_twin/web/3d/test_fe_tex.py tools/fe/test_fe.py`: **`77 passed, 0 failed`** in `500 s` (junit).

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
6. **Decided:** Optimize `fe_moving.py` (`vm6` slice views, `j0`-sorted `searchsorted` fine-window lookup, batched `live_u_peaks` with reusable float32 scratch buffers) plus batched moving-load evaluation and mirror-field deduplication in `compute_fe_scales` (`fe_fields.py`).
   - *Alternatives:* Raise `fe_check.js`'s `2000 ms` fallback poll timeout.
   - *Why:* Keeps the frozen `2000 ms` poll timeout: `compute_fe_scales` `0.306 s` cold / `0.219 s` warm (from `1.568 s` / `0.860 s`, `max |du| = 1.261e-7`); browser `old_median_ms` `612.8 ms` vs `78.8 ms` new.
7. **Decided (12-08):** Re-solve the three step-6 frames with the slider free to pitch (x held only on the bore's horizontal diameter) on a mesh with the station mesh's density, and compare against the exported files through the backend's own pin computation; report the failure as it stands instead of explaining it away.
   - *Alternatives:* Keep the 12-07 pitch-locked frames (computed before the `p0` shift, on h `3`); exclude the slot end / hole neighbourhood from the far field (redefines the check: not mine to do); refine only the truth mesh (would widen the gap, since the station field is the coarse one).
   - *Why:* The audit asked for exactly this; the pitch-free slider is the physical case; the three solves fit in `10 min`. The remaining solves go to Winder (coordinator, 12-08 19:23: the local runs pushed this PC to `0.5 GB` free).

8. **Decided (12-08, Run 3):** `git merge main` (spec, Run 3 section) and move the moving-load entry out of `manifest.json` into `data/fe_fields/manifest.d/FE-MOVE.json` with Gabriel's `accuracy` block; `manifest.json` gets back main's list minus the old linear MID-BR entry it replaces (CALCULIX.md step 5: one study, one place). Merge conflict in `tools/fe/twin.py`: kept both sides (main's `mirror_z` / `sym_y` / `display_mesh` / `peak_to_nearest_vertex` and this branch's `moving_root` / `moving_cache`); the moving export now raises a clear error if the display mesh is off, since it needs it. After the merge `export-all` writes nothing (`0 exported, 15 skipped`) and the mid-plate field JSON's `governing_peak`, `files`, `check` and `fe_key` equal main's (reference `.vm.f16` / `.u.f16` byte-identical to main).
   - *Alternatives:* leave the entry in `manifest.json` (contradicts the spec and Gabriel's note, which name `manifest.d/FE-MOVE.json`).
   - *Consequence, fixed on Gabriel's go-ahead (12-08, option a):* `tests/test_fe_move.py::test_real_midplate_moving_export_shared_urls_and_check_file` and `px2_twin/web/3d/test_fe_tex.py::test_export_all_idempotent_and_never_solves` built their entry lists from `manifest.json` only; both now read them with `tools.fe.twin.manifest_entries()` (`manifest.json` plus `manifest.d/`). Every assertion and number is unchanged; nothing was changed to make the slow-slide check pass (it stays FAILED, see step 6).
   - *Left alone, by instruction:* `tools/fe/test_fe.py::test_fe_field_demo_export` fails on `main` too, because its `*/*.json` glob picks up FE-DMESH's `dmesh_*.json`; not this task's file to change.

9. **Decided (12-09):** Keep the moving-load sample evaluations across requests in a 16-entry LRU in `compute_fe_scales` (`px2_twin/twin/fe_fields.py`). This replaces the per-call `mv_memo`, which still dedups the mirrored plate. The key holds each moving file's path, size and `mtime_ns`, the scaling block (allowable, `valid_u_max`, `ref_load_N`, `loads`), the flagged vertices, the reference peak and every sample's pins. Field values are unchanged: a hit returns copies of what the same computation gave. `tests/test_fe_move.py::test_moving_eval_memo_repeats_and_never_stale` checks that a repeat is identical, that mutating an answer does not reach the cache, and that a coarse file rewritten in place under the same name gives the same answer as a computation with the memo empty.
   - *Alternatives:* Make `live_u_peaks` itself faster (already vectorised; at most about 2x more). Raise the 2 s fallback wait (a test change, not allowed).
   - *Why:* The viewer asks for the same timeline's scales several times (shot answer, the `/api/fe_fields/scale` fallback). Under load the repeated `0.24 s` of peaks grew past 2 s; with the memo a repeat costs about `0.10 s` warm, all of it non-moving work.

---

## Next steps
- Done and kept: stations (`C:/PX2work/fe_cache/moving_midplate_v1/stations.npz`, `meta.json`), export (`mv_9dc8ef79c64d.*`), backend pins / `u_peak_live` / `no_load`, steps 3-5 and the export self-checks.
- Step 6 frames: fe_cache keys `e5cf059ff4daf0b0` (38), `40f42f7e51fe39db` (83), `0f6bf904ea4b3408` (107); `python docs/fe/fe_move/study.py slow_slide [sample ...]` solves on Winder by default (the cache key includes `where`; these three were solved with `where="local"`, so call `run_slow_slide(where="local")` to re-read them).
- If Gabriel picks the remesh: refine the station mesh at the front slot's rear end (about (-181, 15)) and around the rear hole (-186, 16) to h `<= 0.5`, re-solve the `387` stations (factorise once, `fe_tet10`), re-export, and re-run the three frames on Winder with the truth mesh also carrying the a1c13 peak balls (h `0.15` at (-0.345, 6.7, 12.1)).
