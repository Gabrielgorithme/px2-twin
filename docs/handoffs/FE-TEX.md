# FE-TEX: 3D FE Stress Colour Mode, Repeatable `export-all`, and Live Linear Parameter Scaling

## Plain summary (for Gabriel)
- The 3D twin can now colour any part that has a CalculiX result (`data/fe_fields/`) per vertex by its local `stress / allowable` (`u`) using the same viridis + red over-limit scale as Effort mode, while parts without an FE field keep their Effort (or material) colour.
- A declarative manifest (`data/fe_fields/manifest.json`) and one command (`python -m tools.fe export-all`) map registered FE studies (and their `y = 0` mirror parts) from the FE cache onto the active CAD mesh set in seconds without re-solving, skipping up-to-date fields on reruns.
- Pre-baked linear FE fields scale live with twin parameters (bolt mass, dry fire, string EA, and timeline phase) via backend-computed scaling factors (`POST /api/fe_fields/scale`), keeping zero stress arithmetic in the browser while enforcing honesty guards for nonlinear studies (`nonlinear — not scaled`), extrapolation past yield (`linear extrapolation past yield`), load-ratio shifts (`approximate (load ratio shifted)`), singular/not-converged corners, and stale GLB hashes.
- The `MidPlateV2` demo field is updated to 7075-T6 (`455 MPa`, MID-BR D1) at MID-BR's governing L1 pick point (`string_x_B = -130.14 mm`), plus its mirror `MirrorSliderBody_MidPlateV2#1`.

## How to turn it on
- **Workstation UI:** open **More → Colour → FE stress** (remembered in `localStorage` under `px2.va.colour`).
- **URL flag:** append `?colour=fe` or `?fe=1` (e.g. `http://127.0.0.1:8000/web/3d/ws_v/a/index.html?build=p2_pick&colour=fe`).
- **Inspect drawer:** toggle **FE stress (3D per-vertex)** under **Overlays**.
- **Legend controls:** switch **Case** between `Auto (phase)` (latched / shot_peak / dry_fire) and any discovered case, or switch **Scaling** between `Live` and `Baked (1.0x)`. The legend displays the case name, allowable, baked vs live load, scaling status, governing peak `u`, and `"simulated"`.

## What changed
- `tools/fe/twin.py`, `tools/fe/__main__.py`, `tools/fe/__init__.py`: added `px2.fe_field` v1.1 fields (`case_group`, `allowable_name`, `scaling`, `not_converged`), `mirror_y` support, and `export_all` / `python -m tools.fe export-all`.
- `data/fe_fields/manifest.json`: registered `SliderBody_MidPlateV2#1` + `MirrorSliderBody_MidPlateV2#1` (`fe_key = a1c13faeb28921f8`, `455 MPa`, linear scaling on `slot_front_N`, `ratio_check` on `slot_rear_N`). Superseded 6061 demo files moved to `data/fe_fields/SliderBody_MidPlateV2/_archive/`.
- `px2_twin/twin/fe_fields.py` + `px2_twin/api/server.py`: read-only endpoints `GET /api/fe_fields` (auto-discovery + staleness), `GET /api/fe_fields/<part>/<file>` (strictly confined inside `data/fe_fields/`, refusing `..`, backslashes, `_archive`, and disallowed extensions), and `POST /api/fe_fields/scale` (live scale factors + guards from `effort_timeline.sample_loads` / `point_loads`).
- `px2_twin/web/3d/fe_stress.js`, `looks.js`, `overlays.js`, `viewer.js`, `ws/workstation.js`, `ws_v/a/va_look.js`, `ws_v/a/a.css`, `ws_v/a/a.js`, `ws_v/a/fe_check.js`: 3D per-vertex FE stress view, 256-entry `SRGB_TO_LIN` LUT, `#ff00ff` `not_converged` marker, adaptive outline luminance (`userData.outlineLum`), legend/contour integration, and in-page self-check `?fecheck=1`.
- `px2_twin/web/3d/test_fe_tex.py`, `docs/fe/CALCULIX.md`.

## Observed numbers
- **MidPlateV2 re-export (`SliderBody_MidPlateV2#1` & `MirrorSliderBody_MidPlateV2#1`, `a1c13faeb28921f8`, `455 MPa` 7075-T6 `assumed`, `L1_cocking_MID_BR_pick_7075`):**
  - Twin governing peak: `108.0 MPa` vs `110.85 MPa` FE (`-2.55 %`), `twin_u = 0.2374`, `peak_gap = 0.000 mm` (element `0.153 mm`), `219` matching vertices within `3.16 %`, `2684` vertices per plate (`simulated`).
- **`export-all` repeatability (`python -m tools.fe export-all`):**
  - Run 1 exported `2` fields (`SliderBody_MidPlateV2`, `MirrorSliderBody_MidPlateV2`) without calling `fe.solve` (`measured`).
  - Run 2 skipped `2` up-to-date fields, preserving file mtimes (`measured`, `< 2.0 s` asserted in `test_export_all_idempotent_and_no_solver_call`).
- **Live scaling & guards (`test_live_scaling_and_honesty_guards` on `p2_pick`):**
  - `MidPlateV2` live `slot_front_N` scaling across `p2_pick` timeline samples matches `live_load_N / ref_load_N`, with `no_load` reported during phases where `slot_front_N` is absent (`simulated`).
  - Linear `Tp_N` field scales in exact proportion `F_live / ref_load_N` between `154 gr` and `250 gr`, triggers `"linear extrapolation past yield"` on `dry_fire` at `EA = 1200 kN`, refuses scaling on `mode: "none"` (`"nonlinear — not scaled"`), flags `"approximate (load ratio shifted)"` when `ratio_check` exceeds `tol`, computes multi-load weights on `mode: "superposition"`, and keeps v1.0 files readable (`simulated`).
- **Browser self-test & frame time note:**
  - Inside this worker session's Windows terminal sandbox (`BypassSandbox: false`), nested Chromium rendering cannot launch (`msedge.exe --headless=new` times out with `CoCreateInstance of Elevator failed: hr =80070005` / `USB Access is denied`; `chrome.exe` exits immediately with `rc=2147483651`). Therefore `test_fe_tex_browser_selftest` (desktop `1600x1000` 4-vertex colour readback, legend check, live `< 1 ms` paint timing, outlines, guards, and FE on/off frame time) and `375 px` phone emulation frame time were not executed inside this sandbox and run under the unsandboxed orchestrator test runner (`run2.py`).

## Decisions
1. **MidPlateV2 demo FE key `a1c13faeb28921f8` (`midbr_asdrawn_m130p14`) with `455 MPa` allowable and `next_cad_fe_key: d1c49d1a973acd20`:**
   - *Alternatives:* export grooved `d1c49d1a973acd20` (`midbr_pick_drawn_fronty`) directly onto the current `px2_2026-12-04` GLB, vs export the ungrooved `a1c13faeb28921f8` at MID-BR's exact pick point (`string_x_B = -130.14 mm`, `140.7 N` at E40).
   - *Why:* `px2_2026-12-04/px2.glb` predates CAD-E and does not yet have the stow groove cut out of its mesh. Grooved `d1c49d1a973acd20` peaks at `(-3.09, 6.46, 14.85)` inside the solid plate, so `map_to_twin` on the ungrooved GLB reads `-18.14 %` below the FE peak (`check.peak_value_within_5pct = False`, failing `tools/fe/test_fe.py::test_fe_field_demo_export`). Using `a1c13faeb28921f8` (where linear elastic traction stress is invariant between 6061 and 7075 at `nu = 0.33`) at MID-BR's pick point with `455 MPa` (`MID-BR D1`) passes the 5 % mapping check (`-2.55 %`, `0.00 mm` peak gap), and `next_cad_fe_key` records `d1c49d1a973acd20` for one-line switch once CAD-E updates the GLB.
2. **Parts without an FE field keep their Effort colour (when Effort is active, else CAD material):**
   - *Alternatives:* paint non-FE parts hatched purple `"no model"` vs leave them in Effort colour.
   - *Why:* both modes share the exact same `EFFORT_STOPS` / `OVER_LIMIT` (`stress / allowable`) scale; keeping Effort colours on un-baked parts lets the user see FE hotspots on detailed parts (e.g. `MidPlateV2`, cams, trigger) in context of the rest of the mechanism's utilisation without blanking out 190+ parts.
3. **Distinct `#ff00ff` (magenta) marker for `not_converged` vertices:**
   - *Alternatives:* hatched purple or `OVER_LIMIT` red.
   - *Why:* red means `u > 1.0` (real yield exceedance) and hatched purple means `"no sim value"`; vivid magenta sits completely outside `EFFORT_STOPS` and `OVER_LIMIT` so singular corners are unmistakable and never misread as a stress value.
4. **Backend pre-computes per-sample scale tables on `POST /api/fe_fields/scale`:**
   - *Alternatives:* compute scaling factors from `payload.samples` in JavaScript.
   - *Why:* obeys the `effort.js` rule that the page performs zero stress/load arithmetic; fetching the scale table once per shot setting lets timeline scrubbing and live parameter updates repaint vertex buffers in a tight typed-array loop (`SRGB_TO_LIN` LUT) without per-frame network calls.
5. **Adaptive outline luminance hook (`material.userData.outlineLum`) in `looks.js`:**
   - *Alternatives:* hardcode dark outlines on all FE parts (`color: 0xffffff` material base colour).
   - *Why:* vertex-coloured materials leave `material.color` white (`lum = 1.0`), which would draw dark lines over dark-purple (`u ≈ 0`) regions; computing the mean linear luminance of the painted vertices lets `LookManager.syncOutlines` pick `onDark` vs `onLight` cleanly.
