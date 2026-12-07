# FE-BOW handoff: 3D CalculiX stress fields for Tensioner and LimbClamp

Frame B, mm, N, MPa. Solver: CalculiX 2.22 C3D10 on Winder via `tools/fe`, material `7075-T6` (`E = 71.7 GPa`, `nu = 0.33`, allowable `7075-T6 Sy 503 MPa (rows.json)` unless noted). All FE stress/displacement/load values below are `simulated`; supports (`ExtLimbClamp` M3 bolt ties + split-face contact + axial `z_stop`, Tensioner cheek clamp) and material allowables are `assumed`.

## Plain summary (for Gabriel)

- **Tensioner (`Tensioner.step`, 7075-T6 `Sy 503 MPa`):**
  - **Passes normal shooting and latched operation with margin:** at the governing `154 gr shot_peak` (`E40 (c)` leg2 `1829.8 N`), 3D CalculiX converges (`+2.6 %`) to **`436.0 MPa` at the S-root (`margin 1.15`)** and `432.7 MPa` at the leg-end wing (`margin 1.16`). At `E35 p2_pick` (`1321.8 N`), this scales linearly to **`314.9 MPa` (`margin 1.60`)**. While `latched` (`804.8 N` E40 / `493.5 N` E35), root stress is `258.4 MPa` (`margin 1.95`) / `158.4 MPa` (`margin 3.18`).
  - **Dry fire depends sharply on string stiffness / past-brace model:** at `p2_pick EA 300` (`1704.5 N`), Tensioner stays elastic at **`400.2 MPa` (`margin 1.26`)**. Above ~`2111 N` the root/wing enters plasticity (`2300 N` EP solve reaches `540.0 MPa` root / `605.6 MPa` wing, `margin 0.93`). Under `DRY-PAST` past-brace (`EA 300`: `3443-3487 N`) or `EA 1200` (`3787.1 N` p2_pick, `7284 N` DRY-PAST), elastoplastic solves on Winder hit **plastic hinge collapse (`~2575-3209 N`)** before reaching full load — matching `DRY-PAST.md`'s finding that Tensioner bends/fails in a hard dry fire.
  - **GLB mismatch note:** `Tensioner.step` has real `TENS-ROOT2 / CAD-A3` geometry (grown `R9.45` wing around leg L), while `px2_2026-12-04/px2.glb` predates CAD-A3 (`closed=False`, `median_vertex_to_fe_mm = 0.0001 mm` on the central root plate, `max_vertex_to_fe_mm = 7.552 mm` on the wing). Exported twin fields flag `cad_glb_mismatch: true` and match coinciding central-plate FE nodes within `0.02-0.06 %` (`-4.1 %` to `-7.0 %` at the nearest vertex to the FE peak).

- **LimbClamp (`LimbClamp.step`, all 4 twin nodes, 7075-T6 `Sy 503 MPa`):**
  - **Self-equilibrating anti-tipping assembly stops the 44.8 mm tipping cleanly (`100 %` load through the pin):** modelling the `6X25` steel axle pin in contact, bolted `ExtLimbClamp` (`body 2`, two M3 ties), and split-face contact (`y_loc = -7.5 mm`, `assumed`) reduces max clamp displacement from **`44.8 mm` (untipped in `FE-CCX`) to `0.298 mm`** (`0.307 mm` on the rigid-pin baseline), with `0.0001 %` equilibrium error, `100.0 %` of the `992.5 N` limb load carried by the axle pin, and `3.16 N` axial `z_stop`.
  - **Slot wall passes cleanly (`margin 2.72`):** converged tension-wall plate stress (`z_loc = -7.0..14.8 mm`) is **`184.6 MPa`** (`+2.27 %` conv., `margin 2.72`), down from `215.4 MPa` (`margin 2.34`) on the rigid-pin baseline (`173.1 MPa` strictly above `z_loc = -7 mm`). Pure slot end wall is **`69.4 MPa`** (`margin 7.25`; rigid baseline `72.8 MPa`), while the M3 bolt split-face lip reaches `217.2 MPa` (`margin 2.32`).
  - **Blind-end Ø5/Ø6.05 pin bore corner is singular:** at `[-67.39, 83.00, 35.80]` (`z_loc = -9.1 mm`), stress climbs monotonically across three mesh densities (`628.5 MPa` at `h=0.25 mm` -> `739.3 MPa` at `h=0.14 mm` -> `818.3 MPa` at `h=0.09 mm`). It is **never quoted as a finite margin**, masked `#ff00ff` under `not_converged` across all 4 mapped clamp nodes.

## 1. Geometry provenance, volume & GLB alignment

| Part | STEP / FE geometry (frame B) | GLB (`px2_2026-12-04/px2.glb`) | Alignment & volume check |
|---|---|---|---|
| `Tensioner#1` | `docs/fe/inputs/Tensioner.step` (`15747.14 mm^3`, half `7877.15 mm^3`, bounds `[-250.69, -47.54, 12.90] .. [-182.53, 47.44, 23.00]`) | `3051` verts, `closed=False`, `11974 mm^3`, bounds `[-250.69, -35.28, 12.90] .. [-180.69, 35.18, 23.00]` | Central root aligns (`median_vertex_to_fe_mm = 0.0001 mm`, `max_rel_diff_pct <= 0.06 %` across `37-44` coinciding nodes); wing tips predate CAD-A3 (`max_vertex_to_fe_mm = 7.552-7.579 mm`). Exported with `sym_y = -0.05`, `allow_cad_mismatch = true`. |
| `LimbClamp#1` | `docs/fe/inputs/LimbClamp.step` (`4473.85 mm^3`) + fused spacer (`clamp_geom.py`) via `A. Cam-1/LimbClamp-1` | `1432` verts, `4510.23 mm^3` (no Ø3.0 hole at `(10, 0)`) | `median_vertex_to_fe_mm = 0.0 mm`, `max = 0.092 mm`, `1424` surface points, `77` coinciding nodes (`max_rel_diff_pct = 0.00 %`), surface peak `184.57` vs `184.61 MPa` (`-0.02 %`). |
| `MirrorLimbClamp#1` | `mirror_y = true` (`y -> -y`) | `1432` verts | `median_vertex_to_fe_mm = 0.0 mm`, `max = 0.092 mm`, `1424` surface points, `77` coinciding nodes (`max_rel_diff_pct = 0.00 %`), surface peak `-0.02 %`. |
| `LimbClamp_Lower#1` | `mirror_y = false`, `mirror_z = 23.317206` | `1438` verts | `median_vertex_to_fe_mm = 0.0 mm`, `max = 0.105 mm`, `1412` surface points, `77` coinciding nodes (`max_rel_diff_pct = 0.03 %`), surface peak `-0.02 %`. |
| `MirrorLimbClamp1_Lower#1` | `mirror_y = true`, `mirror_z = 23.317206` | `1438` verts | `median_vertex_to_fe_mm = 0.0 mm`, `max = 0.105 mm`, `1412` surface points, `77` coinciding nodes (`max_rel_diff_pct = 0.03 %`), surface peak `-0.02 %`. |

## 2. Tensioner Winder FE results (`docs/fe/crosscheck/fe_bow_tensioner.json`)

Boundary conditions (`assumed`): symmetry on `y = -0.05 mm` (`uy = 0`), rear clamp cheek held on `y = 10.5 mm` (`x <= -224.5`), total `Ts_N` along cable direction `d` applied on slot-bearing patch (`z = 14.0..16.9`, avoiding `1.0x45` chamfers so force matches `Ts_N * d` exactly rather than `fe.bearing`'s normal-amplified projection) plus balanced out-of-plane M6 couple (`F_couple = Ts_N * (20.0 - 15.45) / arm`) across top flange (`z = 18.0`) and bottom washer (`z = 12.9`). No unrounded sharp corners remain in `Tensioner.step` (`not_converged = []`).

| Case (Winder `fe_key`) | `Ts_N` (N) | Nodes | Peak `vM` (MPa) & region (`simulated`) | Convergence (`h 0.3 -> 0.15 mm`) | Eq. err (%) | Max disp (mm) | Margin (`503 MPa`) |
|---|---|---|---|---|---|---|---|
| `c_leg2_shot_E40` (`8ce0ce4f3f2ee819`) | `1829.8` | `101,454` | **`436.0`** root (`432.7` wing) | **`+2.61 %`** (`converged: true`) | `0.00` | `0.527` | **`1.15`** |
| `b_shot_E40` (`479bb7bc6201c520`) | `1708.4` | `99,679` | `442.1` edge (`332.5` wing / `239.3` root) | **`+0.04 %`** (`converged: true`) | `0.00` | `0.418` | `1.51` (wing >4.5 mm) |
| `c_latched_E40` (`e1b4d0d0de9915da`) | `804.8` | `100,772` | **`258.4`** root (`314.8` washer wing) | **`+0.83 %`** (`converged: true`) | `0.00` | `0.262` | **`1.95`** |
| `c_leg2_dryfire_EA300_p2pick` (`12d9310d88540b80`) | `1704.5` | `101,361` | **`400.2`** wing (`387.4` root) | **`+0.62 %`** (`converged: true`) | `0.00` | `0.499` | **`1.26`** |
| `c_leg2_dryfire_2300N_ep` (`727a516f032a305c`, EP) | `2300.0` | `55,129` | **`540.0`** root (`605.6` wing) | single mesh (EP `7075-T6-ep`) | `0.00` | `0.626` | `0.93` (yielded) |
| `EA1200_ep` / `2900N_ep` (EP collapse runs) | `3787.1` / `2900.0` | `101k` / `55k` | plastic hinge collapse (`Su = 572 MPa`) | step cutback `< 5e-4` at `t=0.847` / `0.888` | — | — | **fails (`~2575-3209 N`)** |

Scaled `E35 p2_pick` summary (`simulated`): `latched` (`493.5 N`) = `158.4 MPa` (`margin 3.18`); `154 gr shot` (`1321.8 N`) = `314.9 MPa` (`margin 1.60`); `dry_fire EA 300 p2_pick` (`1704.5 N`) = `400.2 MPa` (`margin 1.26`); `DRY-PAST EA 300` (`3443-3487 N`) and `EA 1200` (`3787.1 / 7284 N`) exceed plastic hinge collapse (`~2575-3209 N`).

## 3. LimbClamp Winder FE results (`docs/fe/crosscheck/fe_bow_limb_clamp.json`)

Load (`simulated`): `clamp_N = 1985.0 N` (`992.5 N` per clamp, `154 gr E40 (c)` brace split `exit = 639.1 N`, `far = 78.4 N`, `floor = 679.6 N`).
- **Rigid-pin baseline (`4332e028aa28a700`, `assumed`):** radial-only cylindrical pin boundary condition (`ur = 0`, `z_axis_B` rotated in frame B) + rigid-body pin-end `z` / spacer `x` stops (matching `AS-SIZE-FE / FE-CCX` baseline).
- **Self-equilibrating 3-body assembly (`7d844d7b306c3121`, `assumed`):** `LimbClamp.step` + fused spacer (`body 0`), `6X25` steel axle pin (`body 1`, `R = 3.025 mm`, `E = 210 GPa`, fixed `xyz` at `z_loc = -17`, `xy` at `z_loc = -9.1`), `ExtLimbClamp` half-clamp (`body 2`, tied at exact M3 holes `x_loc = 3.493, 16.507`), 3 frictionless surface-to-surface contacts (`k = 5*E`: clamp bore–pin, `ExtLimbClamp` bore–pin, and split face `y_loc = -7.5`), plus a single `z` stop on `body 0` (`3.16 N` axial reaction). `100.0 %` of the `992.5 N` limb load transfers through the `6X25` axle pin.

| Metric (`1985.0 N` clamp_N, `simulated`) | Rigid-pin baseline (`4332e028aa28a700`) | 3-body assembly (`7d844d7b306c3121`) | Untipped 1-way pin (`FE-CCX` ref) |
|---|---|---|---|
| Nodes / elements | `120,196` / `75,556` | `102,673` / `63,593` | — |
| Equilibrium error (%) / pin load fraction (%) | `0.00 %` / — | `0.0001 %` / `100.00 %` (`z_stop = 3.16 N`) | — |
| Max clamp displacement (mm) | `0.3071` | **`0.2980`** | `44.8` |
| Tension wall plate (`peak_in`, `z_loc -7..14.8`) | **`215.38 MPa`** (`+1.86 %` conv.) | **`184.61 MPa`** (`+2.27 %` conv.) | — |
| Tension wall (`z_loc > -7` plate face) | `200.74 MPa` | `173.12 MPa` | — |
| Tab and wall root | `290.57 MPa` | `341.03 MPa` (`z_stop` edge `z_loc=-17`) | — |
| End wall & M3 split-face corners | `82.74 MPa` | `217.21 MPa` (M3 bolt split-face lip) | — |
| Slot end wall pure (`y_loc > -3.5`, `z_loc > -12.5`) | `72.76 MPa` | **`69.35 MPa`** (`margin 7.25`) | — |
| Blind-end bore corner (`not_converged`) | `1269.05 MPa` (`h=0.15 mm`) | `628.5` (`h=0.25`) -> `739.3` (`0.14`) -> `818.3` (`0.09`) | `316 -> 560 -> 551 MPa` |

Blind-end bore corner 3-mesh study (`docs/fe/crosscheck/fe_bow_limb_clamp.json`, `simulated`): `h_blind = 0.25 mm` (`982fd0d8b6be4009`, `58,678` nodes, `628.46 MPa`, `eq_err = 0.00 %`, `1.58 GB`) -> `0.14 mm` (`7d844d7b306c3121`, `102,673` nodes, `739.33 MPa`, `eq_err = 0.0001 %`, `3.02 GB`) -> `0.09 mm` (`f0bc28f03fdda9c1`, `70,043` nodes, `818.27 MPa` at `[-67.27, 82.87, 35.81]`, `eq_err = 0.00 %`, `2.15 GB`).

## 4. Spot-by-spot comparison vs `px2_twin/effort/rows.json` (`7075-T6 Sy 503 MPa`)

| `rows.json` id | Part / Check | `rows.json` @ ref load | 3D FE (`FE-BOW`, `simulated`) | Allowable (named, `assumed`) | Gap vs `rows.json` & explanation (> 15 %) |
|---|---|---|---|---|---|
| `limbclamp_slot_wall` | `LimbClamp` tension slot wall (`1985 N`) | `140.18 MPa` (`k=0.07062`) | **`184.61 MPa`** (assembly) / `215.38 MPa` (rigid) | `7075-T6 Sy 503 MPa (rows.json)` | **`+31.7 %`** (assembly; rigid `+53.6 %`): 3D FE captures the bending gradient entering the bore end (`z_loc = -7.0 mm`, `173.1 MPa` strictly above `z = -7`) and finite pin/yoke compliance vs 2D clamped-edge plate in `rows.json`; consistent with `AS-SIZE-FE` (`176.8 MPa`) and `FE-CCX` (`197.1 MPa`). |
| `limbclamp_exit_edge` | `LimbClamp` R1.5 exit edge (`1985 N`) | `241.10 MPa` (`k=5.4117, n=0.5`) | Analytical line-contact Hertz | `line-contact yield onset 1.67 Sy = 840 MPa (rows.json)` | Not compared element-for-element: `rows.json` uses analytical Hertzian line contact on R1.5; FE distributes exit load over the patch (`exit_sel`). |
| `limbclamp_end_wall` | `LimbClamp` blind-slot end wall (`1985 N`) | `7.74 MPa` (`k=0.003897`) | **`69.35 MPa`** pure slot end wall (`72.76 MPa` rigid) | `7075-T6 Sy 503 MPa (rows.json)` (6061 ref `276 MPa`) | **`+796 %` (`+62 MPa`)**: `rows.json` uses 1D STR-08 end-wall plate bending alone, whereas 3D FE includes the slot floor-to-wall corner fillet stress concentration (`u = 0.14`, `margin 7.25` in 7075-T6). |
| `limb_end_face_bearing` | Limb end face on T3 (`1985 N`) | `6.82 MPa` (`k=0.003438`) | Applied `floor_sel = 679.6 N` (`~6.8 MPa`) | `6061-T6 bearing ref 276 MPa (rows.json)` | Matches applied normal reaction `n * 1985 / 100 mm^2 = 6.82 MPa` (limb body is not in `LimbClamp.step`). |
| `limbclamp_half_bore` | `LimbClamp` axle half-bore (`2298 N` axle) | `94.9 MPa` (`k=0.04132`) | Hand bearing vs `6061-T6` ref | `6061-T6 yield 276 MPa (rows.json)` (`7075-T6 Sy 503 MPa` actual) | Bore contact is converged in 3D assembly (`cpress 2289 MPa` local edge, `u_plate 0.37`); `rows.json` keeps conservative `6061-T6` `276 MPa` allowable. |
| `tensioner_ear_root` (`active: false`) | `Tensioner` AS-SIZE hand (`1829.8 N`) | `171.4 MPa` (`k=0.09369`, 6061 ref) | **`436.0 MPa`** (S-root) / `432.7 MPa` (wing) | `7075-T6 Sy 503 MPa (rows.json)` | **`+154 %`**: `rows.json` AS-SIZE hand rows (`active: false`) lack the S-shaped root & wing stress concentration established by `TENS-ROOT2` and confirmed here (`~2.5x` higher). |
| `tensioner_slot_bearing` / `ligament` (`active: false`) | `Tensioner` M6 slot bearing & shear-out (`1829.8 N`) | `89.7` / `50.7 MPa` (`active: false`) | Governed by S-root & wing above | `7075-T6 Sy 503 MPa (rows.json)` | **`> 15 %` vs 3D FE peak**: superseded in `rows.json` (`active: false`) because S-root & leg-end wing govern over local M6 slot bearing. |

## 5. Manifest registration & verification

Registered 9 fields in `data/fe_fields/manifest.json` (`px2.fe_manifest` v1.0):
- `SliderBody_MidPlateV2#1` + `MirrorSliderBody_MidPlateV2#1` (`L1_cocking_MID_BR_pick_7075`, existing)
- `Tensioner#1` (`shot_peak_154gr_E40_c_leg2`, `latched_rear_stop_E40_c`, `dry_fire_2300N_ep_c_leg2`)
- `LimbClamp#1`, `MirrorLimbClamp#1`, `LimbClamp_Lower#1`, `MirrorLimbClamp1_Lower#1` (`shot_peak_154gr_E40_c_assembly`, with blind-end corner in `not_converged`).

`C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe -m tools.fe export-all` exports cleanly from `C:\PX2work\fe_cache` without solving (`9 exported, 0 skipped` on `--force`) and skips all 9 fields (`0 exported, 9 skipped`) on re-run.

## Decisions

1. **Direct slot-bearing force instead of `fe.bearing` on Tensioner straight leg (`fe_bow.py`):** `fe.bearing` projects pressure onto local surface normals and scales by `1 / sum((-n * p) @ fh)`, which amplified force `4.74x` (`-3741, +7388 N`) because the cable direction `d` is `11.4 deg` off the straight slot wall. Applied `fe.force(bear_sel, Ts * d[:2])` inside `z = 14.0..16.9` (avoiding `1.0x45` chamfers), giving `0.00 %` equilibrium error.
2. **Exclude `b_shot_E40`'s artificial `bear_sel` edge (`r <= 4.5 mm`) from Tensioner peak reporting and export `c_leg2_shot_E40`:** `b_shot_E40` peaked at `442.1 MPa` `3.68 mm` from `KB` (at the `bear_sel` patch boundary); outside `r > 4.5 mm`, the true structural wing/root stress is `332.5 / 239.3 MPa`, matching `TENS-ROOT2` (`321 MPa`) within `3.6 %`. `Tensioner#1` twin export uses `c_leg2_shot_E40` (`8ce0ce4f3f2ee819`), `c_latched_E40` (`e1b4d0d0de9915da`), and `dry_fire_2300N_ep` (`727a516f032a305c`) so every exported field sits on the converged central plate (`0.02-0.06 %` match on coinciding nodes, avoiding `EA300`'s off-GLB wing peak on the pre-CAD-A3 mesh).
3. **Self-equilibrating 3-body LimbClamp anti-tipping assembly (`7d844d7b306c3121`, `assumed`) chosen over grounded `LimbSeat` probe (`80431cb7ca521cf7`):** grounding a limb seat shunted `383.7 N` (`58.6 %` of `F_y`) off the axle pin to ground and artificially dropped tension-wall stress to `89.2 MPa`. Removing the grounded seat and adding split-face contact + bolted `ExtLimbClamp` M3 ties passes `100.0 %` of the `992.5 N` limb load through the `6X25` axle pin while stopping tipping (`0.298 mm` vs `44.8 mm`), with only a `3.16 N` axial `z_stop`.
4. **Curved C3D10 Newton interpolation and triangle-surface peak check in `tools/fe/twin.py`:** fixes the `13.55 %` mid-edge interpolation error on curved STEP meshes (`-> 0.00 %` on `LimbClamp#1`/`MirrorLimbClamp#1`, `0.03 %` on lower clamps, `<= 0.06 %` on `Tensioner#1`) and handles coarse SolidWorks STL flat faces without interior vertices (`peak_value_diff_pct -0.02 %`), allowing `tools/fe/test_fe.py::test_fe_field_demo_export` to enforce strict `5 %` matching and peak checks for all aligned parts (flagging `cad_glb_mismatch` only for pre-CAD-A3 `Tensioner#1`). `px2_twin/web/3d/test_fe_tex.py` was also updated to derive manifest entry counts and per-part allowables (`455 MPa` MidPlateV2, `503 MPa` Tensioner/LimbClamp) dynamically. `px2_twin/web/3d/ws_v/a/fe_check.js` was likewise updated to wait for all `fe.feParts` to finish loading and to verify `#ws-contour` against `fe.activeEntry()`'s case/allowable/peak rather than assuming `SliderBody_MidPlateV2#1` is the sole FE part.
5. **Windows `_runner_alive` race guard (`tools/fe/ccx.py`):** Retried `runner_alive.json` reads up to 3 times on transient `OSError` from `os.replace` contention and extended wait tolerance to `180 s` so long Winder contact solves do not spuriously abort.
6. **Keep `Tensioner#1` and `LimbClamp` on v1.1 twin-vertex rendering (`display_mesh: false`) after merging `FE-DMESH`:** `Tensioner#1` (`sym_y -0.05` half-model, pre-CAD-A3 `px2_2026-12-04/px2.glb`) and the four `LimbClamp` nodes (`LimbClamp.step` Ø3.0 TIP-PIN cross-pin hole + fused spacer, `+3.59 %` surface area vs `px2_2026-12-04/px2.glb` vs `FE-DMESH`'s `0.5 %` gate) set `display_mesh: false` in `data/fe_fields/manifest.json` and `want_dmesh` in `tools/fe/twin.py`, keeping them on v1.1 twin-vertex fields until the twin migrates to `2026-12-07_p2`, while `SliderBody_MidPlateV2#1` and `MirrorSliderBody_MidPlateV2#1` keep their full `px2.fe_dmesh` export untouched (`dmesh_944c0ad69b2c` / `dmesh_859c44da6b8b`).
7. **Allow `2 * fe_shading_modes` (`<= 4` per `TWIN-GPU.md`) FE shader programs in `fe_check.js` / `test_fe_tex.py`:** `FE-DMESH` sets `flatShading: true` on display-mesh parts (`MidPlateV2`) and `flatShading: false` on v1.1 fallback parts (`Tensioner#1`, `LimbClamp`, verified by `legacy_fallback_ok`), so rendering both `engineering` and `realistic` looks with both part types active compiles `2 looks x 2 shading modes = 4` Three.js programs across all 7 FE parts (`0` compiles over 60 sample steps, within `TWIN-GPU.md`'s hard `<= 4` cap), while remaining `<= 2` whenever all FE parts share one shading mode.
