# TOY-OUTLINE: the part outlines in 11 draws instead of 219

## In plain words
- **208 fewer draws per frame**, on the desktop and the phone size, in every `test_perf.py` scenario (playback 513 -> 305,
  FE stress 517 -> 309, orbit 522 -> 314). Counted (simulated: SwiftShader, same page, same session).
- **Milliseconds on the real graphics card:** the time the browser spends handing the frame to the graphics card
  (`draw.render`) falls by **about 1 ms** (0.8-1.2 ms, mean of two before/after pairs, measured, RTX 3060 Laptop); the
  whole frame (about 47 ms median) does not change measurably, because the PC was not quiet (CPU 64-100 %, other
  agents) and the frame was held by script time (about 30-35 ms). **PERF-5's estimate of 5-6 ms is corrected to about
  1 ms:** submitting a line draw costs about 5 microseconds, not the 25 a linear share of `draw.render` gave.
- **The picture is the same** within the tolerance fixed in the spec: in the 6 views the worst one has 0.020 % of
  its pixels differing by more than 3/255 (the limit is 0.05 %). The few pixels that differ are where two lines of
  different colour cross and are now blended in a different order. Hidden parts, the trigger cut-away, the part
  tree's check boxes, a selected part, `?outlines=0` and the More > Outlines switch give the same picture on both
  paths.
- **Nothing is uploaded for it** per frame, nor when the effort colours flip or parts are hidden and shown: 0 buffer
  or texture uploads and 0 shader compiles (counted), while 90 outlines changed between their dark and light colour.
- **One deviation from the spec's letter, chosen to meet its number (Decision 1):** only 118 of the 232 parts never
  move, which saves 117 draws, short of the floor of 150. So the parts of each moving rigid body (lever, midarm,
  carriage, sear, trigger, the two limb-tip clamps, the three cushion sets) also share one draw per body, drawn with
  the body's own matrix: every moving part's outline still moves exactly with it. `?outlines=static` gives the spec's
  literal variant (static parts only, 117 fewer draws); `?outlines=parts` gives the old one-draw-per-part path.

## What changed
- `px2_twin/web/3d/outline_merge.js` (new): which parts are static, computed from the payload (the same branches as
  `Animator.update` evaluated at every sample: rigid pose, ride_with, display driver, display rule; identity within
  1e-9); the moving rigid bodies of two parts or more; the merged geometry (only the vertices the edges use, copied
  from the part's own buffer, one `Uint16` part index per vertex); the merged material (the existing
  `LineBasicMaterial` shader with the same 0.1 % pull, colour and opacity from a per-part state in a uniform array:
  0 hidden, 1 on-dark, 2 on-light; 4 parts per `vec4`, 58 vectors for 232 parts, against the 256 WebGL2 guarantees).
- `looks.js`: `mergeOutlines(parts, groups)` (built once per payload, kept when the next payload has the same groups),
  `setOutlineMerge(on)`; `syncOutlines` still sets each part's own outline `visible` and material as before, and for a
  merged part writes its state value; a body's draw takes its first part's matrix each frame (no upload). A merged
  part's own `LineSegments` stays (its `visible`, material and geometry are what `fe_check.js` and `perf_check.js`
  read) on layer 31, which the camera does not draw. A merged part that is not where its group draws it (a static
  part off its CAD pose, a body part off its body's matrix: a later mode such as Play moving it) falls back to its
  own outline in that frame.
- `viewer.js`: `mergeOutlines()` after every `usePayload` and once after the part map; `?outlines=parts`,
  `?outlines=static`. `S.outlineMerge` holds the counts and each moving part's reason.
- `ws_v/a/outline_check.js` + `test_outline_merge.py` (new): the checks below.

## Draw calls, `test_perf.py`'s harness page (`?perfcheck=1` / `phone`), before = `&outlines=parts`, same code and session
Simulated (SwiftShader headless, MSI, 12-15 18:06-18:22, other agents running). `scratch/perf_counts.json`.

| scenario | desktop before | desktop after | phone before | phone after | limit (unedited) |
|---|---|---|---|---|---|
| playback, colours off | 513 | 305 | - | - | 517 |
| playback, effort | 513 | 305 | 513 | 305 | 517 |
| playback, FE stress on | 517 | 309 | 517 | 309 | 517 |
| playback, FE synthetic | 513 | 305 | - | - | 517 |
| orbit | 522 | 314 | 521 | 313 | 531 |
| orbit, shadows on | (507 at PERF-5) | 315 (test_perf run) | 522 | 314 | 532 |
| draw-call split (desktop): outlines | 227 | 19 | | | |

The split's "outlines" is all outline draws (with outlines off vs on): 11 merged draws + 8 parts that keep their own
(4 limbs, the nut, 2 cams, the handle swivel). Outline parts drawn: 227 both ways. The FE scenario's uploads per step
are unchanged (bufferData 7, bufferSubData 34.8 desktop; they belong to the FE and limb code).

**Proposed lower ceilings for the coordinator** (`perf_baseline.json`'s own rule, baseline + 5 % headroom, rounded
up): `draw_calls_playback_max` 517 -> **325** (baseline 309, FE on), `draw_calls_orbit_max` 531 -> **330** (baseline
314), `draw_calls_orbit_shadows_on_max` 532 -> **331** (baseline 315). Not edited here (spec item 6). Play's own
draws then have about 200 draws of room under the old ceiling, or ~16 under the proposed one.

## The picture (`test_outline_merge.py`, both paths rendered in one session, 1600 x 1000, SwiftShader)
Tolerance fixed in the spec: at most 0.05 % of pixels differ by more than 3/255 in any channel.

| view | sample | colours | pixels differing | % | max diff /255 |
|---|---|---|---|---|---|
| default page camera | 0 | materials | 288 | 0.0201 | 120 |
| Hero preset | 40 | materials | 266 | 0.0186 | 120 |
| Side preset | 120 | effort | 75 | 0.0052 | 144 |
| Top preset | 200 | effort | 36 | 0.0025 | 141 |
| Trigger preset (cut-away, 29 parts hidden) | 120 | materials | 186 | 0.0130 | 92 |
| Cam preset | 200 | effort | 6 | 0.0004 | 113 |
| behaviour: 3 parts hidden in the part tree | 100 | effort | 7 | 0.0005 | 117 |
| behaviour: a static part selected | 100 | effort | 7 | 0.0005 | 117 |
| behaviour: Outlines switch off | 100 | effort | 0 | 0 | 0 |
| behaviour: Outlines switch back on | 100 | effort | 7 | 0.0005 | 117 |

Where pixels differ they differ a lot (up to 144/255) but only at a few hundred points: two crossing lines of the dark
and the light outline colour, blended in the other order. Within a group the line order is the per-part order (parts
in `S.parts` order, edges in index order), and three.js already drew the static parts' outlines consecutively (equal
depth key), which is why so few pixels move.

Also checked in the same test: Animator.update at all 372 samples never moves a static part and never separates the
parts of a merged body; every part a rigid pose or rule is said to move does move; the merged buffers hold every
edge (130 604 indices) with every vertex bit-identical to its part's; draws fewer = sum over groups of (shown members
- 1) = 208; `?outlines=0`: group hidden, same draw count on both paths; `?outlines=parts`: nothing merged in the scene.

## Real GPU (`checks/perf_real.py`, visible Edge, RTX 3060 Laptop)
Measured, 12-15 18:18-18:55, window 1894 x 938, `perf_real.py` unchanged, run through `scratch/perf_real_q.py`
(adds `&outlines=parts` to the page URL for "before"). **Not a quiet PC**: CPU at start 97-100 %, at end 36-84 %
(other agents; the second "before" run also waited 908 s for the browser lock). Two pairs, the second in reverse order
(after, then before), to see the noise. Files: `docs/handoffs/perf_real/perf_real_pc_2026-12-15_toy_outline_{before,after,after2,before2}.json`.

| scenario | draws before / after | `draw.render` avg ms, before (run 1, run 2) | after (run 1, run 2) | change (mean) | whole step median ms, before | after |
|---|---|---|---|---|---|---|
| A colours off | 517 / 312 | 8.66, 8.98 | 7.39, 7.76 | **-1.24** | 47.4, 47.6 | 47.1, 47.6 |
| B effort | 517 / 309 | 9.09, 9.76 | 8.51, 8.51 | **-0.92** | 47.5, 48.5 | 47.2, 47.1 |
| C FE stress | 517 / 312 | 11.82, 9.12 | 10.64, 8.78 | **-0.76** | 53.8, 39.5 | 49.6, 43.7 |
| D FE synthetic | 517 / 309-312 | 10.70, 10.19 | 10.55, 8.33 | **-1.01** | 47.6, 47.1 | 48.1, 40.1 |
| E scale15 (no outlines, control) | 15 / 15 | - | - | - | fps 322.6, 400 | fps 333.3, 322.6 |

(perf_real's page counts 517 per-part draws here, against 513 in the headless harness: its default view and
shadows.) The run-to-run spread of the whole step (up to 14 ms between two runs of the same code) is far larger than
the change, so no whole-step saving can be claimed from these runs; `draw.render` moved the same way in all 8
comparisons. PERF-5's "up to 5-6 ms, assumed linear in calls" is corrected: 208 fewer draws saved about 1 ms of
`draw.render` (about 5 us per draw). On a quiet PC the step should fall by about that 1 ms; that is assumed, not
measured here.

## Decisions
1. **Moving rigid bodies merged too (one draw per body), not only the static parts.** Measured: 118 of 232 parts are
   static over the p2_pick payload (104 ride rigid bodies, 4 limbs bend, 3 are replaced by string tubes, 2 are the
   hidden CAD bolt, 1 turns by the swivel rule): static-only saves 117 draws, below acceptance's floor of 150 (the
   spec's "about 150-200" counted parts, not static parts). A rigid body's parts get the same matrix
   (`Animator.applyRigid`), so drawing them in one call with that matrix is the same arithmetic per vertex as one
   call per part: total 208 fewer. Alternatives: static only and report the floor missed (the spec's letter "moving
   parts keep their own outline"); merging the moving parts into the static buffer with per-vertex matrices (a
   texture of matrices per frame: an upload, against acceptance 2). Kept as options: `?outlines=static` (letter of
   the spec) and `?outlines=parts` (before). The limbs, the tube-replaced parts and single-part bodies keep their own
   outline as the spec says.
2. **The static set is computed, then checked against the Animator itself** (test, every sample), rather than read
   from the part map's `animated` flag: a rigid body flagged animated whose pose never changes would be merged; a
   display-driven or rule-driven part is caught (the trigger, the swivel).
3. **Each part keeps its own outline object** (not drawn, layer 31) so its `visible`, its material and its geometry
   stay as before for `fe_check.js`, `perf_check.js` and anything else reading `p.edges`; and so a part a later mode
   moves (Play) can fall back to its own outline in the frame it leaves its group's matrix, with no rebuild.
4. **State: 4 parts per `vec4`, indexed by the part's position in `S.parts`**, one array shared by every merged draw
   (one material, compiled once per mesh set). 58 vectors; packing 12 parts per float would cut it to 5 but needs
   bit decoding in the shader; not needed under the 256-vector WebGL2 minimum.
5. **Hidden lines are dropped by placing both ends outside the clip volume** in the vertex shader (no fragment
   `discard`, no transparent fragments written).
6. **`flat` varying for the colour** so a line's colour is exactly the uniform value, as with the per-part material.
7. Merged path **on by default**: the picture tolerance is met in all 6 views (worst 0.020 % against 0.05 %).
8. **The orchestrator's red at `ratio_fe_on_vs_off_max` (desktop 1.2227 > 1.15, 12-15 21:07) is a flaky timing
   gate on a busy PC that the old per-part path fails too; no code changed for it, the limit is not touched.**
   Measured in one headless browser per batch, the same `?perfcheck=1` page alternated between the two outline
   paths (`scratch/ratio_ab.py`, 12-15 21:38-22:53, CPU 38-100 %, other agents running; simulated, SwiftShader):

   | batch, run | path | B (effort) median ms | C (FE stress) median ms | fe_on_vs_off |
   |---|---|---|---|---|
   | 1, 0 | per part (`&outlines=parts`, = before) | 216.9 | 219.7 | 1.013 |
   | 1, 1 | merged | 216.6 | 236.4 | 1.091 |
   | 1, 2 | merged | 227.0 | 220.7 | 0.972 |
   | 1, 3 | per part | 226.2 | 235.6 | 1.042 |
   | 2, 0 | per part | 224.2 | 265.9 | **1.186 (would fail)** |
   | 2, 1 | merged | 251.3 | 263.1 | 1.047 |
   | 2, 2 | merged | 257.7 | 286.9 | 1.113 |
   | 2, 3 | per part | 242.9 | 262.1 | 1.079 |

   Mean 1.080 per part, 1.056 merged; the spread within one path (0.17) is far larger than the difference between
   paths, and the before path crossed 1.15 too. In the failing runs the extra time is SwiftShader's render of the
   FE stress frames only (render_finish C 221-249 ms against B 181-194 ms; script ratio 1.07-1.10), as in
   TWIN-FE-TIME decision 14 (1.2999 red, 1.0904 on rerun) and FE-MOVE3 (1.2134 on a busy PC). `test_perf.py`'s
   harness test passed alone at 22:04 (1.071) and failed in the file run at 22:29 (1.2944) on the same code.

## Tests (12-15, MSI, one pytest at a time)
- `tests/test_line_endings.py`: 4 passed (after fixing one CRLF JSON of mine; first run 1 failed, 3 passed).
- `px2_twin/web/3d/test_outline_merge.py`: 3 passed (worst view this run 0.031 %, limit 0.05 %; 208 fewer draws;
  0 uploads, 0 compiles).
- `px2_twin/web/3d/test_viewer3d.py`: 15 passed.
- `px2_twin/web/3d/test_perf.py`: all passed, exit 0, limits and counters unedited (desktop 305 / 309 FE / 314
  orbit / 315 orbit with shadows).
- Rework session (12-15 21:07-23:00, PC busy): `tests/test_line_endings.py` 4 passed; `test_outline_merge.py` 3
  passed; `test_viewer3d.py` passed (exit 0); `test_perf.py` 4 passed, 1 failed: the harness test on
  `ratio_fe_on_vs_off` 1.2944 (every count, upload and compile check in it passed: 305 / 309 / 314 draws, 0 uploads);
  the same test run alone at 22:04 passed in full (1.071). See Decision 8: the per-part path fails that ratio as well.
