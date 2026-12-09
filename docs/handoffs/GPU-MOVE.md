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
NUMBERS

## Not verified
- The phone (no device here); a real GPU (all runs on SwiftShader, the self-test's renderer). The reference ran on
  the RTX 3060 at 1.9-2.2 ms per frame for four 40,000-vertex moving parts.

## Decisions
DECISIONS
