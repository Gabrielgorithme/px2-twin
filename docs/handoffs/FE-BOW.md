# FE-BOW handoff: 3D CalculiX stress fields for Tensioner and LimbClamp

Frame B, mm, N, MPa. Solver: CalculiX 2.22 C3D10 on Winder via `tools/fe`, material `7075-T6` (`E = 71.7 GPa`, `nu = 0.33`, allowable `7075-T6 Sy 503 MPa (rows.json)` unless noted). All results below are `simulated`; realistic assembly support (`ExtLimbClamp` M3 bolt ties + compression-wall `LimbSeat` pad) is `assumed`.

## Plain summary (for Gabriel)

- **Tensioner (`Tensioner.step`, 7075-T6 `Sy 503 MPa`):**
  - **Passes normal shooting and latched operation with margin:** at the governing `154 gr shot_peak` (`E40 (c)` leg2 `1829.8 N`), 3D CalculiX converges (`+2.6 %`) to **`436.0 MPa` at the S-root (`margin 1.15`)** and `432.7 MPa` at the leg-end wing (`margin 1.16`). At `E35 p2_pick` (`1321.8 N`), this scales linearly to **`314.9 MPa` (`margin 1.60`)**. While `latched` (`804.8 N` E40 / `493.5 N` E35), root stress is `258.4 MPa` (`margin 1.95`) / `158.4 MPa` (`margin 3.18`).
  - **Dry fire depends sharply on string stiffness / past-brace model:** at `p2_pick EA 300` (`1704.5 N`), Tensioner stays elastic at **`400.2 MPa` (`margin 1.26`)**. Above ~`2111 N` the root/wing enters plasticity (`2300 N` EP solve reaches `540.0 MPa` root / `605.6 MPa` wing, `margin 0.93`). Under `DRY-PAST` past-brace (`EA 300`: `3443-3487 N`) or `EA 1200` (`3787.1 N` p2_pick, `7284 N` DRY-PAST), elastoplastic solves on Winder hit **plastic hinge collapse (`~2575-3209 N`)** before reaching full load — matching `DRY-PAST.md`'s finding that Tensioner bends/fails in a hard dry fire.
  - **GLB mismatch note:** `Tensioner.step` has real `TENS-ROOT2 / CAD-A3` geometry (grown `R9.45` wing around leg L), while `px2_2026-12-04/px2.glb` predates CAD-A3 (`closed=False`, `median_vertex_to_fe_mm = 0.0001 mm` on the central root plate, `max_vertex_to_fe_mm = 7.72 mm` on the wing). Exported twin fields flag `cad_glb_mismatch: true` and track the converged root plate accurately (`-4.1 %` to `-6.3 %` at the twin peak vertex).

- **LimbClamp (`LimbClamp.step`, all 4 twin nodes, 7075-T6 `Sy 503 MPa`):**
  - **Realistic anti-tipping assembly stops the 44.8 mm tipping and cuts slot-wall stress:** adding the `6X25` steel pin contact, bolted `ExtLimbClamp` (two M3 ties), and compression-wall `LimbSeat` (`z_loc = 2.0..14.5 mm`, `assumed`) reduces max clamp displacement from **`44.8 mm` (untipped in `FE-CCX`) to `0.085 mm`** (`0.170 mm` on the rigid-pin baseline), with `0.0 %` equilibrium error.
  - **Slot wall passes cleanly (`margin 5.64`):** the `LimbSeat` carries `383.7 N` (`58.6 %` of total `F_y = 654.6 N`) directly across the slot, reducing converged tension-wall plate stress to **`89.2 MPa`** (vs `154.7 MPa` rigid-pin baseline and `140.2 MPa` in `rows.json`).
  - **Blind-end Ø5/Ø6.05 pin bore corner is singular:** at `[-67.63, 83.20, 35.82]` (`z_loc = -9.0 mm`), stress climbs monotonically with mesh refinement (`372.0 MPa` at `h=0.25 mm` -> `453.3 MPa` at `h=0.14 mm` -> `753.1 MPa` at `h=0.10 mm`). It is **never quoted as a finite margin**, masked `#ff00ff` under `not_converged` across all 4 mapped clamp nodes.

## 1. Geometry provenance, volume & GLB alignment

| Part | STEP / FE geometry (frame B) | GLB (`px2_2026-12-04/px2.glb`) | Alignment & volume check |
|---|---|---|---|
| `Tensioner#1` | `docs/fe/inputs/Tensioner.step` (`15747.14 mm^3`, half `7877.15 mm^3`, bounds `[-250.69, -47.54, 12.90] .. [-182.53, 47.44, 23.00]`) | `3051` verts, `closed=False`, `11974 mm^3`, bounds `[-250.69, -35.28, 12.90] .. [-180.69, 35.18, 23.00]` | Central root aligns (`median_vertex_to_fe_mm = 0.0001 mm`); wing tips predate CAD-A3 (`max_vertex_to_fe_mm = 7.72 mm`). Exported with `sym_y = -0.05`, `allow_cad_mismatch = true`. |
| `LimbClamp#1` | `docs/fe/inputs/LimbClamp.step` (`4473.85 mm^3`) + fused spacer (`bow_geom.py`) via `A. Cam-1/LimbClamp-1` | `1432` verts, `4510.23 mm^3` (no Ø3.0 hole at `(10, 0)`) | `median_vertex_to_fe_mm = 0.0 mm`, `max = 0.262 mm`, `1240` surface vertices. |
| `MirrorLimbClamp#1` | `mirror_y = true` (`y -> -y`) | `1432` verts | `median_vertex_to_fe_mm = 0.0 mm`, `max = 0.262 mm`, `1240` surface vertices. |
| `LimbClamp_Lower#1` | `mirror_y = false`, `mirror_z = 23.317206` | `1438` verts | `median_vertex_to_fe_mm = 0.0 mm`, `max = 0.315 mm`, `1244` surface vertices. |
| `MirrorLimbClamp1_Lower#1` | `mirror_y = true`, `mirror_z = 23.317206` | `1438` verts | `median_vertex_to_fe_mm = 0.0 mm`, `max = 0.315 mm`, `1244` surface vertices. |

## 2. Tensioner Winder FE results (`docs/fe/crosscheck/fe_bow_tensioner.json`)

Boundary conditions: symmetry on `y = -0.05 mm` (`uy = 0`), rear clamp cheek held on `y = 10.5 mm` (`x <= -224.5`), total `Ts_N` along cable direction `d` applied on slot-bearing patch (`z = 14.0..16.9`, avoiding `1.0x45` chamfers so force matches `Ts_N * d` exactly rather than `fe.bearing`'s normal-amplified projection) plus balanced out-of-plane M6 couple (`F_couple = Ts_N * (20.0 - 15.45) / arm`) across top flange (`z = 18.0`) and bottom washer (`z = 12.9`). No unrounded sharp corners remain in `Tensioner.step` (`not_converged = []`).

| Case (Winder `fe_key`) | `Ts_N` (N) | Nodes | Peak `vM` (MPa) & region | Convergence (`h 0.3 -> 0.15 mm`) | Eq. err (%) | Max disp (mm) | Margin (`503 MPa`) |
|---|---|---|---|---|---|---|---|
| `c_leg2_shot_E40` (`8ce0ce4f3f2ee819`) | `1829.8` | `101,454` | **`436.0`** root (`432.7` wing) | **`+2.61 %`** (`converged: true`) | `0.00` | `0.527` | **`1.15`** |
| `b_shot_E40` (`479bb7bc6201c520`) | `1708.4` | `99,679` | `442.1` edge (`332.5` wing / `239.3` root) | **`+0.04 %`** (`converged: true`) | `0.00` | `0.418` | `1.51` (wing >4.5 mm) |
| `c_latched_E40` (`e1b4d0d0de9915da`) | `804.8` | `100,772` | **`258.4`** root (`314.8` washer wing) | **`+0.83 %`** (`converged: true`) | `0.00` | `0.262` | **`1.95`** |
| `c_leg2_dryfire_EA300_p2pick` (`12d9310d88540b80`) | `1704.5` | `101,361` | **`400.2`** wing (`387.4` root) | **`+0.62 %`** (`converged: true`) | `0.00` | `0.499` | **`1.26`** |
| `c_leg2_dryfire_2300N_ep` (`727a516f032a305c`, EP) | `2300.0` | `55,129` | **`540.0`** root (`605.6` wing) | single mesh (EP `7075-T6-ep`) | `0.00` | `0.626` | `0.93` (yielded) |
| `EA1200_ep` / `2900N_ep` (EP collapse runs) | `3787.1` / `2900.0` | `101k` / `55k` | plastic hinge collapse (`Su = 572 MPa`) | step cutback `< 5e-4` at `t=0.847` / `0.888` | — | — | **fails (`~2575-3209 N`)** |

Scaled `E35 p2_pick` summary: `latched` (`493.5 N`) = `158.4 MPa` (`margin 3.18`); `154 gr shot` (`1321.8 N`) = `314.9 MPa` (`margin 1.60`); `dry_fire EA 300 p2_pick` (`1704.5 N`) = `400.2 MPa` (`margin 1.26`); `DRY-PAST EA 300` (`3443-3487 N`) and `EA 1200` (`3787.1 / 7284 N`) exceed plastic hinge collapse (`~2575-3209 N`).

## 3. LimbClamp Winder FE results (`docs/fe/crosscheck/fe_bow_limb_clamp.json`)

Load: `clamp_N = 1985.0 N` (`992.5 N` per clamp, `154 gr E40 (c)` brace split `exit = 639.1 N`, `far = 78.4 N`, `floor = 679.6 N`).
- **Rigid-pin baseline (`afa9a742aabc38ac`):** radial-only cylindrical pin boundary condition (`ur = 0`) + rigid-body pin-end `z` / spacer `x` stops (matching `AS-SIZE-FE / FE-CCX` baseline).
- **Assembly anti-tipping model (`80431cb7ca521cf7`, `assumed`):** 4-body contact assembly with `6X25` steel axle pin (`E = 210 GPa`, fixed `xyz` at `z_loc = -17`, `xy` at `z_loc = -9.1`), `ExtLimbClamp` (`body 2`) tied at both M3 bolts, compression-wall `LimbSeat` (`body 3`, `E = 35 GPa` over `z_loc = 2.0..14.5 mm`, `assumed`), 3 frictionless surface-to-surface contacts (`k = 5*E`), and spacer axial `z` restraint (`z_loc = 22.0 mm`, `0.83 N` reaction, eliminating `-9.97 mm` rigid-body axial drift).

| Metric (`1985.0 N` clamp_N) | Rigid-pin baseline (`afa9a742aabc38ac`) | Realistic assembly (`80431cb7ca521cf7`) | Untipped 1-way pin (`FE-CCX` ref) |
|---|---|---|---|
| Nodes / elements | `95,996` / `59,795` | `98,823` / `60,589` | — |
| Equilibrium error (%) | `0.00 %` | `0.00 %` (`LimbSeat F_y = -383.7 N`) | — |
| Max clamp displacement (mm) | `0.1699` | **`0.0850`** | `44.8` |
| Tension wall plate (`peak_in`, `z -7..14.8`) | **`154.67 MPa`** (`+0.36 %` conv.) | **`89.23 MPa`** (`+2.26 %` conv.) | — |
| Tension wall (`z > -7` plate face) | `147.89 MPa` | `84.25 MPa` | — |
| Tab and wall root | `272.29 MPa` | `228.06 MPa` | — |
| End wall and slot corners | `75.28 MPa` | `53.86 MPa` | — |
| Blind-end bore corner (`not_converged`) | `394.87 MPa` (`h=0.15 mm`) | `372.0` (`h=0.25`) -> `453.3` (`0.14`) -> `753.1` (`0.10`) | `316 -> 560 -> 551 MPa` |

## 4. Spot-by-spot comparison vs `px2_twin/effort/rows.json` (`7075-T6 Sy 503 MPa`)

| `rows.json` id | Part / Check | `rows.json` @ ref load | 3D FE (`FE-BOW`) | Allowable (named) | Gap vs `rows.json` & explanation (> 15 %) |
|---|---|---|---|---|---|
| `limbclamp_slot_wall` | `LimbClamp` tension slot wall (`1985 N`) | `140.18 MPa` (`k=0.07062`) | **`89.23 MPa`** (assembly) / `154.67 MPa` (rigid) | `7075-T6 Sy 503 MPa (rows.json)` | **`-36.3 %`** (assembly; rigid is `+10.3 %`): assembly `LimbSeat` carries `383.7 N` (`58.6 %` of `F_y`) and bolted `ExtLimbClamp` shares yoke bending across the split face. |
| `limbclamp_exit_edge` | `LimbClamp` R1.5 exit edge (`1985 N`) | `241.10 MPa` (`k=5.4117, n=0.5`) | Analytical line-contact Hertz | `line-contact yield onset 1.67 Sy = 840 MPa (rows.json)` | Not compared element-for-element: `rows.json` uses analytical Hertzian line contact on R1.5; FE distributes exit load over the patch (`exit_sel`). |
| `limbclamp_end_wall` | `LimbClamp` blind-slot end wall (`1985 N`) | `7.74 MPa` (`k=0.003897`) | **`53.86 MPa`** (assembly) / `75.28 MPa` (rigid) | `7075-T6 Sy 503 MPa (rows.json)` (6061 ref `276 MPa`) | **`+596 %` (`+46 MPa`)**: `rows.json` uses 1D STR-08 end-wall plate bending alone, whereas 3D FE includes the local floor-to-wall slot corner fillet stress concentration (`u = 0.11`, `margin 9.3x` in 7075-T6). |
| `limb_end_face_bearing` | Limb end face on T3 (`1985 N`) | `6.82 MPa` (`k=0.003438`) | Applied `floor_sel = 679.6 N` (`~6.8 MPa`) | `6061-T6 bearing ref 276 MPa (rows.json)` | Matches applied normal reaction `n * 1985 / 100 mm^2 = 6.82 MPa` (limb body is not in `LimbClamp.step`). |
| `tensioner_ear_root` (`active: false`) | `Tensioner` AS-SIZE hand (`1829.8 N`) | `171.4 MPa` (`k=0.09369`, 6061 ref) | **`436.0 MPa`** (S-root) / `432.7 MPa` (wing) | `7075-T6 Sy 503 MPa (rows.json)` | **`+154 %`**: `rows.json` AS-SIZE hand rows (`active: false`) lack the S-shaped root & wing stress concentration established by `TENS-ROOT2` and confirmed here (`~2.5x` higher). |
| `tensioner_slot_bearing` / `ligament` (`active: false`) | `Tensioner` M6 slot bearing & shear-out (`1829.8 N`) | `89.7` / `50.7 MPa` (`active: false`) | Governed by S-root & wing above | `7075-T6 Sy 503 MPa (rows.json)` | **`> 15 %` vs 3D FE peak**: superseded in `rows.json` (`active: false`) because S-root & leg-end wing govern over local M6 slot bearing. |

## 5. Manifest registration & verification

Registered 9 fields in `data/fe_fields/manifest.json` (`px2.fe_manifest` v1.0):
- `SliderBody_MidPlateV2#1` + `MirrorSliderBody_MidPlateV2#1` (`L1_cocking_MID_BR_pick_7075`, existing)
- `Tensioner#1` (`shot_peak_154gr_E40_c_leg2`, `latched_rear_stop_E40_c`, `dry_fire_2300N_ep_c_leg2`)
- `LimbClamp#1`, `MirrorLimbClamp#1`, `LimbClamp_Lower#1`, `MirrorLimbClamp1_Lower#1` (`shot_peak_154gr_E40_c_assembly`, with blind-end corner in `not_converged`).

`C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe -m tools.fe export-all` exports cleanly from `C:\PX2work\fe_cache` without solving and skips all 9 fields (`0 exported, 9 skipped`) on re-run.

## Decisions

1. **Direct slot-bearing force instead of `fe.bearing` on Tensioner straight leg (`fe_bow.py`):** `fe.bearing` projects pressure onto local surface normals and scales by `1 / sum((-n * p) @ fh)`, which amplified force `4.74x` (`-3741, +7388 N`) because the cable direction `d` is `11.4 deg` off the straight slot wall. Applied `fe.force(bear_sel, Ts * d[:2])` inside `z = 14.0..16.9` (avoiding `1.0x45` chamfers), giving `0.00 %` equilibrium error.
2. **Exclude `b_shot_E40`'s artificial `bear_sel` edge (`r <= 4.5 mm`) from Tensioner peak reporting and export `c_leg2_shot_E40`:** `b_shot_E40` peaked at `442.1 MPa` `3.68 mm` from `KB` (at the `bear_sel` patch boundary); outside `r > 4.5 mm`, the true structural wing/root stress is `332.5 / 239.3 MPa`, matching `TENS-ROOT2` (`321 MPa`) within `3.6 %`. `Tensioner#1` twin export uses `c_leg2_shot_E40` (`8ce0ce4f3f2ee819`), `c_latched_E40` (`e1b4d0d0de9915da`), and `dry_fire_2300N_ep` (`727a516f032a305c`) so every exported field sits on the converged central plate (`-4.1 %` to `-6.3 %` at twin peak vertex, avoiding `EA300`'s off-GLB wing peak on the pre-CAD-A3 mesh).
3. **LimbClamp assembly anti-tipping supports (`assumed`) and spacer axial stop (`fe_bow.py`):** Added `ExtLimbClamp` M3 bolt ties and a compression-wall `LimbSeat` (`z_loc = 2.0..14.5 mm`, `E = 35 GPa`) plus a single spacer-end `z` DOF constraint (`z_loc = 22.0 mm`, `0.83 N` reaction) to eliminate frictionless axial Z drift (`-9.97 mm` in unrestrained probe), keeping tipping displacement at `0.085 mm` vs `44.8 mm`.
4. **Coarse-STL peak lookup & `cad_glb_mismatch` detection (`tools/fe/twin.py`, `tools/fe/test_fe.py`):** SolidWorks STL exports lack interior vertices on flat rectangular plates (`LimbClamp#1` nearest vertex `3.49 mm` from `[15.8, -5.67, -7.04]` while `median_vertex_to_fe_mm = 0.0 mm`), and `Tensioner#1` differs by `max = 7.72 mm` on pre-CAD-A3 wings. Updated `map_to_twin` to allow nearest-vertex fallback when `median(dist) <= 0.25 mm` and flag `cad_glb_mismatch` when `dist.max() > 1.0 mm` (`allow_cad_mismatch=True`), plus updated `tools/fe/test_fe.py` and `px2_twin/web/3d/test_fe_tex.py` for multi-part discovery and STEP-to-STL tolerances.
5. **Windows `_runner_alive` race guard (`tools/fe/ccx.py`):** Retried `runner_alive.json` reads up to 3 times on transient `OSError` from `os.replace` contention and extended wait tolerance to `180 s` so long Winder contact solves do not spuriously abort.
