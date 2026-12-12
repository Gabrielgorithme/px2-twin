# PERF-FE3: FE stress view headroom (sessions 1–2: needs Gabriel's call)

**Verdict: not done, and it cannot be done without a small change to the picture. Gabriel's call.** Almost all of
the FE-on extra cost behind the 1.15 gate `dmesh.sample_ratio_ok` is the extra triangles of the three FE display
meshes (the fine meshes that show the stress on the two slider mid plates and the nut). Every lever that leaves the
picture pixel-identical moves the step by less than the noise. The one lever that clears the target is skipping the
hidden back faces of the display meshes (or of all FE parts), and that changes a thin rim of pixels at those parts'
edges. DESIGN_LOCK §1 says speed work must leave the picture unchanged, so this goes to Gabriel. No view code is
changed on this branch (the session-2 draw-order trial was reverted: no gain). No budget, threshold, gate, check or
test was touched. The ≥ 5 + 5 acceptance runs were not made: no lossless candidate was worth them.

## Session 2 findings (simulated: SwiftShader software WebGL on the MSI; CPU at 100 % from other agents, load not isolated)
All with `px2_twin/web/3d/checks/fe_step_probe/probe.py` (gate state: `fe_mesh` held off, auto detail, sample 40 for
the single-render splits). Medians of 11 renders per value; run-to-run noise about ±20 ms.

**1. The cost is per triangle, not per pixel** (`resolution.js`, ms per render, FE off / FE on):

| size | rep 1 | rep 2 |
|---|---|---|
| 80 × 50 (4 000 px) | 724 / 824 | 707 / 818 |
| 320 × 200 (gate) | 685 / 719 | 676 / 720 |
| 960 × 600 | 926 / 992 | 892 / 1002 |

A 16× smaller frame costs the same: the software rasteriser is bound by vertex and triangle work.

**2. The extra is the display-mesh geometry, not the FE shader** (`split_geometry.js`, 80 × 50, 3 reps, ms):

| state | rep 1 | rep 2 | rep 3 |
|---|---|---|---|
| FE off | 709 | 713 | 735 |
| FE on, as shipped | 811 | 825 | 829 |
| FE parts with their look materials (display meshes kept) | 807 | 810 | 803 |
| look materials and twin geometry (no display meshes) | 720 | 731 | 712 |

FE shader and per-part materials: ~10 ms. Display meshes (+58 700 triangles, +20 %): ~87 ms. This supersedes session
1's split (render-only at 320 × 200 with ±30 ms noise), which put the display meshes at ~15–25 ms.

**3. Draw order does not help** (opaque sort drawing the FE parts front to back; probe, 1 browser × 3 reps each):
default 1.114 / 1.129 / 1.126, sorted 1.112 / 1.136 / 1.137. Reverted (it also moved ~60 tie pixels at coplanar
contacts in the engineering look).

**4. Back-face culling is the only lever that clears the target** (`cull_sides.js`, 320 × 200, render only, 3 reps,
ms; pixel diff at 800 × 500, FE on, samples 0 / 40 / 100, both looks; program count unchanged because the FE materials
switch together):

| variant | FE off | FE on | ratio | pixels changed (of 400 000) | max channel diff |
|---|---|---|---|---|---|
| as shipped (all double-sided) | 671 / 687 / 693 | 751 / 751 / 772 | 1.12 / 1.09 / 1.11 | 0 | 0 |
| 3 display meshes front faces only | same | 707 / 722 / 745 | 1.05 / 1.05 / 1.08 | 167–203 (0.05 %) | 36–46 / 255 |
| all 44 FE parts front faces only | same | 615 / 620 / 629 | 0.92 / 0.90 / 0.91 | 1 103–1 376 (0.3 %) | 57–87 / 255 |

The changed pixels sit on the parts' outer rims (silhouettes and contacts), spread over almost every part (per-part
scan: `MirrorSliderBody_OutPlateV2#1` worst at 248 px), not on a few broken meshes: the double-sided material paints
grazing back faces into the edge's antialiasing samples. It is not a fix of something wrong, so it is a look change.
These are render-only ratios; the gate adds ~25 ms of CPU per step to both sides, which pulls its ratio slightly
toward 1. The real gate was not run on any variant.

## Session 1 record

### What the gate measures (fe_check.js 8c)
60 interleaved steps (2 × 15 FE off, 2 × 15 FE on, 3 warm-up steps each). Each step is `setSample`, `syncOutlines`,
`renderer.render` and a 1-pixel `readPixels`, at 320 × 200 on SwiftShader (software). The gate is the median on / median off.
`fe_mesh` (the VIEW-MESH element overlay) is held off by the self-check (`V.overlays.holdOff("fe_mesh")`, line 973).

### Numbers (simulated: SwiftShader software WebGL on the MSI, 3 other agents running, load not isolated)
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
4. **Session 2: stop for Gabriel instead of shipping culling.** Alternatives: ship back-face culling on the display
   meshes or on all FE parts (meets ≤ 1.08 in the render split, but changes 0.05–0.3 % of pixels at part rims);
   ship it as an off-by-default option (DESIGN_LOCK §1's route for look changes, but the gate runs the default, so it
   gains nothing); keep looking for a lossless lever. Why: §1 says speed work must leave the picture unchanged and the
   acceptance says "unchanged by numbers"; finding 2 shows the cost is the display meshes' triangles, put there by an
   earlier decision to show the stress finely, and no lossless lever is left that could cut ~45 ms of triangle work
   (the whole FE shader is ~10 ms, draw order 0).
5. **Draw-order patch reverted.** It showed no gain (finding 3) and moved a few tie pixels; code that does nothing
   would disturb what is done for no benefit.

## Next steps
Waiting on Gabriel's card (result block). If he picks culling:
- In `px2_twin/web/3d/fe_stress.js`, FE material creation (`side: THREE.DoubleSide`): `THREE.FrontSide` for the
  `flat` (display-mesh) materials only, or for all FE materials (his option). On `run2/LIMB-ROOT-TWIN` the creation is
  in `_newMat`; keep its limb overlay material (polygon offset) as measured before changing it.
- Then 5 × `python -m pytest px2_twin/web/3d/test_fe_tex.py -k browser -s` with the venv interpreter on this branch
  (≤ 1.08, read `dmesh.sample_step_ratio`) and 5 × in the scratch worktree `C:/PX2work/wt2/scr_perffe3_lrt`
  (detached: `run2/LIMB-ROOT-TWIN` + main merged + the session-1 commit; re-apply the side change there; ≤ 1.10).
  Then `test_perf.py` and `tests/test_line_endings.py`.
- Server: `python -m uvicorn px2_twin.api.server:app --host 127.0.0.1 --port 18733` from the worktree root, started
  with a background timeout of 1 h or more (the 10-min default killed it once and made probe pages fail). Probe:
  `EXP=px2_twin/web/3d/checks/fe_step_probe/cull_sides.js python -u px2_twin/web/3d/checks/fe_step_probe/probe.py . http://127.0.0.1:18733 1`
  (~3 min); `PRE=<file.js>` injects code before the gate-state probe.
If Gabriel or the coordinator prefers a gate change instead, the numbers above are the basis.

## Tests (session 2)
`python -m pytest tests/test_line_endings.py px2_twin/web/3d/test_fe_tex.py px2_twin/web/3d/test_perf.py -k "not browser"`:
24 passed, 1 failed. The failure is `test_perf.py::test_perf_harness_desktop_and_phone`:
`desktop fe_stress: compile_shader_after_warmup=0.067 > 0`. This branch changes no view code (`git diff main..HEAD`
touches only `checks/fe_step_probe/` and this file), so the failure belongs to main, run with the CPU at 100 %. It was
not investigated (out of scope). The `-k browser` self-checks were not run: no view code changed.
