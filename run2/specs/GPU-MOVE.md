# Spec for GPU-MOVE: stress colours that follow a moving load (the carriage pins in the slotted plates)

Added 2026-12-06 by the coordinator. Gabriel: "For components like the slotted plates, I want to have the colors
not just be scaled by force, but animated by time, to show the carriage's effect on different spots as it slides in
the long groove." Part of the TWIN-GPU plan (`run2/specs/TWIN-GPU.md`, section 10). Viewer half; the data half is
FE-MOVE. FE line: needs FE-MOVE merged (which needs FE-DMESH).

### The method (decided; both halves use it)
The plate is linear. A unit force at position p on the pin's path gives a stress tensor at every vertex. Seen from
one vertex that is a curve along p, the vertex's **influence line**. The live stress is the sum over the loads of
`force(t) x influence_line(vertex, position(t))`. The graphics card holds every vertex's influence line; a time
step sends two numbers per load: where it is and how strong.

Storing a line at every solved position would be 169 tensors per vertex on the prototype. Two cheaper ideas were
tried and fail: blending whole solutions between a few positions (error 0.24 of the peak at 4 mm spacing, 0.36 at
8 mm: the hot spot under the pin fades in and out instead of travelling), and global shape modes (0.32 with 8
modes, 0.05 with 64). What works is **two levels**: every vertex keeps a coarse line (every 8th position); a vertex
near the path also keeps a fine window of what the coarse line misses, around the place where its line is sharp.
Prototype: 22 coarse + a 27-position window on 37.5 % of the vertices, about 4 times smaller, error 0.0085 at the
solved positions (the limit set for dropped values) and 0.02 in between (the floor: the positions are 1 mm apart
for a 3 mm load patch).

Several paths share one station axis, laid end to end, each starting on a coarse position: the front and the rear
pin, the upper and the lower slot wall (the pin's force changes sign), and a load that does not move at all (a path
of one coarse step). So one mechanism covers everything on the plate, and GPU-2 (parked) is not needed.

### The code already exists
- `docs/fe/twin_gpu/fe_moving_reference.js`: `FE_MV_VERT_PARS`, `FE_MV_VERT_MAIN`, `movingTextures`,
  `movingUniforms`, `setPins`, `movingSelfTest`. Run on the live page: every vertex equal to the Python decoder
  within 3e-7 for four load sets (two pins, both ends of the path, a coarse boundary, a negative force); the first
  quarter of the vertices from cut files (the `lite` prefix) within 2e-7; 0 shader errors; 300 frames with the pins
  moving: 0 uploads, 0 compiles.
- `docs/fe/twin_gpu/fe_moving_reference.py`: the file layout (its header) and `decode`, the same arithmetic in numpy.
**Copy the shader text and the helpers. Do not redesign the layout:** the files are the textures.

### Work (`fe_stress.js`, `ws_v/a/fe_check.js`)
1. Shader: add the reference blocks to the FE vertex text as `FE_MODE == 3` (`FE_MV_PINS` as a define next to
   `FE_KMAX`). `feMoving` adds to the two tensor halves, then the same von Mises line as mode 2. The fragment text
   does not change.
2. Field record: when a field's metadata has `scaling.mode === "moving"`, fetch the two texture files and the row
   file named there (with the `?k=` URLs; at `lite` only the prefix: `n_lite` vertices and `n_rows_lite` rows, by
   `Range`), build the textures with `movingTextures` and the attribute `feRow` (the row file, as it is). Textures
   are kept per file URL, so a plate and its mirror, which name the same files, share one pair.
3. `paint()`: for such a field the scale entry of the sample carries `pins` (FE-LIVE's block brings it): a list of
   `[q, force]`. If it is there and not empty: material of mode 3, `setPins`. If the entry's status is `no_load`:
   the field's baked values with mode 1, as today. Both materials are made once per (part, look) and kept; changing
   between them is a material swap, never a compile after the first time.
4. Outline contrast: keep the decoded lines of up to 256 evenly spaced vertices (a JavaScript copy of `decode`
   for those vertices only, about 25 lines) and compute the mean luminance from them per sample.
5. Status text for a moving field, from the server's entry as always. Under it, fixed: "under the pin the picture
   is the FE load patch; the contact itself is the pin pressure row".
6. `fe_check.js`: a generated moving field for the synthetic set (two paths, two pins), so the checks below run
   without FE-MOVE's real files; and the same checks once on the real plate.
7. If `docs/handoffs/perf_baseline.json` already holds PERF-5's limit of 4 FE shader programs, raise it to 5 there
   with the reason "mode 3, moving loads (GPU-MOVE)". Change no other limit.

### Do not
- Compute a position, a force or a status in page code: `pins` comes from the server.
- Touch `viewer.js`, `looks.js`, `effort.js`, `ws/workstation.js`, `overlays.js`.
- Use texture filtering for the blend. `texelFetch` and `mix` are exact and the same on every device; the cost is
  not measurable (below).

### Checks (numbers only)
- Vertex probe on the real plate at five samples of the draw (first, last, three between): the card's `u` equals
  the server's value at every vertex within 2e-4. The server's values come from a check-only endpoint or file made
  by FE-MOVE's `live_u` (say which).
- The hot spot travels: at three samples the vertex with the highest `u` within 5 mm of the path moves along the
  path in the pin's direction, by the pin's travel within one station.
- 60 sample steps through the draw with FE on: the same number of buffer and texture uploads as with FE off;
  at most 5 FE shader programs in total (one more than before).
- A sample without pin load shows the baked field (probe equals `.u.f16`), and the next sample with load shows the
  moving field, with no compile (counter).
- Same-run ratio: a frame with the moving field on the two plates at most 1.15 x the frame with the plain field.
- `lite`: the plate's files downloaded are at most 30 % of `full`.
- `test_fe_tex.py`, `ws_v/a/test_va_edge.py` pass.

### Output
`docs/handoffs/GPU-MOVE.md`: the checks' numbers; texture sizes of the real plate at both levels; what is not
verified (the phone); `## Decisions`.

### Numbers of the reference runs (2026-12-06)
Prototype (`fe_moving_prototype.py`, 2D slotted plate, 8,662 nodes, 337 positions 0.5 mm apart, error in `u` with
the family's peak at 1): blend of whole solutions 0.020 / 0.080 / 0.237 / 0.362 / 0.381 at 1 / 2 / 4 / 8 / 16 mm;
global modes 0.366 / 0.325 / 0.280 / 0.188 / 0.046 with 4 / 8 / 16 / 32 / 64; two levels at 8 mm coarse with
values under 0.005 dropped: window on 37.5 % of the nodes, 17 positions median, 27 at most, 28.9 tensor pairs per
node, error 0.020 (the floor). Encoder (`fe_moving_reference.py`): 17.6 MB -> 4.5 MB, 518 bytes per vertex,
error 0.0085 at the stations, 79 samples x 2 pins decoded in 0.37 s, the `lite` prefix identical.
Shader (`fe_moving_reference.js`, RTX 3060 Laptop, 1920 x 1080, 4x MSAA, twice): passes; four parts of 40,000
vertices with two moving pins each: 1.9 to 2.2 ms per frame, against 2.0 to 4.2 ms for the same parts only scaled
(no measurable difference; the first run was on a page still loading); textures 14.1 + 6.9 MB per 40,000-vertex
part for a path of 169 positions.
