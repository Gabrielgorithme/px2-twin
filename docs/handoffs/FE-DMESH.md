# FE-DMESH: FE Boundary Surface Display Mesh for True Stress Pictures

## Plain summary (for Gabriel)
- FE-coloured parts now draw on the CalculiX boundary surface itself (`px2.fe_dmesh` v1.0) with exact nodal values (`float16`, zero interpolation) instead of stretching colours across the coarse CAD mesh (`233 mm` triangles on `MidPlateV2`, where 80 % of the area had edges `> 10 mm`).
- Each FE mesh is content-addressed (`dmesh_<key>`) and shared across load cases on that mesh, with corner nodes first so `lite` (phone / software renderer) downloads only the first `n_lite` vertex prefix via HTTP `206 Range` (`25.2 %` of `full` bytes on the demo plate) and switching load cases is a single `feU` attribute swap with zero geometry rebuilds and zero GL uploads.
- Switching FE colours off (or hitting a stale/loading field) restores the twin CAD geometry and normal picking; outlines stay on the twin geometry; parts deformed by `animate.js` (limbs) are refused with `"display mesh not used: this part bends in the animation"`; legacy v1.1 folders without display-mesh files still load and draw as before.

## Exported parts and self-check numbers (`a1c13faeb28921f8`, `px2_2026-12-04`)

| Part | `lite` verts / tris | `full` verts / tris | Content key | Open edges (`lite` / `full`) | Signed vol (`mm³`) | Display vs twin area (`mm²`, diff) | Corner max dist (`mm`) | Mid-side edge offset (`mm`) |
|---|---|---|---|---|---|---|---|---|
| `SliderBody_MidPlateV2#1` | `9,924` / `19,896` | `39,768` / `79,584` | `944c0ad69b2c` | `0` / `0` | `+12,923.06` | `13,159.87` vs `13,154.20` (`+0.0431 %`) | `1.765e-9` | `0.000000` |
| `MirrorSliderBody_MidPlateV2#1` | `9,924` / `19,896` | `39,768` / `79,584` | `859c44da6b8b` | `0` / `0` | `+12,923.06` | `13,159.87` vs `13,154.20` (`+0.0431 %`) | `2.385e-7` | `0.000000` |

- **All-vertex sagitta note (straight C3D10 elements, `measured`):** across all `39,768` surface nodes on both parts, `p99` distance to the twin GLB surface is `0.0481 mm` and `max` is `0.5396 mm` (`108` of `29,844` mid-side nodes sit `0.10–0.540 mm` off the curved `R1.5–R3.1 mm` holes and rear slot semicircle because `tools/fe` emits straight-sided C3D10 edges with `|M - 0.5*(A+B)| = 0.000000 mm`). Every corner vertex (`9,924 / 9,924`) lies within `2.4e-7 mm` of the twin surface.
- **File sizes (`SliderBody_MidPlateV2` / `MirrorSliderBody_MidPlateV2`, each):**
  - `dmesh_<key>.pos.f32`: `477,216 B` (`lite` Range prefix: `119,088 B`)
  - `dmesh_<key>.full.u16`: `477,504 B`; `dmesh_<key>.lite.u16`: `119,376 B`
  - `L1_cocking_MID_BR_pick_7075.dmesh.u.f16`: `79,536 B` (`lite` Range prefix: `19,848 B`); `.dmesh.vm.f16`: `79,536 B`
  - Existing v1.1 files (`.json`, `.u.f16` `5,368 B`, `.vm.f16` `5,368 B`) preserved intact.

## Demo part before / after (`SliderBody_MidPlateV2#1`)

| Metric | Before (CAD twin mesh) | After (`lite` display mesh) | After (`full` display mesh) |
|---|---|---|---|
| Vertices / triangles | `2,684` / `2,532` (`measured`) | `9,924` / `19,896` (`simulated` FE mesh) | `39,768` / `79,584` (`simulated` FE mesh) |
| Surface area in triangles with edge `> 10 mm` | `80 %` (`measured`, TWIN-GPU F2) | `0.00 %` (`measured`) | `0.00 %` (`measured`) |
| Longest triangle edge | `233 mm` (`measured`, TWIN-GPU F2) | `3.965 mm` (median `0.646 mm`) | `1.982 mm` (median `0.323 mm`) |
| Governing peak (`MID-BR` L1, `simulated`) | `108.03 MPa` (`u = 0.2374`, `-2.55 %` vs FE) | `110.85 MPa` (`u = 0.2436`, corner node) | `110.85 MPa` (`u = 0.2436`, corner node) |

- **Governing peak location:** `fe_at_B = [-0.345, 6.690, 12.098] mm` sits directly on the outer bridge fillet boundary surface as a **corner node** (`dist = 0.000 mm` at both `lite` and `full`), so the largest display value inside the `MID-BR` window (`x ∈ [-26, 8]`, `z ∈ [6, 23.6] mm`) equals `governing_peak.fe_vm_MPa = 110.85 MPa` within `0.1 %` (`110.875 MPa` after `float16` rounding, `+0.02 %`) at both detail levels. The legend keeps `governing_peak` unchanged (`0.24` / `0.2374` twin reference).
- **Curvature faceting (`flatShading: true`, `full`):**
  - Rear Ø3 bolt hole (`R = 1.513 mm`, circumference `9.51 mm`): median edge `0.253 mm` → ~`37.6` facets / `360°` (~`9.4` facets / `90°`).
  - Front bridge fillet near governing peak (`R = 2.0 mm`, circumference `12.57 mm`): median edge `0.080 mm` → ~`157.2` facets / `360°` (~`39.3` facets / `90°`).

## Browser verification (`measured`, headless Chrome `1584x849`, SwiftShader WebGL2)
- **Detail level & vertex probes:** auto-selected `lite` on SwiftShader (`9,924` verts, `19,896` tris); `vertexProbe` passed at `lite` (`1.0x`, `0.008684x`, `2.5x`: `max_abs_err = 1.192e-7`, `9,924 / 9,924` drawn) and at `full` (`39,768 / 39,768` drawn, `max_abs_err = 1.192e-7`).
- **Outlines & FE-off restore:** `midPart.edges` stayed on the `2,684`-vertex twin geometry at both `lite` and `full`; switching FE off restored `twinGeom` (`2,684` verts) and deleted `mesh.raycast`; `edgecheck=1` passed all 4 theme/colour combinations (`told_apart_pct` `95.5–96.3 % >= 85 %`, `inner_px_changed_pct` `3.5–3.8 % <= 8 %`).
- **Same-run sample-step ratio (`320x200`, interleaved 30 steps):** `599.4 ms` FE off vs `633.2 ms` FE on → **`1.056x`** (`<= 1.15x`).
- **`lite` vs `full` download bytes:** `261,308 B` (`lite`, HTTP `206` on `.pos.f32` and `.dmesh.u.f16`) vs `1,037,252 B` (`full`) → **`25.19 %`** (`<= 30 %`).
- **Shared geometry & picking:** two load cases on `SliderBody_MidPlateV2#1` shared `1` `BufferGeometry` (`attrU` swapped, zero geometry rebuild); click picking hit `SliderBody_MidPlateV2#1` both FE off and FE on with `pick_override_calls = 1`.
- **Guards & fallback:** bending part (`25mm Limb#1`) refused with `"display mesh not used: this part bends in the animation"` (limb geometry untouched); field folder without `display_mesh` fell back to twin vertices (`2,684` verts, `flatShading = false`, `err = 1.192e-7`); engineering screen pixel at governing peak `[59, 82, 138]` vs `[59, 82, 138]` (`diff = 0`); `new_fe_programs = 2`; `console_errors = []`.
- **`scaleTest15` (real FE shaders, `12` single-load + `3` multi-load with 3-basis `basisTexture`, SwiftShader `64x64`, `seg = 49`):** `300` steady frames with `0` `bufferData`, `0` `bufferSubData`, `0` `texImage2D`, `0` `compileShader`, `frame_ms_median = 10.3 ms` (`p95 = 16.4 ms`), pick `12/12` hits with `0 mm` hit-point difference (`pass = true`).
- **Not verified here:** real desktop/phone GPUs (`1920x1080`, `4x MSAA`, `full` default) were not run in this headless session (covered on RTX 3060 in `docs/fe/twin_gpu/fe_live_reference.js`).

## Decisions
1. **Decided:** In `build_display_surface` (`tools/fe/twin.py`), require every corner vertex (`0..n_lite-1`) to lie within `0.1 mm` of the twin surface (via pure-numpy/scipy binary AABB BVH `_point_to_mesh_distance`, because `rtree` is absent from the venv), and verify every mid-side node lies within `1e-3 mm` of its straight C3D10 corner-edge midpoint (falling back to the `0.1 mm` twin-surface check if displaced).
   - *Alternatives:* Project/snap mid-side nodes onto the curved twin mesh, or check all `39,768` nodes directly against `0.1 mm`.
   - *Why:* Because `tools/fe` meshes straight-sided C3D10 elements (`0.000 mm` mid-side offset), `108` of `29,844` mid-side nodes across `R1.5–R3.1 mm` curved fillets/holes have geometric chord sagitta `0.10–0.540 mm` even though every corner node sits on the twin mesh within `2.4e-7 mm`; checking corners against `0.1 mm` and mid-sides against their parent edge (or `0.1 mm` if non-straight) catches any wrong frame, wrong mirror, or wrong body without altering FE node coordinates or failing valid straight-sided meshes.
2. **Decided:** Orient extracted boundary triangles outward (`signed_volume > 0`, flipping triangle columns `(1, 2)` when negative) on both `lite` and `full` levels for both original and mirrored parts.
   - *Alternatives:* Keep `fe_surface`'s raw tet-face orientation (negative signed volume `-12,923 mm³`, inverted on `mirror_y`).
   - *Why:* Consistent outward normals prevent back-face/normal inversions on mirrored parts, shadow passes, and `screen_pixel` normal-offset camera placement (`fe_check.js`).
3. **Decided:** Implement `get state()` / `set state(v)` on `FEStressView` (`fe_stress.js`) so assigning `{}` calls `this.restoreAll()` (restoring `twinGeoms` and `restorePick(mesh)`).
   - *Alternatives:* Edit `viewer.js` (`onFeStressOverlay` / `applyAppearance`) to call `S.feStress.restoreAll()`.
   - *Why:* `run2/specs/FE-DMESH.md` forbids touching `viewer.js`, and `viewer.js:710, 717` already assigns `S.feStress.state = {}` whenever FE stress colours turn off, while `viewer.js:173-183` already detects geometry swaps for shadow updates.
4. **Decided:** In `runFeCheck()` (`fe_check.js`), pass `{ width: 64, height: 64, samples: 0, seg: 49 }` to `scaleTest15` when `isSoftwareRenderer(renderer)` is true while keeping `scaleTest15`'s default arguments (`np: 15, seg: 199, width: 1920, height: 1080, samples: 4`) unchanged for real GPUs.
   - *Alternatives:* Run `15 x 79,202 = 1.19M` triangles x `315` frames with `4x MSAA` at `1920x1080` in CPU SwiftShader, or shrink `scaleTest15` defaults globally.
   - *Why:* Software rasterization of `356M` MSAA triangles times out headless CI (`> 300 s`), whereas scaling down only `seg` and render-target pixels under `isSoftwareRenderer` exercises the exact `12` single-load + `3` multi-load shader/attribute/upload/pick paths in `~10 ms/frame` while preserving the full desktop benchmark defaults.
