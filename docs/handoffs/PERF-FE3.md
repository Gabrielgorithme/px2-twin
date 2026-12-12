# PERF-FE3: FE stress view headroom (session 4: gate runs done on main and with LIMB-ROOT-TWIN's patches)

**Verdict: done. With back-face culling the 1.15 gate reads a median of 0.955 on main (5 runs, 0.921–0.977) and 0.960 with LIMB-ROOT-TWIN's patches (5 runs, 0.926–0.974). The targets were ≤ 1.08 and ≤ 1.10.** Every run passed the full self-check.
Gabriel picked back-face culling (option b) with a guard. The FE-coloured parts now skip their hidden back faces. That
is 43 of the 44 parts, every one whose mesh is closed. `LeftCam#1` has a real slit, up to about 0.19 mm wide, so it stays
double-sided. Numbers are simulated (SwiftShader software WebGL on the MSI) under load: 3 other agents, the orchestrator's
merge suite (browser shard from 10:08), and this session's own overlapping runs (main run 5 beside LIMB-ROOT-TWIN run 1,
`test_perf` beside LIMB-ROOT-TWIN runs 2–4). The gate interleaves FE off and FE on, so load raises both sides alike. No
budget, threshold, gate, check or test was changed. Culling switches off with one constant: `FE_CULL_BACK` in
`px2_twin/web/3d/fe_stress.js`. `test_perf.py` passed with the cull (5 of 5, harness included).

## What changed (session 3)
- `fe_stress.js`: `FE_CULL_BACK = true` and `FE_CULL_KEEP` (an empty deny-list), plus `feClosedInfo` / `feClosed`
  (cached per geometry). A part is culled when its drawn geometry is closed, as defined in Decision 7. Every FE material
  stays `DoubleSide`, so the shader programs are the same ones as before (three.js puts `side` in the program key). A
  culled part's material switches to `FrontSide` only around its own draw call (`onBeforeRender` →
  `object.onAfterRender`), and only once its program exists. three.js reads `side` for the cull state after it has
  picked the program. A front face shades the same in the DOUBLE_SIDED program (face direction +1).
- `checks/fe_step_probe/guard.js` + `guard_report.py`: the guard probe. `closure_tol.js`: closure at looser
  tolerances. Crops are in `docs/twin/PERF-FE3/`.

## Guard (Gabriel 12-12), numbers (simulated: SwiftShader, MSI, other agents running)
**(1) Closure of the 44 FE meshes as drawn** (the three display meshes on their lite level). Vertices are merged at
1e-6 of each part's size:
- 41 meshes: every edge is shared by exactly two triangles walking it in opposite directions, and the enclosed volume
  is positive (outward winding). None is mirrored. Vertex normals point inward on 0 triangles, except
  `MirrorLeftCam#1`, which has 1. Normals only affect lighting; culling uses winding.
- `MirrorLeftCam#1`: 325 unmatched edges, all of them zero-width T-junction cracks. Each lies along unmatched edges
  walked the other way, within 1e-4 of the part's size. Longest 0.057 mm. The mesh is closed.
- `Sear#1`: 132 edges carry 4 triangles (lumps touching along an edge), and the 24 duplicate triangles are balanced in
  direction. The mesh is closed.
- `LeftCam#1`: 34 unmatched edges. 4 are cracks, and 30 stay open until the collinearity tolerance reaches 3e-3 of
  62.45 mm. That is a real slit of about 0.06–0.19 mm (longest open edge 1.01 mm, 16.9 mm in all). **Stays
  double-sided.** The cause is not flipped winding, so the display data was not changed.
- **No part has flipped winding.** No display data was changed.

**(2) Pixels**, culled vs all double-sided. 800 × 500 px, 2 looks × samples 0 / 40 / 100 × 3 camera azimuths (0, 120 and
240° about the FE parts' centre), 18 views × 400 000 px. A changed pixel counts as "rim" when its 3 × 3 neighbourhood,
in an ID render of the FE parts, holds another part, an antialiased pixel, or a depth jump larger than 4 pixel
footprints (non-antialiased depth pass):
- changed: **18 383 px in all (0.26 % of the 7.2 M px examined)**, max channel difference 108 / 255. Rim: 18 261.
  Not classed as rim: **122 (0.7 % of the changes)**, max 32 there.
- The 122 are short runs of 1–3 px along part edges, where the step in depth is smaller than the 4-footprint threshold
  (for example `PlateArm_ M#1` at x 457–482 px, `PlateMidarmV2_M#1` x 492 px y 237–239 px, `LimbClamp#1`,
  `TopCylLimbRetainer#3`). None sits on a face away from an edge.
- Why no hole or inside can show: for a closed, outward-wound mesh, the first surface a ray from the camera meets is a
  front face. A back face can only reach a pixel through the antialiasing samples at a contour edge, where front faces
  turn into back faces. That includes the part's contours over itself, and the 122 are such contours. Hence the
  closure test is the gate for culling, and the pixel scan is the cross-check.
- Per part (px summed over the 18 views, max channel diff), largest first, from the session-3 guard run:
  `MirrorSliderBody_OutPlateV2#1` ~3 000 / 65, the four `25mm Limb` ~1 200–1 950 / 78–109, `RearLimbHolder#1/#2`
  ~1 550 / 62–82, `RiserRight#1` ~1 580 / 71, the mid plates ~1 500 / 76–79, … `NutV2#1` 46 / 52,
  `TriggerReleaseBlock#1` 42 / 35. The full table is printed by
  `python px2_twin/web/3d/checks/fe_step_probe/guard_report.py <guard log> <out dir>`. A boundary pixel is counted for
  each part next to it.
- Crops (32 × 32 px, shown ×4: before | after | diff ×4): `docs/twin/PERF-FE3/crop1..5_*.png`. Four of them are at the
  same spot (x 317, y 172 px, az 240°) in both looks and at several samples. The fifth is at x 471, y 99 px. Each diff
  is a scatter of single pixels along vertical part edges.

## Gate runs (test_fe_tex -k browser, the real 8c gate; simulated: SwiftShader on the MSI, CPU 70–100 % from 3 other agents and their servers)
| tree | run | result | off / on ms per step | ratio |
|---|---|---|---|---|
| main + PERF-FE3 | 1 | passed | 699.8 / 668.8 | **0.956** |
| main + PERF-FE3 (side-switch version, first try, superseded) | – | failed `programs_ok` | – | 0.976 |
| main + PERF-FE3 | 2 | passed | 701.2 / 684.9 | **0.977** |
| main + PERF-FE3 | 3 | passed | 694.6 / 663.0 | **0.955** |
| main + PERF-FE3 | 4 | passed | 682.4 / 628.8 | **0.921** |
| main + PERF-FE3 | 5 | passed | 686.4 / 647.8 | **0.944** |
| main + LIMB-ROOT-TWIN + PERF-FE3 | 1 | passed | 680 / 629.5 | **0.926** |
| main + LIMB-ROOT-TWIN + PERF-FE3 | 2 | passed | 656 / 629.5 | **0.960** |
| main + LIMB-ROOT-TWIN + PERF-FE3 | 3 | passed | 660.5 / 636 | **0.963** |
| main + LIMB-ROOT-TWIN + PERF-FE3 | 4 | passed | 662.5 / 632.1 | **0.954** |
| main + LIMB-ROOT-TWIN + PERF-FE3 | 5 | passed | 648.5 / 631.5 | **0.974** |
| **main + PERF-FE3: median of 5** | | | | **0.955** (spread 0.056) |
| **main + LIMB-ROOT-TWIN + PERF-FE3: median of 5** | | | | **0.960** (spread 0.048) |
LIMB-ROOT-TWIN tree: scratch worktree at `d8c6c9f2` (run2/LIMB-ROOT-TWIN with main merged) with this branch's `fe_stress.js` cull applied; its limb overlay material stays double-sided (feCull 0).
Before (session 1, same gate, no cull): 1.105–1.153 over seven LIMB-ROOT-TWIN runs, 1.088 / 1.123 from the probe on main.

## Session 2 findings (kept for the record) (simulated: SwiftShader software WebGL on the MSI; CPU at 100 % from other agents, load not isolated)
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

6. **Session 3: cull every closed FE part (43 of 44) and keep LeftCam#1 double-sided** (Gabriel's guard). The
   alternatives were the three display meshes only (smaller gain, and LIMB-ROOT-TWIN's margin was the reason for the
   task), or welding LeftCam's slit in the display data. The weld is a geometry change Gabriel did not authorise: he
   allowed fixing flipped winding only, and there is none.
7. **"Closed" means balanced directed edges, zero-width T-junction cracks allowed, positive volume.** The alternative
   was strict two-triangles-per-edge. Under it, MirrorLeftCam's 325 hairline T-junctions and Sear's 4-way edges would
   count as open, although neither leaves a gap anything could be seen through. The rule culling needs is "the mesh
   bounds a solid with outward winding", and balanced edges plus covered cracks are exactly that. A real slit
   (LeftCam) still fails.
8. **Cull via a per-draw side switch on DoubleSide materials, not `side: FrontSide`.** The first version used FrontSide
   materials. It cleared the gate (0.976) but failed the self-check's `programs_ok` and `moving.programs_ok`, because
   LeftCam's double-sided program sat beside the front-sided ones (side is part of three.js's program key). Changing the
   check is forbidden. The switch keeps exactly the old programs and shading. It relies on two facts about the vendored
   three.js: `side` is not in its needs-program-change test, and the cull state is set after the program is picked.
   Both were read in `vendor/three/three.module.min.js`. A three.js upgrade must re-check them (guard.js's `progs` and
   `sidesAfter` columns do).
9. **The pixel guard uses a depth-jump rim test and reports what it cannot class, rather than dropping parts over it.**
   The 1-px ID test alone called 791 px "interior". They were the parts' contours over themselves, where the same ID
   sits on both sides of the edge. The depth test brings that to 122, all on edges. The closure argument above is the
   proof. Dropping the parts with those pixels (risers, plates, clamps) would put back mixed programs and most of the
   cost for no visible gain.

10. **Session 4: warm the LIMB-ROOT-TWIN tree by copying main's `p2_pick` cache file, after checking its key.** The
   alternative was waiting for a cold build: it had already gone past the harness's 600 s twice. `cache_key("p2_pick")`
   computed in that tree is `40bbba49f63b4a54c8210548`, the same as a file in this worktree's cache (same definition, code
   fingerprint and data), so the copied file is exactly what the build would write. `p2_sized` (`607e79a7…`) had
   finished there by itself.
11. **Session 4: run the two trees' gate runs side by side, and `test_perf` beside them.** The alternative was strictly
   one browser at a time, which does not fit the budget (10–17 min per run under load). The gate interleaves FE off and
   FE on within each run, so shared load scales both sides. The overlapping runs (0.921–0.963) sit in the same band as
   the session-3 runs taken alone (0.955–0.977).

## Next steps
None for PERF-FE3. For whoever merges LIMB-ROOT-TWIN after this branch: `_newMat` gains a `cull` argument, so LIMB-ROOT-TWIN's
`_newMat` call for the limb overlay keeps the default `cull = 0`. The scratch worktree `C:/PX2work/wt2/scr_perffe3_lrt` shows
the merged form (uncommitted diff in `px2_twin/web/3d/fe_stress.js`).
