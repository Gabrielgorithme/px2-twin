# PERF-3: Renderer Set-Up (Shadow Map on Demand, Small Parts Omitted, Conditional `preserveDrawingBuffer`)

Implemented on branch `run2/PERF-3` (cut from `main` after `PERF-1`). Measured in `px2_twin/web/3d/test_perf.py` under headless Edge + SwiftShader (`?build=p2_pick&nodense=1&shadows=0&aa=0&perfcheck=1`, `5` warm-up + `60` measured steps per scenario, mesh set `px2_2026-12-04`, `214` CAD parts).

## What changed
- `px2_twin/web/3d/polish.js` (`stageLights`):
  - Set `renderer.shadowMap.autoUpdate = false` unconditionally (before `if (shadows)`).
  - Set `renderer.shadowMap.needsUpdate = true` when shadows are enabled initially and inside `stage.fit(box, groundZ)` whenever the light frame or ground plane is resized/repositioned.
- `px2_twin/web/3d/viewer.js`:
  - Read URL flags before `new THREE.WebGLRenderer(...)`: `PRESERVE_BUFFER` is `true` only when the URL carries one of `selftest`, `vacheck`, `lookcheck`, `themecheck`, `edgecheck`, `fecheck`, `w2dcheck`, `perfcheck`, `perf`, `still`, `record`, or `grab` (with value not `"0"`/`"false"`), and `false` by default for normal viewing. Kept `antialias: params.get("aa") !== "0" && !SMALL`, `setPixelRatio(Math.min(PIXEL_RATIO_CAP, ...))`, `outputColorSpace`, and tone mapping unchanged.
  - Added `shadowDirty()` (`renderer.shadowMap.needsUpdate = true`) and wired it to every scene/shadow-casting change (list below).
  - In `drawNow()`, compared each part's `p.mesh.geometry` reference against `p._shadowGeom` from the previous frame so future `FE-DMESH` geometry swaps in `fe_stress.js` trigger `shadowDirty()` automatically without editing `fe_stress.js`.
  - In `loadGeometry()`, set `p.mesh.castShadow = (g.boundingSphere?.radius ?? Infinity) >= 4` (`SHADOW_MIN_RADIUS_MM = 4`), computing `boundingSphere` if absent.
  - Exposed `shadowDirty` and `setPartVisible` on `window.PX2V`.
- `px2_twin/web/3d/ws_v/a/perf_check.js` and `px2_twin/web/3d/test_perf.py`:
  - Updated `measureDrawCallSplit` to mark `renderer.shadowMap.needsUpdate = true` when probing `meshesPlusShadow`, and added `omitted_small_parts` / `total_cad_parts` counters.
  - Added `measurePerf3Checks` and assertions in `test_perf.py`: `preserveDrawingBuffer` `false` without flags (with same-task `draw + readPixels` check) and `true` with `?perfcheck=1`; `autoUpdate === false`; `< 4 mm` small-part `castShadow` checks; 60-step orbit with shadows enabled (`0` shadow-map renders, draw calls drop by `183`); bolt move + geometry swap dirty-flag checks; ground shadow pixel checks on sample pose change (`ArmSpacer#1` shadow path) and part hide/show (`LeftCam#1`).

## Canvas readers inventory and capture verification

Every call site reading WebGL or page pixels in `px2_twin/web/` and `C:\PX2work\visuals` was audited:

| Reader / Script | Call / Mechanism | How it works with conditional `preserveDrawingBuffer` |
|---|---|---|
| `px2_twin/web/3d/ws_v/a/edge_check.js:21,46` | `gl.readPixels` in `grab()`, `renderer.readRenderTargetPixels` in `idImage()` | Runs under `?edgecheck=1` (`PRESERVE_BUFFER: true`); `grab()` also calls `renderer.render()` synchronously in the same task before `gl.readPixels`, and `idImage()` reads an offscreen `WebGLRenderTarget`. |
| `px2_twin/web/3d/ws_v/a/fe_check.js:33,51,183,561` | `readRenderTargetPixels` (`vertexProbe`, `rampProbe`); `gl.readPixels` (`measureSyncFrameTime`, `screen_pixel`) | Runs under `?fecheck=1` (`PRESERVE_BUFFER: true`); both `gl.readPixels` calls also follow `renderer.render()` synchronously in the same task, and probes use offscreen `WebGLRenderTarget`s. |
| `px2_twin/web/3d/ws_v/a/perf_check.js:48,54,75` (+ `measurePerf3Checks`) | `gl.readPixels` after `V.draw()` | Runs under `?perfcheck=1` (`PRESERVE_BUFFER: true`); every `gl.readPixels` also follows `V.draw()` synchronously in the same JS task. |
| `px2_twin/web/3d/polish.js:371` (`measureFrameTime` / `PX2V.frameTime`) | `gl.readPixels(0, 0, 1, 1, ...)` after `renderFrame()` | Renders and calls `gl.readPixels` synchronously in the same `requestAnimationFrame` task (works with `preserveDrawingBuffer: false` too); `render_checks.py` step 17 also runs under `?selftest=polish`. |
| `px2_twin/web/3d/ws_v/a/{a.js,va_look.js,theme_check.js,w2d_check.js}` | 2D `<canvas>` `getImageData` only (WebGL canvas skipped) / DOM & material inspection | Do not read the WebGL canvas; also run under `?vacheck=1`, `?lookcheck=1|2`, `?themecheck=1`, `?w2dcheck=1`. |
| `px2_twin/web/3d/ws/record.js` & `checks/ws_record.py` | `PX2WS.record.at(t)` -> `V.draw()` + CDP `Page.captureScreenshot` | Opens `ws.html?build=...&record&grab` (`PRESERVE_BUFFER: true` via `record` and `grab`); `ws/record.js` calls no `readPixels`, `toDataURL`, or `captureStream`. |
| `px2_twin/web/3d/checks/ws_stills.py`, `ui4a_shots.py`, `ui4c_shots.py`, `render_checks.py`, `ws_v/a/{va_shots.py,ui4b_shots.py}` | `PX2V.draw()` + CDP `Page.captureScreenshot` | CDP captures the browser's composited swapchain frame after `PX2V.draw()` (`va_shots.py` also passes `vacheck=1`; `render_checks.py` passes `selftest=...` on self-test steps); optional `?still=1` flag also enables `PRESERVE_BUFFER` if needed. |
| `px2_twin/web/3d/shot.js` | Bolt mesh + timeline UI only | Does not read any canvas (`toDataURL`, `captureStream`, `readPixels` absent across all of `px2_twin/`). |
| `C:\PX2work\visuals\scripts\generate_visuals.py` | Matplotlib `Agg` + NumPy only | Does not open a browser or touch any WebGL/HTML canvas. |

One capture run per repo capture path (outputs written to gitignored `scratch/perf3_cap/`, verified non-empty with zero console errors):

| Capture script | Command target | Output file | Output size (bytes) | Status |
|---|---|---|---|---|
| `checks/ws_stills.py` | `ws.html?build=p2_pick&ws=a` at `phase:draw:-1` (`1280x720`) | `perf3_still.png` | `200,219` | `rc=0`, `errors: []` |
| `checks/ws_record.py` | `ws.html?build=p2_pick&record&grab` (`0.5 s` @ `4 fps`, `1920x1080`) | `perf3_rec.mp4` | `240,391` | `rc=0`, `frames: 2`, `errors: []` |
| `ws_v/a/va_shots.py` | `--only desktop` (`1920x1080`, `vacheck=1`) | `desktop.png` | `422,383` | `rc=0`, `check_pass: true` |
| `ws_v/a/ui4b_shots.py` | `--only light` (`1920x1080`, `vacheck=1`) | `light.png` | `422,383` | `rc=0`, `check_pass: true` |
| `checks/ui4a_shots.py` | `--only desktop` (`1920x1080`, no preserve flag) | `after_desktop.png` | `540,988` | `rc=0` |
| `checks/ui4c_shots.py` | `--only trigger_safe` (`1920x1080`, no preserve flag) | `after_trigger_safe.png` | `619,805` | `rc=0` |
| `checks/render_checks.py` | `--only 17 --lite --backend swiftshader` (`1280x800`) | `desktop_17a_hero.png` (+ 6 step-17 PNGs) | `247,674` (`110,364`–`325,014`) | `rc=0`, `ALL PASS` |

## Shadow triggers (`shadowDirty()` / `renderer.shadowMap.needsUpdate = true`)

Called on:
1. Initial shadow setup in `stageLights` (`polish.js`).
2. Light-frame / ground-plane fit (`stage.fit` in `polish.js` and `loadGeometry()` in `viewer.js`).
3. Mesh set load (`loadGeometry()`) and part-map load (`loadPartMap()`, which hides CAD string meshes).
4. Payload update (`applyPayload()`, which may rebuild limbs, tubes, and the bolt).
5. Any pose / animation / bolt change in `setU()` (including `setSample`, timeline slider scrub, playback).
6. Part hide / show (`setPartVisible()`, covering `#tree` part checkboxes, `#tree` assembly checkboxes, `?hide=`, and `setCutaway()`).
7. Look change (`setLook()`).
8. Geometry swap watcher in `drawNow()` (compares each `p.mesh.geometry` with `p._shadowGeom` from the prior frame, catching future `FE-DMESH` swaps in `fe_stress.js` without editing `fe_stress.js`).

NOT called on:
- Orbit, zoom, and pan (`OrbitControls` `"change"` -> `draw()` -> `drawNow()`).
- Canvas resize (`resize()`), orthographic `setView()`, or `CameraRig` camera-only easing (`rig.fly()` / `rig.step()` when no cutaway changes).

## Omitted small parts (`boundingSphere.radius < 4 mm`)

On mesh set `px2_2026-12-04` (`214` CAD parts total; `1` string part hidden for tube, leaving `213` visible CAD parts):
- Parts with `boundingSphere.radius < 4 mm` (`castShadow = false`): **`30` parts** (all visible; visible shadow casters drop from `213` to **`183`**).
- Five largest omitted parts:
  1. `SearRoller#1` (`SearRoller`) — radius `3.7828 mm`
  2. `SearRollerAxle#1` (`SearRollerAxle`) — radius `3.6401 mm`
  3. `M3 4mm Thick Spacer#1` (`M3 4mm Thick Spacer`) — radius `3.6056 mm`
  4. `DetentWire#1` (`DetentWire`) — radius `3.5668 mm`
  5. `MirrorM4 Washer#1` (`MirrorM4 Washer`) — radius `3.5200 mm`

## Before / After Numbers

### Draw-call split (still `orbit` pose, sample `186`, shadows enabled probe)

| Pass / Metric | Before (`PERF-0` / `PERF-1`) | After (`PERF-3`, dirty frame) | After (`PERF-3`, 60 orbit steps) |
|---|---:|---:|---:|
| Meshes (`outlines` off, `shadows` off) | `265` | `265` | `265` |
| Outlines (`LookManager.edgeGroup`) | `213` | `213` | `213` |
| Ground shadow plane (`ground-shadow`) | `1` | `1` | `1` |
| Shadow pass (when shadows enabled) | `213` | `183` (`-30` small parts) | **`0`** (`0` shadow renders over 60 steps) |
| **Total GPU draw calls (shadows on)** | **`692`** | **`662`** | **`479`** (`-183` vs dirty frame, `-213` / `-30.8 %` vs `PERF-0`) |

### Stage timings (median / p95 ms per step, headless Edge + SwiftShader, `?shadows=0&aa=0&perfcheck=1`)

Before = `PERF-1` handoff (`docs/handoffs/PERF-1.md`). Note that in the headless SwiftShader harness `?shadows=0` is set by `test_perf.py` so `render_finish` reflects CPU rasterisation with shadows off; the shadow-enabled orbit draw-call reduction is verified directly by `perf3_checks`.

#### Desktop (`1576 x 908`, `pixel_ratio = 1`)
| Stage | `colours_off` (before -> after) | `effort` (before -> after) | `fe_stress` (before -> after) | `orbit` (before -> after) |
|---|---|---|---|---|
| **`whole_step`** | `464.9 / 632.2 -> 417.8 / 529.9` | `450.1 / 588.0 -> 432.5 / 562.7` | `442.1 / 560.3 -> 434.2 / 552.9` | `389.4 / 486.6 -> 386.4 / 471.6` |
| **`script_part`** | `18.6 / 24.2 -> 17.2 / 25.5` | `17.6 / 31.3 -> 16.9 / 23.4` | `16.9 / 21.5 -> 16.6 / 31.8` | `0.6 / 0.9 -> 0.6 / 0.9` |
| `render_finish` | `446.3 / 608.0 -> 397.7 / 508.5` | `432.5 / 556.7 -> 414.1 / 531.2` | `425.2 / 538.8 -> 417.6 / 537.3` | `388.8 / 485.7 -> 385.4 / 471.1` |
| `draw.render` | `— -> 8.9 / 15.2` | `— -> 9.0 / 12.7` | `— -> 9.7 / 17.3` | `— -> 6.1 / 12.8` |
| `setU.refreshEffort` | `—` | `0.3 / 1.0 -> 0.3 / 0.8` | `0.9 / 1.3 -> 0.4 / 0.9` | `—` |

#### Phone (`375 x 812`, `pixel_ratio = 2`, drawing buffer `750 x 584`)
| Stage | `colours_off` (before -> after) | `effort` (before -> after) | `fe_stress` (before -> after) | `orbit` (before -> after) |
|---|---|---|---|---|
| **`whole_step`** | `— -> 362.1 / 461.0` | `— -> 364.1 / 442.8` | `— -> 359.4 / 434.8` | `— -> 300.8 / 409.0` |
| **`script_part`** | `18.6 / 23.5 -> 18.4 / 30.1` | `18.6 / 28.3 -> 17.2 / 24.6` | `19.1 / 24.6 -> 18.0 / 26.1` | `0.6 / 1.0 -> 0.6 / 1.6` |
| `render_finish` | `— -> 344.4 / 435.3` | `— -> 345.9 / 415.3` | `— -> 344.1 / 416.3` | `— -> 300.3 / 407.4` |
| `draw.render` | `— -> 9.1 / 12.6` | `— -> 9.0 / 15.2` | `— -> 9.6 / 14.7` | `— -> 6.2 / 14.6` |
| `setU.refreshEffort` | `—` | `0.3 / 0.6 -> 0.3 / 0.5` | `0.9 / 1.8 -> 0.4 / 0.9` | `—` |

### `perf3_checks` assertions (desktop & phone `375 px` identical counters)
- `preserveDrawingBuffer`: `false` without check/still/record flags (same-task `draw + readPixels` alpha `255`); `true` with `?perfcheck=1`.
- `renderer.shadowMap.autoUpdate`: `false`.
- `orbit_shadow_renders`: `0` and `orbit_dirty_flags`: `0` over `60` orbit steps; `orbit_draw_calls_drop`: `183` (`662 -> 479`).
- `bolt_move_marks_dirty`: `true`; `geom_swap_marks_dirty`: `true`.
- Ground shadow pixel under moving part (`ArmSpacer#1` shadow path, samples `29` vs `91`, same-task `V.draw() + gl.readPixels`):
  - Desktop `[1040, 373]`: `[163, 165, 167]` -> `[233, 236, 239]`, max RGB diff `72`.
  - Phone `[578, 157]`: `[160, 162, 165]` -> `[229, 232, 236]`, max RGB diff `71`.
- Ground shadow pixel on hide / show (`LeftCam#1`, same-task `V.draw() + gl.readPixels`):
  - Desktop `[761, 531]`: shown `[175, 177, 179]` -> hidden `[238, 241, 243]` (diff `64`) -> shown `[175, 177, 179]` (restore diff `0`).
  - Phone `[323, 301]`: shown `[174, 176, 178]` -> hidden `[237, 239, 242]` (diff `64`) -> shown `[174, 176, 178]` (restore diff `0`).

## Decisions
1. **Keep `shot.js` bolt `castShadow` unchanged (false) while testing `setU` bolt-move dirtying and moving-part ground shadow pixels:**
   - *Alternatives:* set `castShadow = true` on `shot.js`'s 4 bolt meshes.
   - *Why:* `PERF-0`'s shadow-pass baseline (`213` draw calls) included only the `213` visible CAD parts (`S.parts`), and the `PERF-3` spec forbids changing how the picture looks for parts `>= 4 mm` and asks for draw calls to drop by `PERF-0`'s shadow pass minus omitted `< 4 mm` parts (`213 - 30 = 183`). Keeping `shot.js` unchanged preserves the baseline picture and draw-call split, while `setU()` still marks `shadowDirty()` on bolt updates (`bolt_move_marks_dirty: true`) and the ground-pixel check uses a moving CAD part's shadow (`ArmSpacer#1`) across two `draw` samples.
2. **Treat `selftest`, `*check`, `perf`, `still`, `record`, and `grab` (when not `"0"`/`"false"`) as the `preserveDrawingBuffer` URL flags, and leave `ws_stills.py`/`ui4a_shots.py`/`ui4c_shots.py` unchanged:**
   - *Alternatives:* add `&still=1` to all screenshot scripts or omit `still`/`grab`.
   - *Why:* All JS `gl.readPixels` checks either carry a check flag (`edgecheck`, `fecheck`, `perfcheck`, `selftest`) or render and read in the same JS task (`measureFrameTime`, `test_perf.py` no-flag check), while `ws_record.py` carries `record` and `grab`. The remaining screenshot scripts (`ws_stills.py`, `ui4a_shots.py`, `ui4c_shots.py`, `va_shots.py`, `ui4b_shots.py`, `render_checks.py`) capture via CDP `Page.captureScreenshot` after `PX2V.draw()`, which was verified directly with zero errors.
3. **Check `p.mesh.geometry !== p._shadowGeom` for all `S.parts` in `drawNow()`:**
   - *Alternatives:* watch only parts currently in `S.feStress.state`.
   - *Why:* Checking all `214` parts is a single reference comparison per part (`~0.002 ms`) and catches `FE-DMESH` geometry swaps (including initial bind or fallback back to CAD geometry) even before or after `feStress.state` updates, with zero edits to `fe_stress.js`.
