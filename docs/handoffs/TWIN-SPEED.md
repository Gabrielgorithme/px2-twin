# TWIN-SPEED: the twin loads faster and FE colours stop re-uploading the limbs' mesh lines every step

## Plain summary
- **Loading.** The server no longer re-compresses the 3D model (px2.glb, 8.5 MB) and the FE stress textures (up to
  66 MB) on every request at the slowest gzip level. Each big binary is compressed once (level 6) into a cache on disk,
  keyed on the file's size and modification time, and sent from there; a client that does not take gzip, or asks for a
  byte range (the lite FE textures are read by Range), gets the raw file. JSON and text are still gzipped on the fly,
  at level 5 instead of 9. The FE field list (`/api/fe_fields`, 0.7 s to build here alone, 10-30 s under load on
  12-17) is built once per state of the FE files and query, and served from memory.
- **FE colours.** The extra triangles in FE lite / FE full are the FE display meshes of five parts (the four slider
  plates and the nut), which carry the FE field: they are the FE picture itself, so they stay (cutting them changes the
  look, locked since 12-09; the lighter level already exists as an option, `?fedetail=lite`). The per-step upload was
  not FE colour at all: it was the limbs' root/tip **FE mesh lines** (the mesh view is on by default with FE colours,
  TWIN-GAB4), 4 x 39 540 points re-posed on the CPU and re-uploaded every step (4 x 474 kB = 1.9 MB of the 2.1 MB).
  Those lines are now posed on the graphics card from a few uniforms per step, with the limb's own rule; the drawn
  points match the CPU rule to 4.7e-5 mm. FE-on uploads per step are now the materials view's.
- Nothing the server answers changed in content, and the twin looks the same (no option added, default view unchanged).

## Measured before / after

### Load times (measured, loopback on this PC, CPU 80-100 % from other agents; cold = first request after start)
Before = main's `server.py` (GZip level 9 on everything), after = this branch; same files, client sends
`Accept-Encoding: gzip` (`scratch/load_times.py`, not committed).

| file | wire bytes before / after | cold before | cold after | warm before | warm after |
|---|---|---|---|---|---|
| px2.glb (8.47 MB raw) | 3 901 159 / 3 912 206 | 3.49 s | 0.77 s | 11.4 s | 0.04 s |
| `/api/fe_fields` (1.10 MB JSON) | 92 224 / 97 200 | 1.07 s | 0.74 s | 0.69 s | 0.00 s |
| FE moving texture, fine (10.7 MB) | 6 791 102 / 6 828 550 | 10.7 s | 2.39 s | 10.1 s | 0.07 s |
| FE moving texture, coarse (48.0 MB) | 38 095 914 / 38 129 028 | 28.1 s | 13.6 s | 26.3 s | 0.56 s |

"Cold after" is the one-time compression of that file version; every later request, from any client, is "warm".
The wire bytes are the same within 0.3 % (level 6 vs 9; the list JSON at level 5), so on the phone link (about
160 KB/s, coordinator 12-17, assumed) the transfer itself is unchanged and the server's 10-30 s of compression per
request is gone. The phone link was not reachable from this session: no phone or Winder-over-Tailscale timing.

### Frame cost (measured, headless Edge on the RTX 3060 Laptop GPU, D3D11, 1600 x 1000, default page p2_sized)
One step = `setSample` + draw + `gl.finish`, median of 40 steps; "redraw only" = draw + finish without a step
(orbiting). Before = this branch with the two JS files of the parent commit, same session (`scratch/fe_cost.py`).

| mode | triangles | step ms before | step ms after | draw+finish ms before / after | redraw only ms before / after | upload per step before | upload per step after |
|---|---|---|---|---|---|---|---|
| materials | 261 329 | 22.0 (20.0 later in run) | 23.6 (19.7 later) | 5.9 / 6.3 | 3.7 / 3.7 | 136-221 kB, 14.5 bufferSubData | same |
| FE lite | 386 461 | 47.4 | 25.5 (26.7 rerun) | 32.6 / 9.2 | 5.8 / 5.4 | 2 119 kB, 18.6 bufferSubData | 221 kB, 14.6 bufferSubData |
| FE full | 776 389 | 49.8 | 25.8 (26.1 rerun) | 33.9 / 9.7 | 5.8 / 6.2 | 2 119 kB, 18.6 bufferSubData | 221 kB, 14.6 bufferSubData |

The materials view's own upload rises from 136 to 221 kB a step once the string tubes round the cams and knobs have
loaded (seen in the same run, before and after): FE now uploads exactly what the materials view uploads in the same
state. setSample (CPU) is 14-17 ms in every mode on this loaded PC; the FE-only share of a step went from about
25 ms to about 3 ms. Triangles are unchanged on purpose (Decision 2).

### test_perf gates (simulated, SwiftShader, the harness's own numbers)
fe_uploads_per_step_vs_off: 0 for every key (desktop and phone); fe_shader_programs 3 (limit 4); ratio_fe_on_vs_off
1.110 (limit 1.15) on the run alone. The harness's FE scenario holds the mesh view off (perf_check.js 1062), so it
never measured the lines this task fixed; the first run, with the PC at 100 % CPU, gave 1.172 and passed alone.

## Cause found (FE lite / FE full)
Measured in a headless Edge on this PC's RTX 3060 (D3D11), default page (`p2_sized`), 40 steps per mode, GL calls
wrapped and each upload matched by size to the scene's buffers (`scratch/fe_cost.py`, not committed):
- **Per-step upload:** the largest per-step upload in FE lite and FE full was `bufferSubData` of 474 480 bytes,
  3.9 times a step, matching only `limbroot-mesh:<limb>.position` (4 limbs x 39 540 points x 12 bytes). Source:
  `fe_limb_root.js` `_pose` (the mesh view's lines, posed by `Animator.poseLimbPoints` on the CPU and flagged
  `needsUpdate` whenever the limb pose changes, i.e. every step of the cycle). The FE patches themselves add nothing
  (FIX-PERF2: they ride in the limbs' own buffers). The coordinator's suspect lines ~303/~377 are the patches' buffer
  set-up and normals: not the cause.
- **Extra triangles:** per visible mesh, FE lite adds SliderBody_OutPlateV2 and its mirror 32 158 each,
  SliderBody_MidPlateV2 and mirror 29 432 each, NutV2 6 796 (130k display-mesh triangles in place of the CAD meshes'
  few thousand); FE full 128 632 / 128 632 / 117 728 / 117 728 / 27 184 (520k). These are `display_mesh` lite/full of
  `/api/fe_fields` (n_tri_lite / n_tri_full), drawn instead of the CAD mesh so the field is resolved: the look.
- **Lines** (not counted as triangles by three.js): FE mode draws 1 074 273 FE mesh line segments (the solved
  CalculiX meshes, mesh view on by default) plus 79 080 limb root/tip line segments, against 133 208 outline segments in
  the materials view. These are Gabriel's mesh view (TWIN-GAB4) and stay.

## Decisions
1. **Pose the limb mesh lines on the graphics card** (`fe_mesh.js` `lrPose`, `fe_limb_root.js` `_poseUniforms`)
   rather than (a) indexing the lines (halves the bytes, keeps 4 uploads a step) or (b) posing them less often (they
   would lag the limb). The shader repeats `Animator.poseLimbPoints` / `along()` step by step (root fixed, tip by the
   tip matrix, free length on the posed centreline with the crown offset); the posed centreline (31 points here, room
   for 128) goes in uniforms, which count as no upload. A longer centreline or a foreign line material falls back to
   the old CPU path. All FE mesh line materials carry the code with `uLrOn = 0` and the same program key
   ("px2-femesh"), so no shader program is added (test_perf `fe_shader_programs` 3, limit 4).
   Check: the shader's output read back through WebGL2 transform feedback vs `poseLimbPoints` in float64, 6 samples x 4
   limbs x 39 540 points: max |difference| 4.7e-5 mm (simulated, measured on the RTX 3060).
2. **Keep the FE display meshes** (the extra triangles): they are the FE picture; the lighter level is already an
   option (`?fedetail=lite`, used by default on phones and software renderers). Cutting them by default would change
   the look (DESIGN_LOCK 1, 12-09).
3. **Pre-compressed binaries on disk** (`.cache/twin_gz/`, ignored by git; `PX2_TWIN_GZ_CACHE` overrides) rather than
   in memory: all FE textures gzipped are about 300 MB, too much RAM on a PC shared with SolidWorks. Level 6: px2.glb
   0.462 of raw at both 6 and 9 (0.73 s vs 1.37 s), FE texture 0.640 vs 0.636 (2.5 s vs 7.3 s). Files under 64 kB go
   raw; a file that does not shrink below 95 % is remembered and sent raw. Old cache files of replaced versions are not
   deleted by the server (no automatic deletes); the folder can be emptied by hand at any time.
4. **`.glb` is served as `model/gltf-binary`** (Python's mimetypes did not know it on Windows, so it went out as
   `text/plain` and was gzipped on the fly as text). Only the header changes; the loader reads bytes.
5. **`/api/fe_fields` cache key**: `_fe_files_signature()` now covers every file the answer reads or stamps into a `?k=`
   URL (all files of the part folders, the top-level moving textures, the manifests and the meshes' index.json), not
   only `*.json`/`*.f16`; a re-exported `.u16`/`.f32`/`.rgba16f` would otherwise have kept an old `?k=`. It is still
   re-read at most every 10 s, so a changed FE file shows in the answer within 10 s (the FE scale cache uses the same
   signature and becomes stricter in the same way).

## Tests
All with `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe -m pytest`, one at a time, CPU 80-100 % from other agents:
- `tests/test_twin_api.py`: 16 passed, 1 failed under load (`test_cache_memory_disk_and_timings`, cached hit 1.079 s
  vs 1.0 s); rerun alone: passed (0.868 s). This task does not change the timeline route (its kept gzip bytes pass
  through the middleware as before). New here: `test_binaries_are_served_precompressed_from_a_cache` and
  `test_fe_fields_answer_is_cached_and_a_changed_file_changes_it` (a changed FE meta file changes the answer).
- `px2_twin/web/3d/test_perf.py`: the browser harness failed once with the PC at 100 % CPU (ratio_fe_on_vs_off 1.172;
  every counter at 0) and passed alone on the same code (1.110); the 4 other tests passed. An earlier harness run, on
  the server change alone, stopped at its warm-up request with HTTP 500 (the same request answered 200 in-process); the
  two later runs warmed fine.
- `tests/test_line_endings.py`: 4 passed.

## Ideas (not done)
- FE full's frame cost is mostly its 520k display-mesh triangles and the mode-3 moving-field loop per vertex; a
  per-sample GPGPU pass (vertex u into a float target once per step, read by one texel per vertex) would make orbiting
  in FE full cost about the materials view without changing the picture.
- The FE mesh view draws 1.07M line segments; a per-part level of detail for far-away parts (off by default) would cut
  that for phones.
