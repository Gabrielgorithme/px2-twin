# PERF-FE3: FE stress view headroom (session 1: diagnosis, handover)

**Verdict: not done yet. No view code changed.** This session located the FE-on extra cost behind the 1.15 gate
`dmesh.sample_ratio_ok` and built a 2-minute probe that reproduces the gate. It did not cut the cost, and it did not
run the ≥ 5 + 5 acceptance runs: each full `test_fe_tex -k browser` run takes ~5–6 min, so those runs alone fill a
session. No budget, threshold, gate, check or test was touched.

## What the gate measures (fe_check.js 8c)
60 interleaved steps (2 × 15 FE off, 2 × 15 FE on, 3 warm-up steps each). Each step is `setSample`, `syncOutlines`,
`renderer.render` and a 1-pixel `readPixels`, at 320 × 200 on SwiftShader (software). The gate is the median on / median off.
`fe_mesh` (the VIEW-MESH element overlay) is held off by the self-check (`V.overlays.holdOff("fe_mesh")`, line 973).

## Numbers (simulated: SwiftShader software WebGL on the MSI, 3 other agents running, load not isolated)
Probe `px2_twin/web/3d/checks/fe_step_probe/probe.py` in the gate's state (fe_mesh held off), main `0070b5f4`:

| quantity | FE off | FE on | ratio |
|---|---|---|---|
| step median, rep 1 / rep 2 (ms) | 697 / 700 | 758 / 786 | 1.088 / 1.123 |
| same, sample held fixed at 40 (ms) | 653 / 675 | 755 / 780 | 1.16 / 1.15 |
| step split, CPU `setSample` (ms/step) | 19.8 | 23.7 | +3.9 ms |
| step split, `render()` JS (ms/step) | 5.3 | 5.9 | +0.6 ms |
| step split, `readPixels` = GPU finish (ms/step) | 666 | 774 | **+108 ms** |
| draw calls | 507 | 507 | same |
| triangles | 290 765 | 349 465 | +20 % (display meshes) |

The gate's own record agrees: LIMB-ROOT-TWIN measured 675 / 791 ms. Decision 10 there reported seven runs at 1.105–1.153.

**Where the +108 ms is:** almost all of it is GPU (software rasteriser) work inside `readPixels`. It is not per-step
CPU work: `appearance.feStress` paint() costs 0.57 ms/step (perf hooks), and a fixed sample costs as much as a moving one.
44 parts draw with FE materials. 3 parts swap to display meshes at the lite level (SwiftShader auto):
`SliderBody_MidPlateV2#1` and its mirror (14 690 verts / 29 432 tris vs 3 018 twin verts) and `NutV2#1` (3 398 / 6 796 vs 1 273).

Single-render split experiments (`split_materials.js`, ms per render at 320 × 200, sample 40). Run-to-run noise is
about ±30 ms per value, so each delta below is at or under 2σ:

| variant (FE on unless stated) | run A | run B |
|---|---|---|
| FE off | 670 / 652 | 672 / 669 |
| FE on, as shown | 737 / 740 | 681 / 708 |
| FE parts with their look materials, display-mesh geometry kept | 685 | 684 |
| FE parts with 44 distinct clones of their look materials | 714 | 698 |
| one shared FE material for all non-flat FE parts | 760 | 731 |
| one shared FE material, LUT lookup removed (`feCol = vec3(vFeU)`) | — | 714 / 691 vs 739 / 692 with LUT |
| all FE parts hidden (on / off) | 378 / 376 | — / 356 |

Reading: the FE parts cost ~300 ms with look materials, and ~330–390 ms with FE materials plus display meshes. The extra
splits roughly as follows: display-mesh geometry ~15–25 ms, FE shader and per-part materials ~25–55 ms. Neither the LUT
nor the 44 distinct materials stands out above the noise.

**A trap that cost this session 20 min:** with the `fe_mesh` overlay not held off, FE on draws 40 extra `LineSegments`
(fe-mesh) and the step reads ~1 350 vs 700 ms (ratio 1.9). The self-check holds it off. Any probe must too
(`census.js` deliberately does not, to show it).

## Decisions
1. **Measure with a dedicated probe instead of full self-check runs.** Alternatives: 5 × 2 full `test_fe_tex` runs per
   variant at ~5–6 min each, or the existing perf hooks alone. The probe runs the same `measureSteps` code, in the same
   state (fe_mesh held off, auto detail, 320 × 200, interleaved off/on) in ~2 min. The perf hooks only see CPU, and
   the cost is GPU. The probe reproduced 1.088 / 1.123 against the gate's historical 1.105–1.153. Acceptance must
   still be read from the real gate.
2. **No code change this session.** Every lever measured so far moves the frame by less than the ±30 ms render noise.
   Shipping one unverified would risk the locked look (DESIGN_LOCK §1) for nothing provable. The levers were: one shared
   FE material, no LUT, and look materials on the display mesh.
3. **The display meshes stay at the lite level.** Coarsening them would change what the view shows (the FE values on
   the mid plates and nut), and the task forbids that.

## Next steps
Server: `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe -m uvicorn px2_twin.api.server:app --host 127.0.0.1 --port 18733`
from the worktree root; wait until `/api/twin/run_info?build=p2_pick` answers 200. Then
`python -u px2_twin/web/3d/checks/fe_step_probe/probe.py <worktree> http://127.0.0.1:18733 3 3` (3 browsers × 3 reps,
~6 min) for a baseline. Use `EXP=px2_twin/web/3d/checks/fe_step_probe/split_materials.js ... 1` for the render split.

Levers left to try, in order of expected gain against risk. Each one needs ≥ 3 probe runs, so the result clears the noise:
1. **Per-draw state on the 44 FE parts.** Today each part has its own FE material (key `node|look|mode|flat`) only to
   carry its own `uFeScale` and `outlineLum`. Instead, share one material per `look|mode|flat` and set `uFeScale` per
   mesh in `onBeforeRender`, with `material.uniformsNeedUpdate = true` (three r170). Three.js caches uniforms, so only
   that one float would be sent per draw. `outlineLum` would move to the part (`looks.syncOutlines` reads
   `material.userData.outlineLum`). Check: `programs_ok`, `no_upload_ok`, `vertex_probe*`, `outline_hist_ok`,
   `legend_true` diffs, `gpu3`.
2. **Sort FE draws together.** Three sorts opaque draws by program, then material id. Check whether the FE program's
   draws are split by the look materials' programs (`renderer.info.programs`, a gl.useProgram counter wrapped around
   one render).
3. **Vertex cost of the FE program.** Mode 1 only needs `feU`, `feFlag` and two varyings. Look for `#if` branches that
   compile in unused code. The realistic look uses MeshStandard plus envmap for the FE parts, as for the look materials.
4. If 1–3 together read ≤ 1.08 in the probe: run `test_fe_tex.py -k browser` 5 × on main (read `dmesh.sample_step_ratio`
   from the printed `va-fe-check`), then 5 × in a scratch worktree of main + `run2/LIMB-ROOT-TWIN` with the patch
   cherry-picked (≤ 1.10). Then run `test_perf.py` and the targeted tests.

If no lever clears the noise, the honest finding is this: the FE-on extra cost (~15 %) is mostly the software
rasteriser's work on 44 extra-shaded parts plus 3 denser display meshes. Below 1.08 then needs a view change (lite
display mesh, or cheaper realistic shading on FE parts) or a different gate design. Both are Gabriel's or the
coordinator's call: write a card.
