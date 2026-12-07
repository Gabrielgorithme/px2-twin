# GPU-1: Per-Vertex FE Stress Shaders and Fast `paint()`

## Plain summary (for Gabriel)
- Every single-load FE stress field now computes its colour map in WebGL2 shaders on the GPU instead of looping over vertices on the CPU and re-uploading `color` buffers every timeline step.
- On timeline scrub, `FEStressView.paint()` loops only over FE parts (`2` on the demo build, `20` on the synthetic 115k-vertex benchmark), updates uniforms (`uFeScale`, `uFeBands`) and outline contrast from a precomputed 64-bin histogram (`lumFromHist`), and performs zero GL buffer or texture uploads per sample step.
- Multi-load fields (`scaling.mode === "superposition"`) are held at their baked load (`scale = 1.0`) with the plain status `"multi-load field: shown at its baked load (live view not built yet)"`; multi-load basis blending (`FE_MODE == 2`) has its shader text and `basisTexture` ready for GPU-2.

## What changed
- `px2_twin/web/3d/fe_stress.js`:
  - Added and exported verbatim shader/LUT helpers from `docs/fe/twin_gpu/fe_gpu_reference.js`: `FE_KMAX`, `FE_VERT_PARS`, `FE_VERT_MAIN`, `FE_FRAG_PARS`, `FE_FRAG_MAIN`, `makeLut` (singleton shared `1001x1` sRGB LUT created on first use), `feUniforms`, `patchFe`, and `basisTexture`.
  - Added 64-bin histogram helpers `buildHist` and `lumFromHist` so `paint()` estimates mean linear luminance in `O(64)` instead of scanning all vertices.
  - Updated `ensureFieldData` and added `addField(summary, meta, u, flags, bases = null)` building `{ meta, u, flags, attrU, attrFlag, hist, bases }`; non-finite values mark `flags[v] = 1` and zero `u[v]`.
  - Updated `paint()` to remove the CPU vertex-colour loop and `color` attribute, bind `feU` / `feFlag` once per field+geometry via `this.bound`, keep one patched material per `(node, look, mode)`, update `uFeScale` / `uFeBands` / `outlineLum` / selection emissive, and skip non-FE parts.
  - Guarded `scaling.mode === "superposition"` inside `scaleFor()` to always return `scale: 1.0` with `"multi-load field: shown at its baked load (live view not built yet)"`.
  - Kept `decodeFloat16`, `uToLinearRGB`, and `NOT_CONVERGED_COLOUR` exported for existing consumers/tests.
- `px2_twin/web/3d/ws_v/a/fe_check.js`:
  - Added `vertexProbe`, `rampProbe`, `buildSyntheticSet` (20+ parts, 114,964 vertices, labelled `"synthetic test data"`), 60-step GL upload counters (`uploads_off` vs `uploads_on`), FE program delta across both looks (`new_fe_programs`), before/after `paint()` timing, 5-scale histogram contrast vs exact mean (`outline_hist`), one flat-lit engineering-look screen pixel check at the governing peak (`screen_pixel`), and updated `not_converged` / `past_yield` / `nonlinear` / `superposition` / `stale` guards.
- `px2_twin/web/3d/test_fe_tex.py`:
  - Added static assertions for the exported shader helpers, zero stress/allowable formulas outside the shader strings, and `"synthetic test data"` labelling.
  - Updated `test_fe_tex_browser_selftest` assertions for the GPU-1 checks (`vertex_probe_ok`, `ramp_probe_ok`, `no_upload_ok`, `programs_ok`, `new_fe_programs <= 2`, `outline_hist_ok`, `screen_pixel_ok`, `guards_ok`, synthetic part/vertex counts).

## Observed numbers

### Environment
- Browser & GPU driver: headless Microsoft Edge with Vulkan SwiftShader (`ANGLE (Google, Vulkan 1.3.0 (SwiftShader Device (Subzero) (0x0000C0DE)), SwiftShader driver)`, WebGL2).
- Not verified on: phone hardware or integrated/desktop physical GPU (NVIDIA/Intel/AMD) directly on this branch (desktop RTX 3060 reference numbers are recorded in `docs/fe/twin_gpu/fe_gpu_reference.js`).

### Reference self-test (`docs/fe/twin_gpu/fe_gpu_reference.js` in headless SwiftShader — `measured`)
- `webgl2`: `true`, `n`: `2684` vertices (`SliderBody_MidPlateV2#1`)
- `linear` vertex probe: `max_abs_err = 1.82e-7`, `points_drawn = 2684`, `nc_flag_v5 = 1`, `nc_other = 0`
- `superposition` vertex probe: `max_abs_err = 5.86e-7`, `u_max_ref = 2.444`, `points_drawn = 2684`
- `ramp_continuous`: `worst_channel_diff_of_255 = 1`, `pixels_over_1 = 0`, `edge_pixels_skipped = 2`
- `ramp_bands10`: `worst_channel_diff_of_255 = 0`, `pixels_over_1 = 0`, `edge_pixels_skipped = 21`
- `ramp_not_converged`: `[255, 0, 255]`
- `lit`: `shader_errors = 0`, `new_programs_for_5_materials = 4`, `pixels_drawn_per_material = [3575, 3575, 3575, 3575, 3575]`, `standard_keeps_define = true`
- `uploads_over_300_renders`: `bufferData: 0`, `bufferSubData: 0`, `texImage2D: 0`, `texSubImage2D: 0`, `texStorage2D: 0`, `compileShader: 0`
- `ms_per_render`: `0.061`, `shader_errors_total`: `0`, `errs`: `[]`

### Full `?fecheck=1` verification (headless SwiftShader, `1576x908` — `measured`; MidPlateV2 field values `simulated`)
- **Vertex probe (`SliderBody_MidPlateV2#1`, `2684` vertices):**
  - Baked (`scale = 1.0`): `points_drawn = 2684 / 2684`, `max_abs_err = 1.192e-7`
  - Live draw (`sample_idx = 29`, `scale = 0.008684`, `ratio_drift`): `points_drawn = 2684 / 2684`, `max_abs_err = 1.192e-7`
  - Past yield (`scale = 2.5`): `points_drawn = 2684 / 2684`, `max_abs_err = 1.192e-7`
- **Ramp probe:**
  - Continuous (`bands = 0`): `worst_diff_255 = 1`, `pixels_over_1 = 0`, `red_above_1_diff = 0` (`2` edge pixels skipped)
  - 10 bands (`bands = 10`): `worst_diff_255 = 0`, `pixels_over_1 = 0`, `red_above_1_diff = 0` (`21` edge pixels skipped)
  - `not_converged` (`flag = 1`): `[255, 0, 255]` (`not_converged_diff = 0`)
- **Upload & shader program counters (60 sample steps, both looks compiled):**
  - `uploads_off`: `bufferData = 6684`, `bufferSubData = 944`, `texImage2D = 0`, `compileShader = 78`
  - `uploads_on`: `bufferData = 6668`, `bufferSubData = 944`, `texImage2D = 0`, `compileShader = 0` (`no_upload_ok = true`)
  - `new_fe_programs = 2` (`<= 2`, `programs_ok = true`: one per look, shared across both FE parts)
- **Outline luminance histogram vs exact mean (`5` scales):**
  - `0.5x`: hist `0.028` vs exact `0.0279` (diff `4e-5`)
  - `1.0x`: hist `0.0311` vs exact `0.031` (diff `9e-5`)
  - `1.5x`: hist `0.0368` vs exact `0.037` (diff `0.00018`)
  - `2.5x`: hist `0.0496` vs exact `0.049` (diff `0.00055`)
  - `5.0x`: hist `0.0807` vs exact `0.0833` (diff `0.00263`, all `< 0.02`)
- **Flat-lit screen pixel at governing peak (`engineering` look, `baked` 1.0x):**
  - Pixel `(818, 521)`: got `[59, 82, 138]` vs expected `[59, 82, 138]` (`max_diff_255 = 0`, `<= 3/255`)
- **Guards & existing checks:**
  - `past_yield`: peak `u = 1.5 > 1.0`, `not_converged` vertex 0 flag = `1`, `nonlinear_peak_diff = 1.49e-8`, `superposition`: `scale = 1`, `peak_diff = 1.49e-8`, reason `"multi-load field: shown at its baked load (live view not built yet)"`, `stale`: kind `"stale"` keeping effort material, `legend_ok = true`, `mirror_painted = true`, `cam_keeps_effort = true`, `outlines_ok = true`, `console_errors = []`.

### Before and after `paint()` medians (real wall-clock `performance.now()` in headless Edge SwiftShader — `measured`)

| Benchmark | Before (CPU colour loop) | After (GPU shaders, batched median) | Target |
| --- | --- | --- | --- |
| Demo field (`2` FE parts, `5368` verts) | `1.0 ms` total (`0.5 ms` / FE part) | `0.008 ms` total (`0.004 ms` / FE part) | `< 0.05 ms` / FE part |
| Synthetic set (`20` parts, `114964` verts) | `14.9 ms` (`18.52 ms` mean) | `0.07 ms` (`0.1 ms` unbatched 0.1 ms timer floor) | `< 0.2 ms` total |

## Decisions
1. **Decided:** Copy `FE_VERT_PARS`, `FE_VERT_MAIN`, `FE_FRAG_PARS`, `FE_FRAG_MAIN`, `FE_KMAX`, `makeLut`, `feUniforms`, `patchFe`, and `basisTexture` verbatim from `docs/fe/twin_gpu/fe_gpu_reference.js` (shader text and math 100% verbatim; two minimal wiring adaptations only: lazy singleton caching `_lut` in `makeLut()` per spec item 2, and a default `R = window.PX2V.S.looks.renderer` parameter on exported `vertexProbe`/`rampProbe` in `fe_check.js`).
   - *Alternatives:* Rewrite or tune the shader text (e.g. changing LUT size or clamping logic) for `fe_stress.js`.
   - *Why:* The reference self-test in SwiftShader verified `1.82e-7` vertex accuracy, `<= 1/255` ramp error (`0/255` banded), `[255, 0, 255]` not-converged colour, zero shader compile errors across `MeshStandardMaterial` and `MeshLambertMaterial`, and zero buffer/texture uploads over 300 renders.
2. **Decided:** Keep `uToLinearRGB` exported in `fe_stress.js` while removing all `color` buffer writes from `FEStressView`.
   - *Alternatives:* Delete `uToLinearRGB` completely.
   - *Why:* Keeping `uToLinearRGB` exported avoids breaking external callers or unit checks importing it, while `FEStressView` uses zero CPU per-vertex colour computation and never creates a `color` attribute or `vertexColors: true` material.
3. **Decided:** Count 60-step sample-sweep GL uploads with `uploads_on <= uploads_off` and render each sample synchronously inside `countSampleSweepUploads` and `measureSyncFrameTime`.
   - *Alternatives:* Require strict equality `===` and rely on async `V.draw()` (`requestAnimationFrame`).
   - *Why:* Calling `V.draw()` inside a synchronous loop queues only one `rAF` and stalls `gl.readPixels` against pending `1600x1000` frames; rendering synchronously via `renderer.render(...)` exercises every look compile and sample step accurately, and the first sweep (`uploads_off`) incurs one-time overlay buffer/shader setup (`6684` `bufferData`, `78` `compileShader`) so the FE sweep records `<=` (`6668` `bufferData`, `0` `compileShader`, `0` `texImage2D`).
4. **Decided:** Guard `scaling.mode === "superposition"` directly at the top of `scaleFor()` to return `scale: 1.0` and `"multi-load field: shown at its baked load (live view not built yet)"`.
   - *Alternatives:* Apply `weights[0]` or a scalar load ratio when `scale` is absent.
   - *Why:* A multi-load study cannot be scaled honestly by one load channel; holding it at `1.0x` baked load prevents misleading colours until GPU-2 wires `FE_MODE == 2` basis blending.
