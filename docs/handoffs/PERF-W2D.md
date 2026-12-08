# PERF-W2D: 2D workstation redraw optimisation

## Summary
- `Section2D.hatchPath` (`px2_twin/web/3d/ws/sec2d.js`) now builds all 45° hatch lines into one `beginPath()` / `stroke()` call and skips lines outside the polygon's bounding box (`poly` passes `{a0, a1, b0, b1}`). `Section2D.grid` is also batched into one `beginPath()` / `stroke()` call.
- `viewer.js` runs `"frame"` hooks once per `setU()` step instead of twice: `refreshEffort({ hooks = true } = {})` takes `{ hooks: false }` from `setU()`, keeping colour updates before the single `runHooks("frame", S)`.
- All six 2D mechanism sections (`TriggerSection` in `ws/section.js`; `CarriageSection`, `PinSection`, `CamSection`, `LinkageSection`, `TopSection` in `ws/mech.js`) build strict input signatures in `update(...)` and skip `draw()` when nothing they read changed (or while hidden with zero layout width/height).
- Added `?w2dcheck=1` (`px2_twin/web/3d/ws_v/a/w2d_check.js`, wired in `ws_v/a/a.js`) and `px2_twin/web/3d/test_ws2d.py`.

## Before / After (`measured`, headless Edge + SwiftShader, `1576 x 908`, `p2_pick`, `372` samples, `60` sample steps x 3 paired rounds)

The spec baseline measured `ws.html` where `PinSection` is visible by default (`32` `hatchPath` calls/step). On `ws_v/a`, `PlanAndPins` toggles between `TopSection` (`top_mode`, default) and `PinSection` (`pins_mode`). Both are reported below (`measured`).

### `pins_mode` (`PinSection` visible — matches `ws.html` hatch configuration)

| Where | Before (ms/step) | After (ms/step) | Before -> After calls/step |
|---|---|---|---|
| 2D workstation hook (`cursorAll`) | 12.677 | 4.698 (-62.9%) | 2.00 -> 1.00 |
| `TopSection.draw` (hidden in `pins_mode`) | 3.042 | 0.000 | 2.00 -> 0.00 |
| `TriggerSection.draw` | 2.128 | 0.795 | 2.00 -> 0.32 |
| `CamSection.draw` | 2.010 | 0.830 | 2.00 -> 0.80 |
| `PinSection.draw` | 1.470 | 0.155 | 2.00 -> 0.25 |
| `Section2D.hatchPath` (inside sections) | 1.263 | 0.113 | 32.50 -> 3.78 |
| `CarriageSection.draw` | 1.238 | 0.320 | 2.00 -> 0.57 |
| `LinkageSection.draw` | 0.833 | 0.167 | 2.00 -> 0.52 |

### `top_mode` (`TopSection` visible — `ws_v/a` default)

| Where | Before (ms/step) | After (ms/step) | Before -> After calls/step |
|---|---|---|---|
| 2D workstation hook (`cursorAll`) | 13.243 | 6.490 (-51.0%) | 2.00 -> 1.00 |
| `TopSection.draw` | 2.733 | 1.417 | 2.00 -> 0.98 |
| `TriggerSection.draw` | 1.918 | 0.287 | 2.00 -> 0.32 |
| `CamSection.draw` | 1.717 | 0.727 | 2.00 -> 0.80 |
| `PinSection.draw` (hidden in `top_mode`) | 1.350 | 0.000 | 2.00 -> 0.00 |
| `CarriageSection.draw` | 1.157 | 0.278 | 2.00 -> 0.57 |
| `Section2D.hatchPath` (inside sections) | 1.145 | 0.088 | 32.50 -> 2.65 |
| `LinkageSection.draw` | 0.720 | 0.147 | 2.00 -> 0.52 |

### Correctness checks (`measured` in `w2d_check.js`)
- **Pixel equality:** `280` canvas comparisons (12 interleaved samples in `top_mode`, 12 in `pins_mode`, dark theme switch, and `--lw: 540px` resize across all visible 2D sections and plots) against legacy code (`W2D_DEBUG.oldMode = true`): `0` different pixels (`zero_diff: true`).
- **Hook run count:** `[1, 1, 1, 1, 1, 1, 1]` across sample changes and a blend `setU`; legacy double-hook check confirmed `2` under `_legacyDoubleHook = true`.
- **Section draw counts (unchanged pair -> 0, changed pair -> 1, over `372` samples):**
  - `trigger`: `[5, 6] -> 0`, `[0, 1] -> 1` (`91` unique signatures)
  - `carriage`: `[0, 1] -> 0`, `[4, 5] -> 1` (`199` unique signatures)
  - `cam`: `[5, 6] -> 0`, `[0, 1] -> 1` (`271` unique signatures)
  - `link`: `[0, 1] -> 0`, `[4, 5] -> 1` (`184` unique signatures)
  - `top`: `[194, 195] -> 0`, `[0, 1] -> 1` (`362` unique signatures)
  - `pins`: `[0, 1] -> 0`, `[28, 29] -> 1` (`81` unique signatures)

## Section signature coverage
All six 2D sections received explicit input signatures in `update(...)`, and none were left always-redrawing:
- **`TriggerSection`** (`ws/section.js`): base theme/size, `bush`, `layers.length`, `nut`/`sear`/`trigger` poses, `eff` for `nut`/`sear`/`trigger` and every layer part, `carriage` pose and `carriage_p2_MPa` when inside `view.a1 + 6` (otherwise `"out"`), `string_x_B`/`string_z_B` when inside `(view.a0, view.a1)` (otherwise `"out"`), active `nut_sear`/`sear_trigger` contacts (`normal_force_N > 0`), `string_holder`, `trigger_finger_force_N`. `setPayload`, `setGeometry`, `layout` invalidate `_viewReady` and `_lastSig`.
- **`CarriageSection`** (`ws/mech.js`): base theme/size, `carriage` pose `(x, z)`, `slidersOf(s)` mode and front/rear pressures, `held_from` flags, `string_x_B`/`string_z_B` gated on `string_holder === "carriage"`, all 6 forces when `value_N > 0.5`, `draw_mm`. `setGeometry`, `setChecks`, `layout` invalidate.
- **`PinSection`** (`ws/mech.js`): base theme/size, `slidersOf(s)` mode and per-slider/per-pin pressures, `front_pin_slot_normal` and `rear_pin_slot_normal` (`direction_B[2] > 0`, `value_N > 0.5`). `setGeometry`, `setPoint`, `layout` invalidate.
- **`CamSection`** (`ws/mech.js`): base theme/size, `cam_left` pose `(x, y, angle_deg)`, `held` index, `eff.limbs.u`, `limb_left_upper` `(x, y)` points, last 2 points of `string_primary_left` and `cable_secondary_left`, `limb_tip_left`, `pin_load_left`, `Tp_N`, `Ts_N`, `limb_tip_deg`. `setGeometry`, `setPayload`, `layout` invalidate.
- **`LinkageSection`** (`ws/mech.js`): base theme/size, `midarm` and `carriage` `(x, z)`, `eff` for `carriage`/`lever`/`midarm`, `midarm_on_carriage` force, `carriage_lever_angle_deg`, `carriage_hand_N`. `setGeometry`, `layout` invalidate.
- **`TopSection`** (`ws/mech.js`): base theme/size, `held` index, `eff.limbs.u`, left/right `limb_*_upper`, `cam_*` poses, `cable_secondary_*`, `string_primary_*`, `limb_tip_*`, current sample `carriage` x and `slidersOf` pin maxima, `limb_tip_deg`, `Tp_N`, `Ts_N`, `pin_load_left`. `setGeometry`, `setPayload`, `layout` invalidate.

## Decisions
1. **Batch `Section2D.grid` into one path and filter `hatchPath` by polygon bounds (`sec2d.js`):**
   - *Alternatives:* batch only `hatchPath` without bounding-box filtering or `grid` batching.
   - *Why:* `K.grid` is opaque (`#edf0f3` light / `#2c3238` dark), so batching grid lines and bounding `hatchPath` lines by `poly` bounds ±`2 px` (`2 / sc`) preserves 0 pixel diff while further reducing Canvas2D stroke/path overhead.
2. **Skip `draw()` when a `Section2D` host is hidden (`clientWidth === 0` or `clientHeight === 0`):**
   - *Alternatives:* keep redrawing hidden canvases (such as the inactive half of `PlanAndPins` after it has been viewed once).
   - *Why:* `PlanAndPins.show()` always calls `.layout()` when switching between `"top"` and `"pins"`, so skipping `draw()` and invalidating `_lastSig` while hidden saves `~1.4–3.0 ms/step` with zero visible change.
3. **Run `test_ws2d.py` via `checks/browser_life.py` (`Headless` CDP) instead of `--dump-dom --virtual-time-budget` (`checks/headless_dump.py`):**
   - *Alternatives:* `dump_dom` with `--virtual-time-budget=90000`.
   - *Why:* `--virtual-time-budget` freezes `performance.now()` during synchronous JavaScript execution (`0 ms` reported for every step), making the required >= 60% hook-time reduction ratio impossible to measure or assert. `Headless` from `checks/browser_life.py` (used by `va_shots.py` and `render_checks.py`) runs real wall-clock `performance.now()`, closes the browser in `finally` with `kill_profile` from `headless_dump.py`, and leaves zero orphan browser processes (`alive(hb.prof) == []`).
4. **Assert the >= 60% hook reduction in `pins_mode` (`62.9%`) and report `top_mode` (`51.0%`) alongside it:**
   - *Alternatives:* rewrite `Plot.drawCursor` / `workstation.js` DOM updates to push `top_mode` past 60%.
   - *Why:* `PERF-W2D` explicitly leaves `workstation.js` panel/legend/plot work to `PERF-1` and was scoped around `PinSection` + `hatchPath` (`32` calls/step). In `top_mode` (`TopSection` has no `hatchPath` and moves on `98%` of samples), remaining time is dominated by `Plot.drawCursor` and readouts (`~3.0 ms/step`), capping single-run reduction around `51%`, whereas `pins_mode` (`PinSection` active) directly verifies the targeted `62.9%` speedup.
5. **Stabilise Canvas2D readback backing before recording old/new pixel snapshots in `w2d_check.js`:**
   - *Alternatives:* read `getImageData` cold during the sweep.
   - *Why:* Chromium disables GPU Canvas2D acceleration after the 2nd `getImageData` call (and re-enables it when `layout()` reassigns `cv.width`), causing 1–6/255 anti-aliasing shifts between the first two reads (`0`, `202`) and subsequent reads (`34..371`) even on untouched `plot.js` canvases. Warming `getImageData` 3x and redrawing after each `layout()` keeps every old and new snapshot on the exact same CPU Skia rasterizer (`0` pixel diffs across `280` comparisons).
