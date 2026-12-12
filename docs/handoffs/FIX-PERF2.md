# FIX-PERF2: main red on test_perf.py, cause and fix

## Cause (counted, not timed)
- Failing assertion, run alone on the branch base `c9107d8d` (= main `db12f023` + queue commit), twice:
  `desktop fe_stress: fe_uploads_per_step_vs_off[bufferSubData]=2.1 > 0` (budget `fe_uploads_per_step_vs_off` max 0,
  "static FE buffers/textures are uploaded once; sample steps write uniforms only"). Both runs: 2.1. It is a GL call
  counter, so PC load (FE-1212 solves) does not move it. Spec item 4 (timing under load) does not apply.
- Per-step bufferSubData: FE off (effort) 34.8, FE on 36.9. The +2.1 is **LIMB-ROOT-TWIN** (`fe_limb_root.js`): its
  root/tip patch mesh had its own position and normal buffers, re-uploaded at every sample step as the patches ride
  the bending limb (2.0 = position + normal), plus its `feU` repaint at each LIMB-ROOT state change along the
  timeline (brace -> full -> shot: 3 repaints in 30 steps = 0.1).
- PERF-FE3 (culling: a material side switch, no buffers) and CAD-SYNC2 (new mesh set, not the default; bolt hidden)
  add no per-step upload. LIMB-ROOT-TWIN's handoff says test_perf was not run.
- Other gates on the failing run were fine: ratio fe_on_vs_off 0.977, draw calls 514 (FE on) / 522 (orbit).

## Fix (`px2_twin/web/3d/fe_limb_root.js` only)
1. Each limb's root and tip patch vertices go in the **tail of that limb's own position and normal buffers**. The
   limb's deformation already uploads those at every step, so posing the patches adds no upload. The attributes keep
   `count` = the limb's vertices, so the limb's draw, `computeVertexNormals`, bounds, picking, FE field (vertex-count
   check) and `lb.P0` see only the limb. The patch mesh draws the tail through its index.
2. The patch normals (smooth looks) are computed over the patch triangles into the tail only (`_normals`), with the
   same area-weighted sum and normalisation as `BufferGeometry.computeVertexNormals`.
3. The colour of all 6 LIMB-ROOT states is laid out once, when the patches are built, in one interleaved buffer per
   limb (stride 6). A state change switches the `feU` attribute to that state's offset, which uploads nothing.
4. Consequence: the patches are one mesh per limb (4 draw calls instead of 1), because the limbs' buffers are separate.

## Numbers after the fix (simulated: SwiftShader, MSI, FE-1212 running at times)
| quantity | before | after | budget |
|---|---|---|---|
| fe_uploads_per_step_vs_off[bufferSubData], desktop | 2.1 | 0 | <= 0 |
| same, phone 375 | not reached | 0 | <= 0 |
| FE-on bufferSubData per step (effort 34.8) | 36.9 | 34.8 | |
| draw calls, desktop fe_stress scenario | 514 | **517** | <= 517 |
| draw calls, orbit / draw-call split main pass | 522 / 522 | 522 / 522 | <= 531 |
| ratio fe_on_vs_off (test_perf, same run) | 0.977 | 0.935 | <= 1.15 |

test_perf.py ran alone on the branch twice after the fix (runs 3 and 4): both passed. test_fe_tex's FE gate
`dmesh.sample_step_ratio` 0.949 (ok, <= 1.15; PERF-FE3 had 0.955 median on main).

**Watch:** the FE-on draw count is now exactly at its 517 budget (513 base + 4 patch draws). Anything that adds one
draw with the FE colours on will fail `draw_calls_playback_max`. Phone fe_stress: 513 draw calls.

## Same picture (how it was checked)
- The same vertices: each patch's CAD-pose points `P0` are copied into the tail and posed by the same
  `Animator.poseLimbPoints` call. Same triangles: the same `ix`, shifted by a constant offset. Same `feU` values: the
  same `_paint` loop, stored as float32 as before. Same material (`overlayMaterial`), polygon offset and `renderOrder -1`.
  The only change in drawing is that one draw call becomes four.
- By numbers: test_limb_root_twin's browser check (drawn peaks equal LIMB-ROOT's tables at every state, patch
  vertices on the posed limb at three samples, see Tests) and test_fe_tex's colour checks. No screenshot.

## Decisions
1. **Share the limb's buffers** rather than (a) pose the patches in the shader, which needs a new FE program (FE
   programs are at their budget of 4) and changes the picture, or (b) re-draw a subset of the limb's own triangles,
   which coarsens the colour to the limb mesh (a visible change). Sharing keeps every vertex and colour as before. It
   costs 3 draw calls and one overridden `count`.
2. **Precompute all 6 states** and switch by attribute offset, not a repaint per state change. Per-limb repaints would
   have turned the old 0.1 into up to 0.4 uploads per step.
3. Accepted that the FE-on draw count sits at its 517 budget. The budget was not changed (not authorised). Fewer
   draws would mean merging the four limbs' buffers into one, a larger change to the limb rig.

## For TWIN-GAB5 (repainting the patches every step as the limbs load)
- A repaint is one `bufferSubData` per limb per step (4 per step with the per-limb meshes) against a budget of 0
  extra uploads. It would fail `fe_uploads_per_step_vs_off`.
- Cheapest, if the per-step change is a load factor on a solved state: set the material's `uFeScale` per patch draw in
  `onBeforeRender` (the same hook pattern as PERF-FE3's cull). That is a uniform: no upload, no new program.
- If the shape blends between solved states: add the states to the interleaved buffer and pick them by offset (free).
  A true per-step blend of two states needs a shader change (a new program), or a small data texture updated per step
  (`texSubImage2D`, also counted by the same budget).

## Tests (branch, after the fix)
- `python -m pytest px2_twin/web/3d/test_perf.py -k harness` alone, twice: 1 passed, 1 passed.
- `python -m pytest tests/test_line_endings.py px2_twin/web/3d/test_perf.py -k "not harness"`: 8 passed.
- `python -m pytest px2_twin/web/3d/test_fe_tex.py`: all passed (16 non-browser + browser self-test; gate 0.949).
- `python -m pytest px2_twin/web/3d/test_limb_root_twin.py`: all passed (browser: peaks equal the tables; patch
  vertices at most 0.0382 mm from the posed limb mesh at samples 0, latched and shot).
