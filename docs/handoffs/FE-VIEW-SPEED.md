# FE-VIEW-SPEED: FE stress colours cost about 7 % per step again instead of 16 %, same picture

## Result (session 1, 2026-12-31)
Status: ready.
`dmesh.sample_step_ratio` (limit 1.15, unchanged, measured by the unchanged test), measured: **1.061, 0.958, 1.077, 1.065, 1.071 on the
new code, median 1.065**; old code in the same alternating series 1.157, 1.121, 1.157, 1.189 (and 1.157 before it), median 1.157.

**Three causes, not one:**
1. The jump to 2.343 on 14 December was one line of TWIN-CLEAN-UI: `setMesh` in `ws_v/a/va_look.js` passed the mesh state on at every start-up
   step, which ended the self-check's hold on the FE mesh lines, so they were drawn while the colours were timed. That line repaired on the merge
   commit: 2.343 -> **0.937**. Main has had this repair since 92d2bc5e2 (TWIN-FE-TIME); it was not PERF-FLAKE's shader fix that brought 2.3 down.
2. FE-MOVE3 (`64282b8a5`, 14 December 14:22), which the spec had ruled out, gave the two outer plates FE meshes of 32 158 triangles each:
   0.986 before it, 1.061 with it (one reading each, line 1 repaired in both). Readings of one version spread by up to 0.12, so
   it is a contributing cost, but its size (about 0.075) is only a rough figure.
3. TWIN-SPEED (`a6b4ad552`), `const idxArr = tipsify(fileIdx, nVerts);` in `fe_stress.js`: the neighbour-by-neighbour triangle order meant to
   save time costs time on this PC's software renderer: old main 1.157 with it, 1.073 and 1.066 without.

**Fix** (`tri_order.js` `sortFaces` / `spreadBlocks` / `faceRange`, `fe_stress.js` `feSkipFace`): the flat plate face that points away from the
camera is not sent, and the triangles are drawn in blocks of 128 spread over the face. Same triangles, 0 pixels different in 8 views.

**Why the median is 1.065 and not 1.05:** after the fix the five FE meshes still send about 92 000 triangles, and that detail is the stress picture itself.
Going lower needs coarser meshes, which changes the picture. TWIN-CLEAN-UI's code is untouched; its tests pass.

## Numbers
All measured on this PC (headless Edge, SwiftShader software renderer) unless said otherwise.

| Quantity | Value | Limit / target | Label | Source |
|---|---|---|---|---|
| `sample_step_ratio`, new code, 5 readings | 0.958 to 1.077, median 1.065 | 1.15 (target median 1.05) | measured | `readings.txt` |
| same, old code, 5 readings | 1.121 to 1.189, median 1.157 | 1.15 | measured | same |
| TWIN-CLEAN-UI merge, `setMesh` line as merged / repaired | 2.343 / 0.937 | - | measured (first: 31 December, from the spec) | same |
| Without / with FE-MOVE3 | 0.986 / 1.061 | - | measured, one reading each | same |
| Old main with / without the `tipsify` line | 1.157 / 1.073, 1.066 | - | measured | same |
| Pixels different, old code against new, 1576 x 908, 8 views (default; FE stress on; moving frame between two samples; FE without mesh lines; left, right, back-left-low, top) | 0 in all 8 | 0 | measured | `shots.py` |
| Triangles facing the camera but left out, 60 random cameras on each of the 5 meshes | 0 | 0 | measured | `checks/fe_step_probe/face_skip.js` |
| Triangles and winding against the mesh files | the same, 5 of 5 | same | measured | same |
| Triangles in the last of the 8 views (top, FE stress on) | 431 005 -> 392 871 | - | measured | `shots.py` |
| The five display meshes alone, per draw: old order / hidden face left out / spread blocks as well | 37 / 32 / 24 ms | - | measured, one page load | `blocks.js`; order costs: `face_order_cost.js` |
| Vertex shadings per triangle (24-entry cache) | 0.68 in the first two, 0.74 with blocks | 3 = no reuse | computed | same |

Work files (not in the repo): `C:/PX2work/scratch/FE-VIEW-SPEED/` (`readings.txt`, one log per reading, `shot_*.png`).

### Every reading of the test's own number, in time order
| Time | Version | Step, colours off / on (ms) | Ratio |
|---|---|---|---|
| 20:33 | old code | 139.9 / 161.8 | 1.157 |
| 20:42 | `a248a299d`, `setMesh` line repaired | 153.5 / 143.8 | 0.937 |
| 21:01 | new code, trial copy before the commit | 168.7 / 174.2 | 1.033 |
| 21:05 | **new code** | 148 / 157.1 | 1.061 |
| 21:08 | old code | 145.4 / 168.2 | 1.157 |
| 21:10 | **new code** | 160.8 / 154.1 | 0.958 |
| 21:13 | old code | 158.6 / 177.8 | 1.121 |
| 21:15 | **new code** | 147.3 / 158.7 | 1.077 |
| 21:18 | old code | 143 / 165.4 | 1.157 |
| 21:20 | **new code** | 144.4 / 153.8 | 1.065 |
| 21:23 | old code | 142.9 / 169.9 | 1.189 |
| 21:25 | **new code** | 144.5 / 154.7 | 1.071 |
| 21:27 | `f161b9f6c`, line repaired | 145.2 / 143.1 | 0.986 |
| 21:33 | `64282b8a5`, line repaired | 140.6 / 149.2 | 1.061 |
| 21:35 | old code without `tipsify` | 144.1 / 154.6 | 1.073 |
| 21:38 | old code without `tipsify` | 143.2 / 152.7 | 1.066 |

After the last new-code reading only a two-line comment in `fe_stress.js` changed.

## Decisions
- 2026-12-31 Decided: the cause was traced by repairing the mesh-hold line on the merge commit instead of undoing the merge's files one by one; why: one reading settled it (2.343 -> 0.937).
- 2026-12-31 Decided: leave out hidden faces by the draw range (one draw call, no upload); alternatives: a coarser mesh or no FE mesh on the outer plates (both change the picture).
- 2026-12-31 Decided: spread the triangles in blocks of 128 rather than singly; why: about as fast here, and vertex reuse on a real graphics card is kept (0.74 against 3.0).
- 2026-12-31 Decided: only the FE display meshes, only when their back faces are already skipped and the camera is a perspective one; every other part is drawn as before.

## Limits of this result
- The block order is timed on the software renderer the test uses. A real graphics card was not timed; there the certain gain is only the triangles not sent.
- The PC was running other tasks during all readings (CPU 24 to 90 % just before a reading).
