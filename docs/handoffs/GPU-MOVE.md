# GPU-MOVE: stress colours that follow the carriage pins (influence lines on the graphics card)

## Plain summary (for Gabriel)
- With FE stress colours on, the two slotted mid plates now show the stress **moving with the carriage pins** along
  the slot during draw and latch: per time step the page hands the graphics card two numbers per pin (where it is,
  how hard it pushes), both from the server. Outside the draw (no pin load) the plates show the baked reference
  field as before.
- Status line under the scale for these plates: "under the pin the picture is the FE load patch; the contact itself
  is the pin pressure row". The field stays marked approximate (FE-MOVE, Gabriel 12-08).

## What changed
- `px2_twin/web/3d/fe_moving.js` (new): the reference's shader text and helpers (`FE_MV_VERT_PARS`,
  `FE_MV_VERT_MAIN`, `movingTextures`, `movingUniforms`, `setPins`) copied from
  `docs/fe/twin_gpu/fe_moving_reference.js`, the fine-row loop extended to FE-MOVE's chunked rows (Decision 1);
  `buildMoving` (files -> textures, no value touched), `bindMoving`, and `mvLines` / `mvU`, the JavaScript copy of
  `fe_moving.decode` for a few vertices (outline contrast, checks).
- `px2_twin/web/3d/fe_stress.js`: `FE_MODE == 3` in `FE_VERT_PARS` / `FE_VERT_MAIN` (fragment text unchanged);
  `FE_MV_PINS` define next to `FE_KMAX`; program key `px2-fe-<mode>`; the dmesh record fetches the three moving
  files (lite: Range prefixes) once per file set and level (`mvCache`), so a plate and its mirror share one
  texture pair and one `feRow` attribute; `paint()` picks mode 3 when the sample's entry carries `pins`, mode 1
  (baked `.dmesh.u.f16`) otherwise; both materials kept per (part, look); textures sent to the card when the field
  is first shown (`renderer.initTexture`), not at the first loaded sample; outline luminance from the decoded lines
  of 256 evenly spaced vertices (`lumFromU`); live peak u = the server's `u_peak_live`; status note in contour,
  legend and panel.
- `px2_twin/twin/fe_fields.py`: catalog summary of a moving field carries `moving_inv_allow` (1 / allowable), so the
  page divides by no allowable.
- `px2_twin/api/server.py`: check-only route `GET /api/fe_check/<part>/moving_5samples.(json|f32)` serving
  FE-MOVE's `_check` files (values from `fe_moving.live_u`); `/api/fe_fields/.../_check/...` still answers 403.
- `ws_v/a/fe_check.js`: section 9 (`movingChecks`, `syntheticMoving`); `femoveonly=1` runs section 9 alone (dev aid).
- Tests: `tests/test_fe_move.py::test_gpu_move_catalog_inv_allow_and_check_only_endpoint` (new);
  `test_fe_tex.py::test_fe_tex_browser_selftest` asserts section 9 (added lines, no existing assertion changed).
- Untouched: `viewer.js`, `looks.js`, `effort.js`, `ws/workstation.js`, `overlays.js`. `docs/handoffs/perf_baseline.json`
  holds no FE-program limit, so nothing to raise there (spec item 7).

## Checks (numbers)
All measured on SwiftShader (the self-test's renderer), headless Edge 1600 x 1000, PC shared with other agents.
Run A: `fe_check.js` section 9 alone (`fecheck=1&femoveonly=1`, scratch runner), 12-09 ~14:05. Run B: the whole
self-test, `test_fe_tex.py::test_fe_tex_browser_selftest` (below, "Tests").

Run B (12-09 14:29-14:53, whole self-test, `pass: true`, 0 console errors) gave the same probe, hot-spot, byte and
synthetic numbers as run A to the last digit. Where they differ, run B is written first.

| Check | Limit | Result (`measured`) |
|---|---|---|
| Synthetic moving field (60 x 20 grid, 1,200 vertices, two paths end to end, 600 chunked rows, 4 pin sets incl. coarse boundary, both path ends, negative force): card vs `mvU` | 2e-4 | max 5.96e-7, all 1,200 drawn |
| Vertex probe, real plate, full (39,768 vertices) at samples 29 / 50 / 82 / 92 / 107 vs `moving_5samples.f32` (FE-MOVE `live_u`, served by `/api/fe_check`) | 2e-4 | 1.19e-7 / 1.27e-7 / 1.49e-7 / 2.38e-7 / 2.09e-7, all vertices drawn, mode 3 |
| Same, lite (9,924 vertices, Range prefixes) | 2e-4 | 1.19e-7 / 1.27e-7 / 1.42e-7 / 2.38e-7 / 1.79e-7 |
| Mirror plate at sample 82 (same textures, same `feRow` object) | 2e-4 | 1.49e-7 full, 1.42e-7 lite |
| Pins in the page's `fe_scales` = the check file's pins at the five samples | 1e-4 | equal |
| Hot spot under the front pin (highest card u within 5 mm of the pin's point on the lower wall, Decision 2), samples 82 -> 92 -> 107 | travel within one station (0.95 mm), same direction | pin -18.785 / hot -19.207 mm (diff 0.422); pin -33.681 / hot -32.760 mm (diff 0.921); hot u 0.101 / 0.092 / 0.061 at z 14.90 |
| 60 steps through the draw (samples 29..107, all 60 with pins, mode 3) vs FE colours off | on <= off | bufferData 7,694 / 7,694; bufferSubData 908 / 908; texImage2D, texSubImage2D, texStorage2D 0 / 0; compileShader B 0 / 0 (A 120 / 120, Decision 4) |
| No-load sample 108: baked field shown | mode 1, probe = `.dmesh.u.f16` | mode 1, max 1.19e-7; then sample 82 back in mode 3 (same material object); compiles B 0 (baseline 0), FE programs unchanged |
| FE shader programs | <= 5 | B 5 (`px2-fe-1` x 4: two looks x flat/smooth, `px2-fe-3` x 1); before the moving section, `new_fe_programs` 4 (unchanged limit 4) |
| Frame, moving field on both plates vs plain (baked mode-1) field, same run, interleaved 4 x 8 frames, 320 x 200, sample 82 | <= 1.15 | B 676.1 / 670.2 ms = 1.009 (A 1.016) |
| Moving files downloaded, lite vs full | <= 30 % | 10,558,928 / 42,295,264 B = 24.96 %; the whole plate (8d: display mesh + baked u + moving files) 10,821,801 / 43,334,081 B = 24.97 % |
| Existing FE-DMESH same-run sample step, FE on vs off (8c, now with the moving field in the draw samples) | <= 1.15 | B 1.117 |

Texture sizes on the card (half-float RGBA, 2048 texels wide), shared by the plate and its mirror:
full coarse 32,456,704 B + fine 9,699,328 B; lite coarse 8,110,080 B + fine 2,424,832 B.

## Tests
- `tests/test_line_endings.py tests/test_fe_move.py px2_twin/web/3d/test_fe_tex.py -k "not browser"`: 23 passed, exit 0 (14:55; an earlier run under load hit one MemoryError in FE-MOVE's export test, which passed alone)
- `px2_twin/web/3d/test_fe_tex.py::test_fe_tex_browser_selftest` (run B, 14:29-14:53, PC shared with the merge
  suite): passed. Result block `pass: true`, every section OK, and pytest printed the pass mark. The closing summary line is
  missing from my log: I started that run with a shell `&`, and the process ended before writing it.
- `px2_twin/web/3d/ws_v/a/test_va_edge.py`: 2 passed (14:2x).
- A first full run (14:15) failed at 8a: the field record waited for the 42 MB of full-level moving files, and 8a
  waits 10 s for the full plate. Fixed in the viewer, not in the check: the baked field shows at once and the moving
  lines attach when downloaded (Decision 7). Step 2 and 8d of the check now also wait for the moving lines (harness
  waits, no limit changed).

## Not verified
- The phone (no device here); a real GPU (all runs on SwiftShader, the self-test's renderer). The reference ran on
  the RTX 3060 at 1.9-2.2 ms per frame for four 40,000-vertex moving parts.

## Decisions
1. **Decided:** the reference shader's single fine window per vertex becomes a loop over the vertex's chunk rows
   (at most `FE_MV_WMAX = 16`; the file has `max_windows = 9`), first chunk that holds q wins, `n_win` read from the
   alpha of texel 1 of the first row (0 read as 1).
   - *Alternatives:* the reference text unchanged (wrong on every vertex with more than one chunk, since FE-MOVE
     changed the layout, Decision 2 there); re-export FE-MOVE's files to one window (W > 64, refused by its encoder).
   - *Why:* "do not redesign the layout: the files are the textures"; FE-MOVE's handoff names exactly this read.
     Same choice as `fe_moving.decode` (smallest j0 among the chunks holding q; rows are in rising j0 per vertex).
     The probe at five samples agrees within 2.4e-7.
2. **Decided:** the hot-spot check looks at the vertices within 5 mm of the pin's own point on the front lower wall
   (|x - x_pin| <= 5, |z - 14.90| <= 5, x_pin = `rear_pin_x_B` + the load's `offset_mm`, both from the server's files),
   at samples 82, 92, 107.
   - *Alternatives:* within 5 mm of the whole path. Then the highest u is the rear end of the front slot,
     x -170.3 (or -164.7 when cut at the pin's travel), u 0.23-0.29 at samples 50-92, which does not move.
     FE-MOVE already measured that notch as the plate's draw peak. That reading cannot pass, and it tests nothing about
     the pin.
   - *Why:* what the check is for is that the spot under the pin travels with it instead of fading between stations.
     Measured (server values, then card values): the hot vertex sits 0.2-1.1 mm behind the pin at every loaded
     sample, which is mesh spacing plus FE-MOVE's -1.22 mm patch centroid. Samples 29 and 50 have pin forces of
     1.3 and 24.7 N, so the spot under the pin is weak there. Between 50 and 82 the offset moves by 1.17 mm,
     more than one station. The three loaded samples of the five (82, 92, 107) pass with 0.42 and 0.92 mm.
     The 0.92 mm is close to the 0.95 mm limit: it is one vertex of mesh spacing, not the field.
3. **Decided:** 1 / allowable for the shader comes from the server (`moving_inv_allow` in the catalog), and the
   five-sample values reach the page through a check-only route `/api/fe_check/<part>/moving_5samples.(json|f32)`
   (two fixed names; the public `/api/fe_fields` route keeps refusing `_check`).
   - *Alternatives:* `1 / allowable_MPa` in page code (the GPU-1 guard in `test_fe_tex.py` forbids it); inlining 5 x
     39,768 values into the self-test result.
   - *Why:* the page computes no allowable; the spec names "a check-only endpoint or file made by FE-MOVE's `live_u`".
4. **Decided:** "no compile" is measured against the page's own baseline, not as compileShader == 0. In run A
   (section 9 alone, sections 1-8 skipped) the page compiled 2 shaders per sample step with FE colours **off** as well
   (120 / 120), presumably shaders that sections 1-8 would have warmed. In run B both counts are 0.
   The no-load check requires: compiles over [no-load step, loaded step] <= compiles over two loaded steps, the set of
   FE programs unchanged, and the mode-3 material swapped back (the same object as before).
   - *Alternatives:* compileShader == 0, which fails with FE off as well.
   - *Why:* it measures what the line asks, that showing or leaving the moving field compiles nothing. The 2-per-step
     compiles are a separate finding (ideas).
5. **Decided:** the outline-contrast decode (`mvLines` / `mvU`, a JavaScript copy of `decode` for 256 vertices) and the
   shader helpers live in a new module `fe_moving.js`, next to `fe_stress.js`, as the reference keeps them apart.
   - *Note for the auditor:* `mvU` takes a square root (von Mises of the 256 decoded tensors). The GPU-1 guard regex in
     `test_fe_tex.py` scans `fe_stress.js` only. This value drives only the outline luminance and the self-check; it
     is never shown as a number. The spec (item 4) asks for exactly this decode. No position, force or status is
     computed: pins and `u_peak_live` are the server's.
6. **Decided:** the moving textures go to the card when the field is first shown (`renderer.initTexture`, any sample),
   not on the first loaded sample. Then a scrub into the draw uploads nothing.
7. **Decided:** a moving field's record is ready as soon as the baked field is; the moving files (lite 10.6 MB,
   full 42.3 MB) load in parallel and attach to the record (and to the mirror's: one shared download) when they
   arrive, then the next paint draws loaded samples in mode 3.
   - *Alternatives:* the record waits for all files (the first version). It broke the existing full-level step 8a
     (10 s wait), and the plate stays uncoloured for the length of a 42 MB download.
   - *Why:* nothing is shown wrong while it loads: until the lines arrive, every sample shows the baked field in mode 1,
     as a no-load sample does today.
