# TOY-PERF: Play mode smooth on the laptop, and a number for the phone

**Yes, it is smooth on the laptop:** a scripted 10 s Play session (pull, hold, release, snap-back) on the RTX 3060
Laptop GPU now runs at a **median frame interval of 6.1 ms and a 95th percentile of 12.2 ms**, with 0.08 % of frames
over 20 ms, while the PC's CPU was at 100 % with other work (measured). Before this task the same session gave 6.1 /
18.2 ms; while the lever moves, the GPU-synced frame time went from **32.8 ms to 10.3 ms**. The phone has not been
measured (nobody here has it): the link below gives Gabriel the same number on his phone in one tap. The draw-call
target for the phone (150) is **not reached**: 265 draws at 390 x 844, and the reason is below.

What changed for you: nothing you can see. The limbs, strings and normals drawn in Play are bit-for-bit what they
were (checked at 5 lever angles: difference 0). The strip got one more chip, `lite off`, a switch (click it) that
draws with the FE display's lite detail and a pixel ratio of 1; it is off by default and turns itself on only if
frames stay over 20 ms for 2 s, and then says `lite on (auto: frames over 20 ms)`. The force gauge at the grip now
moves at 10 Hz and glides between its positions instead of being rewritten every frame. The timeline mode is
untouched (its code path and `test_perf.py` are unchanged).

## Measured on the real GPU (acceptance 1, 2, 6)

`python -m px2_twin.web.3d.checks.toy_perf_real --label before|after` (new): visible Edge, `--use-angle=d3d11`,
window 1600 x 1000 (page and drawing buffer 1576 x 908, pixel ratio 1, MSAA on, shadows on), build p2_sized,
`?play=1&perf=1`. It runs the ?perf=1 Measure entry's Play session (`toy/perf_play.js`, the page's own animation
frames) and then `PX2V.frameTime(120, true)`. Files: `docs/handoffs/perf_real/toy_perf_before_2026-12-16.json`,
`docs/handoffs/perf_real/toy_perf_after_2026-12-16.json`.

GPU string (both runs): `ANGLE (NVIDIA, NVIDIA GeForce RTX 3060 Laptop GPU (0x00002520) Direct3D11 vs_5_0 ps_5_0,
D3D11)`. **The PC was not quiet:** CPU load before / during (median) / after = 100 / 94.4 / 69.7 % (before run,
10:17) and 100 / 100 / 55.6 % (after run, 11:07), SolidWorks and three other agents running. The display runs at
about 165 Hz (6.06 ms between animation frames), so a frame that misses one refresh shows as 12.1 ms and one that
misses two as 18.2 ms.

The script (period 5 s, twice in 10 s): rest 0.3 s; grab; pointer from the stow angle to 120 deg in 2.2 s; hold 0.8 s;
release (slow motion 1/20), the lever snaps back to the stow stop on its own equations; rest.

| measured, RTX 3060 Laptop, 10 s Play session | before | after |
|---|---|---|
| frames in 10 s | 1169 | 1304 |
| frame interval, median (ms), all frames | 6.1 | 6.1 |
| frame interval, 95th percentile (ms), all frames | 18.2 | **12.2** |
| share of frames over 20 ms, all frames | 0 | 0.0008 (1 frame, 60.7 ms, under 100 % CPU) |
| frames in which Play drew (lever moving) | 450 | 584 |
| frame interval, median / 95th percentile, drawing frames (ms) | 12.1 / 18.2 | 12.1 / **12.2** |
| per-stage median on drawing frames (ms): physics | 0.1 | 0.1 |
| live sample (linkage, table row, live sample) | 0.1 | 0.1 |
| parts (Animator: rigid parts, limbs, strings, cords) | 4.9 | **2.0** |
| overlays (hand arrow, force overlays) | 0.2 | 0.2 |
| HUD (gauge, chips) | 0.1 | 0.0 |
| render (outline sync, render incl. shadow pass, labels) | 6.3 | 6.5 |
| draw calls (median, desktop, incl. shadow pass) | 270 | 270 |
| triangles | 259 655 | 259 655 |
| `PX2V.frameTime(120, true)` in Play, frame incl. GPU finish, median / 95th (ms) | 32.8 / 38.1 | **10.3 / 13.1** |
| of which the update (step, live sample, parts, overlays), median (ms) | 21.2 | 5.3 |

Stage medians over *all* frames are 0 for every stage: on most frames of the session nothing moves (hold, rest) and
Play draws nothing; the table gives the drawing frames. Means over all frames are in the JSON (`stages_mean_ms`).

**Target (median <= 16.7 ms, 95th percentile <= 20 ms): met**, on all frames and on the drawing frames, with the CPU
at 100 %. Not measured: a quiet PC (there was none in the session), the phone.

**`PX2V.frameTime` reading in Play, desktop GPU (acceptance 6):** 10.3 ms median, 13.1 ms 95th percentile per moving
frame (scripted pull-hold-release, rendered and GPU-synced with `readPixels`), 270 draw calls (measured, after).

### The phone: one link

On the PC: `python -m px2_twin.cli serve --host 0.0.0.0` (or the tunnel you already use for the phone). On the phone:

`http://<PC address>:8765/web/3d/ws_v/a/index.html?build=p2_sized&play=1&perf=1`

then **More → Measure**. In Play the button runs this same 10 s Play session (not the timeline's four scenarios,
whatever its label says) and shows median, 95th percentile, share over 20 ms, the stage medians and draw calls, with
Copy JSON. Comfortable means a median at or under 16.7 ms and a 95th percentile at or under 20 ms.

## Counters per Play frame (acceptance 3, `test_toy_perf.py`)

SwiftShader, desktop 1600 x 1000, one warm-up period of the script, then 100 frames of 50 ms (the whole 5 s period),
each frame stepped, applied and rendered; counters only, no milliseconds:

| per Play frame | after (asserted) |
|---|---|
| buffers changed outside the limb meshes and the string / cable tubes and their centre lines | 0 |
| buffer uploads (bufferData + bufferSubData) | 20 on a drawing frame = the 20 changed limb / string buffers (4 limbs x position + normal, 4 tubes x interleaved position + normal, 2 dashed centre lines x position + distance); 0 when nothing moves |
| texture uploads | 0 |
| shader compiles, new programs | 0 |
| new geometries, textures, materials | 0 (the 2-point and 10-point string tubes are kept and put back at the catch, not rebuilt) |
| DOM mutations of the strip, gauge, read-out panel and tree outside the 10 Hz read-out tick | 0 |
| parts re-placed that did not move | 0 (e.g. 3 placed while only the lever, midarm and carriage move below the catch; 7-8 with the bow on the hooks) |

Before the task (read from the code and the first test run on the unoptimised path): every drawing frame made a new
geometry and two new buffers for each dashed centre line (`setFromPoints`, `computeLineDistances`), re-placed all 13
rigid parts whether they moved or not, redrew the bow even below the catch, wrote the strip's time / phys / stop chips
and the gauge position outside any tick, and built a new tube geometry at every catch crossing.

**Draw calls at the phone size (390 x 844, pixel ratio 2, mobile):** **265 draws** (simulated count, SwiftShader,
lever at 95 deg, FE display at its `lite` level, no shadow pass in the test page), against the target 150; triangles
259 781. Before this task: the same 265, since this task adds and removes no drawn object (the desktop count on
the real GPU is 270 before and after). Visible objects at that moment: 227 CAD part meshes (one draw each), 4 string /
cable tubes, 2 dashed centre lines, 3 + 3 small overlay meshes / lines, 4 frame-overlay lines; the part outlines are
already merged (TOY-OUTLINE) into a handful of draws. **What stands in the way of 150 is the 227 individual CAD part
meshes**: batching the static ones is the only cut big enough, and it is not done here (see the options below).

## The picture is unchanged (acceptance 4)

At 5 lever angles (10 deg below the catch, 1 deg above it, 60, 95, 130 deg) the page draws Play's frame through the
fast path, reads every limb and string / cable vertex position and normal (and the dashed lines), then makes the
Animator's own full update (the timeline's code path, unchanged) of the same live sample and reads them again:
**largest difference 0 mm in positions and 0 in normals** (tolerance 1e-4 mm and 1e-3), same visibility, same
point counts. The fast normals are three.js r170's `computeVertexNormals` arithmetic in the same order on the
typed arrays, so equality is exact, not approximate. `test_perf.py` is unchanged and its limits untouched; the
timeline's update path is the same code (the new branches run only with Play's `{ live: true }`).

## Lite (acceptance 6)

`toy.setLite(on)` / the `lite` chip call `setLiteRender` in `viewer.js`, which only calls `fe_stress.js`
`setDetailLevel("lite" | null)` and sets the renderer's pixel ratio under `PIXEL_RATIO_CAP` (1 while on; back to
`min(PIXEL_RATIO_CAP, devicePixelRatio)`). `test_toy_perf.py` checks `detailLevel()` answers `lite` and the pixel
ratio is 1 with the switch on, and that Play has no detail mechanism of its own. `?toylite=1` starts with it on.

## What limits it now, and the options (acceptance 2, 3)

- **Render is now the largest stage (6.5 ms of a drawing frame, 270 draws on the desktop with the shadow pass).** The
  bare scene was measured at 1.9 ms by PERF-5, so draw calls, not pixels, are the cost.
- **Draw calls (265 at the phone size against 150):** see the split above. Options with their cost:
  1. Batch the static CAD parts per material (three.js r170 `BatchedMesh`): the largest cut (the static parts are
     most of the meshes), but picking (`pickAt` returns a part), the cut-aways (`cutawayNodes` hide parts), the
     effort / FE colours (per-part materials and FE textures), the outlines' per-part state and the shadow casting
     all address parts one mesh at a time; each needs a per-instance path. Estimate: a task of its own (1-2 days of
     agent time) with its own picture check. Not done here: the acceptance asks that picture and features stay, and
     half a batching would break picking or the FE colours.
  2. Merge only the static parts that are never picked, cut away or coloured in Play (screws, pins): smaller cut,
     same constraints to check part by part.
  3. Drop the shadow pass while the lever moves: a visible change, not allowed without Gabriel.
- **The phone itself is not measured.** The link above gives the real number. `toy_perf_real.py --cpu-throttle 4`
  (Chrome's CPU throttling, an emulation of a slower CPU for the script side, not a phone) was tried once at 11:25 and
  did not run: the app server could not warm the build within its time limit while the PC was at 100 % CPU. Not
  measured.

## Decisions

1. **Picture-identical fast normals instead of rotated rest normals.** Chose three.js's own normal and bound
   arithmetic rewritten on typed arrays (`fast_normals.js`): same result to the bit, 6 ms -> 0.03 ms per frame in
   the headless profile. Alternatives: rotate the rest normals by the section angle (a different formula, would not
   meet 1e-3 everywhere without proof), or bend the limb in a vertex shader (new shader, picking and FE colours to
   rework). The exact rewrite meets the picture line with no risk.
2. **The fast path is opt-in (`Animator.update(cur, frame, { live: true, shapes })`, only from Play).** The timeline
   and every forced redraw take the unchanged code. Alternative: speed up the shared path for both: would touch
   timeline mode, which the spec keeps as it is.
3. **Skip what did not move by value, not by guess.** A rigid part is placed again only if its matrix differs from
   the one it was last placed with; the bow's shapes only when the live sample's bow serial changed (`setBow`
   wrote it). Anything else that places a part clears the memory (`forgetPlaced`).
4. **Tube geometries kept per point count; dashed centre lines rewritten in place.** Same values as `setFromPoints`
   + `computeLineDistances` (float32 points, distances summed from them). Cached geometries are not disposed while
   Play runs (two sizes per string: a few kB).
5. **Read-out DOM writes on one 10 Hz tick; the gauge glides.** The gauge's position is written at the tick with a
   100 ms CSS transition (Play-only element) rather than every frame; the strip's time, phys, stop and lite chips
   wait for the tick (at most 100 ms late). Alternative: keep the per-frame gauge transform and exempt it: the
   acceptance asks for 0 mutations outside the tick.
6. **Play renders in its own frame** (`applyLive(..., { fast, now })` calls the render directly; `drawNow` cancels a
   render already queued). Removes the frame of latency the spec names; the timeline's queued render is unchanged.
7. **Lite: off by default everywhere, automatic only on a hardware GPU.** The software renderer of the test machine
   always runs over 20 ms and is not a phone; the auto switch is skipped there so tests see the default page.
   The lite pixel ratio is 1 (the cap's lowest useful value); MSAA cannot change without a new WebGL context, so lite
   does not touch it.
8. **No batching of static parts in this task** (see the options above): reported as what stands in the way of 150.
9. **Measured on a busy PC.** No quiet window came in the session (CPU 94-100 %); the runs are reported with their
   load. The target was met under that load, so a quiet run can only be faster.

## Files

| File | What |
|---|---|
| `px2_twin/web/3d/fast_normals.js` (new) | three's vertex normals and bounds on typed arrays (same arithmetic). |
| `px2_twin/web/3d/animate.js` | `update(cur, frame, opts)`: Play's fast path (placement memory, bow serial skip, fast normals, cached tube geometries, in-place dashed lines); `forgetPlaced`, `poseSigs`, `lastPlaced`. Timeline path unchanged. |
| `px2_twin/web/3d/viewer.js` | `applyLive(payload, opts)` stages timed and fast / same-frame render; `setLiteRender`; `PX2V.frameTime` in Play; `PX2V.renderNow`, `PX2V.animFullUpdate` (tests); `drawNow` cancels a queued render. |
| `px2_twin/web/3d/toy/mode.js` | Stages timed; read-out tick; lite switch and chip; `ticks`, `lastDrew`, `setLite`, `lite`. |
| `px2_twin/web/3d/toy/live_sample.js` | `payload.bowSerial`. |
| `px2_twin/web/3d/toy/perf_play.js` (new) | The scripted Play session and its measurement. |
| `px2_twin/web/3d/toy/toy.css` | Gauge transition. |
| `px2_twin/web/3d/ws_v/a/perf_real.js` | In Play, Measure runs the Play session and shows its table. |
| `px2_twin/web/3d/checks/toy_perf_real.py` (new) | The real-GPU run. |
| `px2_twin/web/3d/test_toy_perf.py` (new) | The counters, the picture, lite, frameTime. |

## Tests

One pytest at a time, `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe -m pytest ...`, busy PC (CPU 94-100 %):

- `tests/test_line_endings.py`: 4 passed.
- `px2_twin/web/3d/test_toy_perf.py`: 2 passed (11:22); rerun after the last change (12:16): 2 passed.
- `px2_twin/web/3d/test_toy_lever.py`: `test_play_lever` and `test_step_files_are_pure...` passed;
  `test_default_page_still_names_no_toy_file` failed on a second `import("./toy/...")` in viewer.js (frameTime); fixed
  by going through `toy.scriptFrame` (viewer.js keeps its single toy import), and the two static tests then passed.
- `px2_twin/web/3d/test_perf.py`: 5 passed, limits untouched (timeline counters unchanged).

Not run: the rest of the package's browser tests (test_toy_shell.py among them: mode.js changed; the strip's
chips now update at the 10 Hz tick, at most 100 ms later than before).
