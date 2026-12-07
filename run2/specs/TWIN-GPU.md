# TWIN-GPU masterplan: FE stress on the GPU and a smooth twin

Written 2026-12-06 by the Run 2 coordinator, from the code on `main` at `f8412fd2` (FE-TEX merged).
Every "today" statement was read from the code and every frame-time target is a budget to be confirmed by the first
task (PERF-0). Numbers I measured myself are marked **measured**.

**The hard parts are already written and run** (appendix A): the shader text, the material patch, both test probes,
the exact multi-load peak and the FE-surface display mesh, as two reference files in `docs/fe/twin_gpu/`. Agents copy
that code; they do not re-derive it. Each task has its own card in `run2/specs/<ID>.md`; this file is the shared
design they all read.

Scope: `px2_twin/web/3d` (Three.js r170, so **WebGL2 only**), `px2_twin/api/server.py`, `px2_twin/twin/fe_fields.py`,
`tools/fe/twin.py`. Rule kept throughout (TWIN-PLAN 3.2): the page computes no physics and no allowable. It only maps
backend numbers to colours.

---

## 0. The brief's bottlenecks, checked against the code

| # | Claim | Verdict | Where |
|---|---|---|---|
| 1 | CPU colour loop over every vertex + full colour buffer re-upload per sample | Confirmed. Banding is also done per vertex on the CPU, so bands follow triangle interpolation, not the value. | `fe_stress.js:221-306` |
| 2 | "frame" hooks run twice per sample | Confirmed, with one precision: only when the sample index changes and Effort or FE colours are on (`refreshEffort()` then `setU()`). Between two samples (blend frames) they run once. | `viewer.js:1138-1141`, `viewer.js:684` |
| 3 | Contour legend rebuilt every tick | Confirmed: `cSig` contains `fe.lastPaintMs`, a timer that never repeats. `innerHTML` + two listeners per tick. | `ws/workstation.js:267`, `:196-198` |
| 4 | 214-part material reset per sample | Confirmed. Extra cost not in the brief: `looks.material()` runs up to 14 regular expressions per part (`realKey`), the selected part gets a **new cloned material every call, never disposed**, and `scene.background` gets a new `Color` each time. `markEffortTree()` does 214 `querySelector` + style writes, `renderEffortLegend()` rebuilds HTML and re-binds listeners, both with no "is it visible" test. | `viewer.js:597-605`, `looks.js:230-251`, `viewer.js:620-659` |
| 5 | Overlay geometry rebuilt on every `setU()` | Confirmed: every overlay group is emptied and disposed, then rebuilt (arrows = new cylinder + cone + material each; grid and axes too; DOM labels removed and re-created). | `overlays.js:54-83`, `:169-183`, `:216-221` |
| 5b | ~600 draw calls, shadows on every part, `preserveDrawingBuffer` always on | Confirmed in code (`castShadow = true` on all parts, one `LineSegments` per part). The count itself is an estimate until PERF-0 reads `renderer.info`. | `viewer.js:102`, `:305`, `looks.js:192-206` |
| 6 | `/web` served without cache headers | Confirmed: plain `StaticFiles` mount. | `server.py:38` |

## 1. What the brief missed (these change the plan)

**F1. The main cause of today's lag is not on the brief's list (measured 12-06, after the first version of this
plan).** Workstation page, PC's graphics card (RTX 3060), 1024 x 768, 60 sample steps, medians, two FE workers busy
on the PC:

| Per sample step | ms |
|---|---|
| Script in total | 38 to 54 |
| Drawing the 3D scene (render + finish), 460 draw calls, 246,635 triangles | 10 to 12 |
| 2D workstation hook (`cursorAll`), run twice per step | 30 to 42 |
| ... `PinSection.draw` (both runs) | 24.7 |
| ... of which `Section2D.hatchPath`, 32 calls | 23.2 |
| ... the other sections, grid and plot cursors | about 12 |
| Animation (limbs, strings, poses) | 3.0 |
| Force overlays | 2.8 |
| Panels, legend, tree, read-outs | about 4 |
| Effort colours 0.5, **FE colours 0.4** (2 parts, 5,368 vertices), material reset 0.2 | about 1 |

So the twin runs at 15 to 20 frames per second while the timeline moves, three quarters of that is the 2D sections,
and half of everything is one function that strokes hatch lines one by one. Drawing the same lines in one stroke
was tried on the live page: hook 30.3 -> 17.8 ms, pixels identical. Task **PERF-W2D** (first in the viewer line)
fixes this. The brief's items are real but small today: the FE colour loop costs 0.4 ms now; at 75 ns per vertex it
becomes about 60 ms per step on 20 FE parts drawn on their FE surface (800k vertices), which is why GPU-1 is still
needed before FE-DMESH.

**F2. The display mesh is far too coarse for a stress picture (measured).** The demo part
`SliderBody_MidPlateV2#1` has 2,684 vertices and 2,532 triangles for a 280 x 34 x 4 mm plate. **80 % of its surface
lies in triangles with an edge longer than 10 mm, 62 % longer than 50 mm (longest 233 mm).** CAD tessellation puts
vertices on edges and holes only, so on a flat face the colour is an interpolation between far-apart boundary points:
the stress in the middle of the face is invented. A fragment shader makes the band edges crisp, it does not add data.
Fix: FE parts are drawn on **the FE mesh's own outer surface** (task FE-DMESH): exact node values, fine where the
stress varies. On the demo study that is 39,768 vertices and 79,584 triangles (**measured**), closed, same area as
the twin mesh within 0.04 %. So 20 FE parts are about 800k vertices at full detail, 200k at the lite level: more than
the brief's "50k-200k", which is one more reason nothing may be done per vertex on the CPU.

**F3. Multi-load fields are painted wrongly today, with a healthy-looking status.** For `mode: "superposition"` the
backend returns `scale = max(weights)` and `u_peak_live = u_ref * max(weights)` (`fe_fields.py:242-243`), and the
viewer uses only `scale` (`fe_stress.js:248-249`). When the load ratio moves, both the picture and the "past yield"
guard are wrong, yet the status says "scaled". No superposition field exists yet, but FE-CAM is running and may write
one. Also `weights` use `abs(load)` (`fe_fields.py:229`): correct for a cable that only pulls, wrong for a load that
can reverse. Fixes: an immediate guard in GPU-1, the real thing in GPU-2.

**F4. Colours on screen are not the legend's colours in the realistic look.** FE and effort colours pass through
lighting and ACES tone mapping (`looks.js:248`). Existing behaviour, kept. It matters for testing (pixel checks must
bypass lighting) and is offered as an option in GPU-3 ("legend-true colours").

**F5. `preserveDrawingBuffer: true` has a reason.** The self-tests read pixels (`polish.js:371`, `edge_check.js:21`,
`fe_check.js:19`) and the record and still tools capture the canvas. It becomes conditional, not deleted (PERF-3).

**F6. The scale answer will grow.** `POST /api/fe_fields/scale` returns, per field and per sample, an object with two
text strings. At 30 fields x 241 samples that is about 1.5 MB of JSON per slider move. Compact form in GPU-2.

---

## 2. Architecture

### 2.1 Data flow (per field, once) and per sample

```
once per field (on first use)                      per sample / per parameter change
----------------------------------------------     ----------------------------------------------
GET <case>.json, .u.f16 (+ _basis_i.stress.f16)     backend scales (already fetched per timeline):
  -> feU   Float32 attribute  (decoded once)           linear:        scale        -> uniform uFeScale
  -> feFlag Uint8 attribute   (0 value,1 nc,2 held)    superposition: weights[K]   -> uniform uFeW[K]
  -> basis RGBA16F data texture (raw f16 bits)       no buffer or texture upload, no per-vertex CPU work
  -> 64-bin histogram of u (outline contrast)        outlineLum from the histogram / probe set (O(64))
  -> 256-vertex probe set (superposition, tests)     legend text from the backend status, only if changed
```

### 2.2 GPU resources (uploaded once, kept while the field is cached)

| Resource | Type | Size at 200k vertices |
|---|---|---|
| `feU` | `BufferAttribute(Float32Array, 1)`, decoded once with the existing `decodeFloat16` | 0.8 MB |
| `feFlag` | `BufferAttribute(Uint8Array, 1)`, not normalised | 0.2 MB |
| basis tensors (superposition only) | `DataTexture(Uint16Array, W, H, RGBAFormat, HalfFloatType)`, `NearestFilter`, no mipmaps, `NoColorSpace`; two texels per (vertex, basis): `(sxx, syy, szz, 0)`, `(sxy, syz, szx, 0)` in MPa, raw half-float bits repacked once | 3.2 MB x K |
| colour table | one shared `DataTexture` 1001 x 1, `RGBAFormat` / `UnsignedByteType`, `colorSpace = SRGBColorSpace`, `LinearFilter`, clamp. Texel `i` = `effortColour(i / 1000)` computed with bands off | 4 kB, shared |

Why 1001 texels: every stop (multiples of 0.1) and every band centre of the 10-band scale (0.05, 0.15, ...) falls
exactly on a texel centre, so banded colours equal `effortColour()` to the last bit and continuous colours differ by
less than one 8-bit step. Why an sRGB texture: the GPU returns linear RGB, which is what the lighting code expects.
Why `feU` as Float32 and not half-float: the CPU needs the decoded array anyway (histogram, tests), 0.8 MB is nothing,
and it removes any doubt about raw-bits vs float conversion in `Float16BufferAttribute`.

Why a texture for the tensors and not attributes: WebGL2 guarantees only 16 vertex attributes; a cam may need many
basis cases (two loads x several wrap positions) and K x 2 attributes would hit the limit and need one shader per K.
With `texelFetch` by `gl_VertexID` one program serves any K up to `FE_KMAX` (8).

### 2.3 Shader (same patch on `MeshStandardMaterial` and `MeshLambertMaterial`)

Three string constants exported from `fe_stress.js` (`FE_VERT_PARS`, `FE_VERT_MAIN`, `FE_FRAG_PARS`, `FE_FRAG_MAIN`
below as one block each) so the lit materials and the test probes compile the **same text**.

Vertex, inserted after `#include <common>`:

```glsl
attribute float feFlag;                 // 0 value, 1 not converged, 2 held face (boundary-condition artefact)
varying float vFeU;
varying vec2 vFeMark;                   // x: not-converged influence, y: held-face influence
#if FE_MODE == 1
  attribute float feU;                  // baked u = vM / allowable at the reference load
  uniform float uFeScale;               // backend scale
#else
  uniform highp sampler2D uFeBasis;     // basis tensors, MPa
  uniform int uFeK;                     // basis cases in this field (<= FE_KMAX)
  uniform int uFeTexW;                  // texture width
  uniform float uFeW[FE_KMAX];          // backend weights
  uniform float uFeInvAllow;            // 1 / allowable_MPa (backend metadata)
#endif
```

Vertex, inserted after `#include <begin_vertex>`:

```glsl
#if FE_MODE == 1
  vFeU = feU * uFeScale;
#else
  vec3 sn = vec3(0.0), ss = vec3(0.0);  // normal and shear parts of sum_k w_k sigma_k
  int t0 = gl_VertexID * 2 * uFeK;
  for (int k = 0; k < FE_KMAX; k++) {
    if (k >= uFeK) break;
    int t = t0 + 2 * k;
    sn += uFeW[k] * texelFetch(uFeBasis, ivec2(t % uFeTexW, t / uFeTexW), 0).xyz;
    t += 1;
    ss += uFeW[k] * texelFetch(uFeBasis, ivec2(t % uFeTexW, t / uFeTexW), 0).xyz;
  }
  vec3 d = sn - sn.yzx;                 // (sxx-syy, syy-szz, szz-sxx)
  vFeU = sqrt(0.5 * dot(d, d) + 3.0 * dot(ss, ss)) * uFeInvAllow;
#endif
  vFeMark = vec2(feFlag == 1.0 ? 1.0 : 0.0, feFlag == 2.0 ? 1.0 : 0.0);
```

Fragment, inserted after `#include <common>`:

```glsl
uniform sampler2D uFeLut;               // 1001 x 1, sRGB texture, read as linear RGB
uniform float uFeBands;                 // 0 continuous (standalone viewer), 10 on the workstation
uniform vec3 uFeOver;                   // OVER_LIMIT, linear RGB
uniform vec3 uFeNc;                     // NOT_CONVERGED_COLOUR, linear RGB
uniform float uFeHeldDim;               // 0 off, up to 1: how far held-face areas fade to grey
varying float vFeU;
varying vec2 vFeMark;
vec3 feColour(float u) {
  if (u > 1.0) return uFeOver;
  float x = max(u, 0.0);
  if (uFeBands > 0.5) x = (min(uFeBands - 1.0, floor(x * uFeBands)) + 0.5) / uFeBands;
  return texture2D(uFeLut, vec2((x * 1000.0 + 0.5) / 1001.0, 0.5)).rgb;
}
```

Fragment, inserted after `#include <color_fragment>` (the same hook `effort.js` `addHatch` uses):

```glsl
  vec3 feCol = feColour(vFeU);
  if (vFeMark.y > 0.0) feCol = mix(feCol, vec3(0.35), uFeHeldDim);
  if (vFeMark.x > 0.0) feCol = uFeNc;
  diffuseColor.rgb = feCol;
```

Notes on the design:

- **Per-fragment evaluation.** `vFeU` is interpolated, the colour and the band are decided per pixel, so iso-bands are
  straight, crisp lines inside each triangle, as in an FE post-processor. The value is exactly the old one at every
  vertex.
- **Superposition is evaluated per vertex, then `u` is interpolated**, so a field whose weights equal the reference
  combination reproduces `.u.f16` exactly and both modes share the whole fragment stage. (Interpolating the six
  components and taking von Mises per pixel would differ from the linear mode inside triangles for no gain once
  FE-DMESH makes triangles small.)
- **"Baked (1.0x)" mode** always uses `FE_MODE 1` with `uFeScale = 1`, also for superposition fields (their `.u.f16`
  is the baked combination).
- **Not converged, no bleeding.** Rule: a pixel whose value has any contribution from a not-converged vertex is not a
  value. `vFeMark.x > 0.0` marks every triangle touching such a vertex, to its far edge. No value colour is ever
  mixed with magenta, and no singular number leaks into a neighbour's colour. On today's coarse meshes the marked
  area can be large; FE-DMESH shrinks it to the true spot. Non-finite values in a file are turned into flag 1 at
  load (the shader never sees NaN).
- **Held faces** use the same mechanism with flag 2 and a dim instead of a replacement: the hotspot stays visible,
  faded, and the legend keeps using `governing_peak`. Needs additive metadata (GPU-3).
- **Program count.** `material.defines = { ...material.defines, FE_MODE: 1 | 2, FE_KMAX: 8 }` (merge:
  `MeshStandardMaterial` already carries `{ STANDARD: "" }` and breaks without it) and
  `customProgramCacheKey = () => "px2-fe-1"`. At most four programs (two looks x two modes), compiled on first use.
  One material per `(part, look, mode)` as today (cheap objects, shared program), each holding its own uniform
  objects in `userData.fe` (the pattern `addHatch` already uses). Selection stays the emissive uniform.
- **Per sample**, for each FE part: write `uFeScale.value` or copy K floats into `uFeW.value`. Nothing else.
- Parts without a field are never touched by this code: they keep the effort (or material) material.

### 2.4 Outline contrast without a vertex loop

`looks.syncOutlines` reads `material.userData.outlineLum` (mean linear luminance of the part). Replace the per-vertex
sum by:

- **Linear fields:** at load, a 64-bin histogram of baked `u` over `[0, u_max]` plus the count of flagged vertices.
  Per sample: `lum = (sum_b H[b] * LUM[min(u_b * scale, over)] + n_nc * LUM_NC) / n`, with `LUM` a 1001-entry table
  of the colour table's luminance. 64 operations per part.
- **Superposition fields:** a fixed set of up to 256 evenly spread vertex indices; `u` is evaluated for those on the
  CPU from the decoded tensors and the same weights (display mapping, same status as the shader). The same probe set
  is the CPU reference the tests compare the GPU against.
- Add a small hysteresis (switch at 0.11 / 0.13 around `EDGE_SPLIT_LUM` 0.12) so an outline does not flicker when a
  part's mean sits on the threshold.

### 2.5 Appearance pipeline (who repaints what, when)

Today every sample runs the full chain. Split it by cause:

| Cause | Work |
|---|---|
| Look, selection, colour mode, effort mode, FE case or scaling mode, new answer, new field data (an *appearance signature* string changes) | Full path, as today: `looks.apply` -> `effort.paint` -> `fe.paint` (bind) |
| Sample index changes, signature unchanged | `effort.updateSample(i)`: only parts whose shown state changed get a colour / hatch write. `fe.updateSample(i)`: uniforms; re-bind a part only if its picked case changed (phase switch) |
| Cursor moves between two samples | nothing for colours |

`fe.paint()` keeps its signature and decides bind vs update itself, so GPU-1 does not depend on the viewer change.

---

## 3. Main-thread, DOM and draw-call plan

| Item | Fix |
|---|---|
| Double "frame" hook | `refreshEffort({ hooks: false })` from `setU()`; `setU` keeps its single `runHooks("frame")`. |
| Contour legend | Signature = sample-independent parts only (FE on, case, scaling mode, catalogue and data versions, status text, peak text). Build the HTML once per signature; per sample update the three text nodes (peak u, load text, status badge) only when their string changed. Listeners bound once on `#ws-contour` (delegation). |
| Legend, part tree, part panel | Each gets a signature and a visibility test (drawer open flag). Hidden: mark dirty, flush when the drawer opens. Tree: map `node -> li` built once, write only the tags that changed. Listeners by delegation. |
| `looks.apply` | Only on signature change. Cache `realKey` per part, cache the selected-part material per `(base, selected)` and dispose the previous one, reuse the background `Color`. |
| Input bursts | The timeline slider and scrub handlers store the wanted position and apply it once per animation frame. `setU()` itself stays synchronous (tests rely on it). |
| Overlays | Force arrows: one shared unit cylinder and one unit cone geometry, scaled per arrow; materials cached per colour and opacity; a pool per overlay that shows, moves and hides arrows. Labels: pooled elements, `innerHTML` written only when the text changed. Static overlays (grid, axes) get a signature and are built once. Protocol: an overlay definition may add `sync(ctx, api)` (pooled) or `signature(ctx)` (rebuild only when it changes); definitions with neither keep today's rebuild. |
| Shadows | The key light and the ground do not move with the camera: `renderer.shadowMap.autoUpdate = false`, `needsUpdate = true` only when a part pose or visibility changed. Orbiting then costs no shadow pass. Parts with a bounding sphere under 4 mm (washers, small screws) do not cast. |
| `preserveDrawingBuffer` | On only for the self-check, still and record URL flags; elsewhere off. Checks that read pixels render and read in the same task. |
| Outlines | P2, only if PERF-0 shows the phone is draw-call bound: the outlines of parts that never move (per the part map) merged into one `LineSegments` with a per-vertex colour/alpha attribute; a part's contrast flip or hide is a sub-range update. FE parts and moving parts keep their own lines. |
| Cache headers | `/web`: a `StaticFiles` subclass adding `Cache-Control: no-cache` (the browser revalidates with the ETag `StaticFiles` already sends, a 304 costs nothing locally). FE binaries and the GLB: URL carries a content hash (`?v=<glb_sha256[:12]>`), served `immutable`. |

---

## 4. Tasks

Order and parallelism (files chosen so parallel tasks do not touch the same file):

```
viewer line (viewer.js, looks.js, effort.js, workstation.js, overlays.js, polish.js, server.py):
  PERF-W2D -> PERF-0 -> PERF-1 -> PERF-3   (parked: PERF-2, after PERF-3 if released; PERF-4 not queued)
FE line (fe_stress.js, fe_check.js, test_fe_tex.py, fe_fields.py, service.py, cycle.js, tools/fe/twin.py):
  GPU-1 -> FE-LIVE -> FE-DMESH -> FE-MOVE -> GPU-MOVE   (parked: GPU-2 -> GPU-3)
last: PERF-5 (after PERF-3 and FE-DMESH)
beside both, measure only: SOLVE-PROF
```

FE-LIVE (added 12-06 evening, section 9) puts the FE scales inside the shot answer and sends an answer seen before
as kept bytes. It edits one line of `viewer.js` (line 1332), the only crossing between the two lines.

**Trimmed 12-06 evening** (Gabriel asked whether every task is still needed; decided from the measurements).
Eight tasks carry the goal of 15 FE parts shown live: PERF-W2D, PERF-0 (harness only), PERF-1, PERF-3, GPU-1,
FE-LIVE, FE-DMESH, PERF-5 (smaller), plus SOLVE-PROF, which only measures. Three are parked, each with the fact
that releases it:

| Parked | Why it can wait | Release it when |
|---|---|---|
| PERF-2 (overlays reused) | 2.8 ms of a 38 to 54 ms step today | PERF-5's handoff shows the overlay stage is more than a tenth of a step |
| GPU-2 (multi-load fields live) | no multi-load field exists; GPU-1 shows such a field at its baked load and says so | FE-CAM or a later study exports a field with `scaling.mode` `superposition` |
| GPU-3 (FE picture polish) | readability, not speed | Gabriel asks, or a real FE picture shows its red at a support instead of at the governing peak |

The two lines run side by side: one task of each line at a time, never two tasks of the same line. FE-DMESH comes
before GPU-2 because every FE part needs a true picture now, while multi-load fields do not exist yet (GPU-1's guard
covers them meanwhile). FE-DMESH and GPU-2 also wait for FE-CAM and FE-TRIG, which write fields and may edit the
exporter.

Every task: tier 2 unless noted, `needs_sw: false`, LF endings, no external URLs, browsers closed in a `finally`,
browser self-tests launched from PowerShell, handoff with `## Decisions` and the before/after numbers table. `tests`
lists stay short (named files), per the run's rule.

### P0

**PERF-W2D: the 2D workstation redraw** (added after the measurement of F1; card `run2/specs/PERF-W2D.md`)
- Files: `ws/sec2d.js`, `ws/mech.js`, `ws/section.js`, `viewer.js` (the one-hook-run fix only), `ws_v/a/a.js` (check
  entry), new `ws_v/a/w2d_check.js`, new `test_ws2d.py`.
- Work: hatch lines in one stroke; one "frame" hook run per `setU`; each 2D section redraws only when the values it
  reads changed.
- Acceptance: zero different pixels on every 2D canvas at 12 samples, after a theme switch and a resize; one hook
  run per step; hook time per step at least 60 % lower in the same run.
- Expected: script per step from 38-54 ms to about 15 ms on the PC; with the 3D drawing, from 15-20 to about 35-40
  frames per second.

**PERF-0: measure first (harness + baseline)**
- Files: new `px2_twin/web/3d/perf.js`, new `ws_v/a/perf_check.js`, new `test_perf.py`; `viewer.js` (timer marks
  only, no behaviour change); `ws_v/a/a.js` (the `?perfcheck=1` entry, next to `?fecheck=1`).
- Work: stage timers around `setU()`'s stages (animation, bolt, overlays, read-out, effort/FE, hooks split 3D vs
  workstation, render) and `drawNow()`; counters: "frame" hook calls per `setU`, DOM mutations per sample
  (`MutationObserver` on `#tree`, `#effort-legend`, `#effort-panel`, `#ws-contour`, `#labels`), GPU uploads (a spy
  on `gl.bufferData`, `bufferSubData`, `texImage2D`, `texSubImage2D`, on only under the check flag),
  `renderer.info` (calls, triangles, programs, geometries, textures).
- Scenarios, 60 sample steps each, desktop size and 375 px: colours off / effort / FE on with the real demo field.
  The **synthetic 20-part set** is built and measured by GPU-1 in `fe_check.js` (so PERF-0 and GPU-1 share no
  file) and joined to this harness in PERF-5.
- Acceptance: `docs/handoffs/PERF-0.md` with the ranked time table per scenario and the counter baseline
  (`perf_baseline.json`); `test_perf.py` asserts only that the harness runs and the counters are present; a short
  list "what this changes in the plan" if the ranking contradicts section 3.
- Tests: `tests/test_line_endings.py px2_twin/web/3d/test_perf.py px2_twin/web/3d/test_fe_tex.py`.

**GPU-1: FE colours on the GPU, linear fields**
- Files: `fe_stress.js`, `ws_v/a/fe_check.js`, `test_fe_tex.py`. Not `viewer.js`.
- First, before changing anything: the **synthetic set** in `fe_check.js` (CAD parts taken by falling vertex count
  until at least 20 parts and 100k vertices; each gets a generated field, `u` a fixed function of position, and
  three generated tensor bases; only under the check flag, labelled "synthetic test data", never "simulated"), and
  today's paint time on it: the "before" number.
- Work: sections 2.2-2.4 for `FE_MODE 1`: attributes built once per field, shared colour table, patched materials,
  per-sample uniform write, histogram outline luminance, flags for not-converged and non-finite values, bands and
  continuous by the `uFeBands` uniform (from `effortBands()`). Remove the `color` attribute path and
  `uToLinearRGB`'s per-vertex use. `lastPaintMs` stays as a number for the check but is no longer a signature
  input anywhere in this file. **Guard for F3:** a superposition field is shown in baked mode only, status
  "multi-load field: shown at its baked load (live view not built yet)", until GPU-2.
- Acceptance (all automated, section 5): GPU `u` equals `u_baked * scale` at **every** vertex within 1e-4 (vertex
  probe) at three scales; colour ramp equals `effortColour()` within 1/255 per channel in continuous and 10-band
  mode, red above 1.0, magenta for flag 1; zero FE-attributable uploads over 60 sample steps; FE programs <= 2 after
  both looks were shown; `fe.paint()` median under 0.05 ms per FE part at the demo field and under 0.2 ms total on a
  synthetic 20-field set; outline luminance within 0.02 of the exact per-vertex mean at five scales; all existing
  FE-TEX checks kept (legend, mirror part, cam keeps effort, stale, nonlinear, past yield); `test_va_edge.py`,
  `test_va_look.py`, `test_ws_v_a.py`, `test_effort.py` unchanged and passing.
- Tests: `tests/test_line_endings.py px2_twin/web/3d/test_fe_tex.py px2_twin/web/3d/ws_v/a/test_va_edge.py px2_twin/web/3d/test_effort.py`.

**PERF-1: main-thread fixes** (after PERF-0)
- Files: `viewer.js`, `looks.js`, `effort.js` (`updateSample`), `ws/workstation.js`, `api/server.py`,
  `test_perf.py`, a server test for the header.
- Work: section 3 rows 1-5 and the cache header; section 2.5.
- Acceptance (hard counters, from the PERF-0 harness): exactly one "frame" hook run per `setU`; with the drawers
  closed, zero DOM mutations in `#tree`, `#effort-legend`, `#effort-panel` over 60 sample steps and at most three
  text changes per step in `#ws-contour`; `looks.apply` calls = 0 over those steps; materials count
  (`renderer.info.memory` is geometries/textures only, so count through a `LookManager` counter) constant with a
  part selected; `GET /web/3d/viewer.js` carries `Cache-Control: no-cache` and a second request with the ETag
  answers 304; script time per sample step (everything but the render) reduced versus the PERF-0 baseline, number
  reported, with a floor of 30 % less in the "effort" scenario.
- Tests: `tests/test_line_endings.py px2_twin/web/3d/test_perf.py px2_twin/web/3d/test_twin11.py px2_twin/web/3d/ws_v/a/test_ws_v_a.py px2_twin/web/3d/test_effort.py`.

### P1

**GPU-2: multi-load superposition, end to end** (tier 3: touches the honesty guards)
- Files: `px2_twin/twin/fe_fields.py`, `api/server.py`, `tools/fe/twin.py` (metadata only), `fe_stress.js`,
  `fe_check.js`, `test_fe_tex.py`, `docs/fe/CALCULIX.md`.
- Backend work:
  1. True live peak. Per field, once: for the vertices not flagged, the K x K matrix
     `G_ij(v) = <s_i(v), s_j(v)>` under the von Mises product, divided by allowable squared. Then
     `u(v)^2 = w^T G(v) w`, so the peak over all vertices for all 241 samples is one small matrix product (no
     6-component sum per sample). `u_peak_live` and `past_yield` come from this, not from `u_ref * max(w)`.
  2. Weights: signed when the basis entry says `"signed": true`, else today's magnitude; a negative load on an
     unsigned basis gives status `ratio_drift` with a plain reason. Additive metadata `"tensor_order":
     ["xx","yy","zz","xy","yz","zx"]`, `"tensor_units": "MPa"`.
  3. The catalogue lists each basis file URL. A compact scale answer (`"compact": true`): per field, arrays
     `scale[]`, `weights[][]`, `status_code[]`, `u_peak_live[]` and one table of reason texts; the old form stays
     the default.
  4. Export self-check: von Mises of the reference combination of the exported tensors equals `.vm.f16` within
     0.5 % at every vertex (catches a wrong component grouping or a missing mirror).
- Viewer work: basis texture, `FE_MODE 2`, weights uniform, probe-set outline luminance; remove the GPU-1 guard.
- Acceptance: GPU `u` equals the CPU reference `vM(sum w_k s_k) / allowable` at every vertex within 2e-3 for three
  weight sets, including one with a changed ratio and one equal to the reference (which must equal `.u.f16`);
  weights `[1, 0, ..]`-style reference reproduces linear mode pixel for pixel on the ramp; backend peak equals a
  brute-force numpy peak on a generated two-basis field; a shifted ratio changes the picture (two probe vertices
  whose order of `u` swaps) and the status text says so; v1.1 files without tensors still load; zero uploads per
  sample; FE programs <= 4.
- Tests: `tests/test_line_endings.py px2_twin/web/3d/test_fe_tex.py px2_twin/twin/test_effort_timeline.py` plus the new backend test file.

**FE-DMESH: FE parts drawn on the FE mesh's own surface** (tier 3)
- Files: `tools/fe/twin.py`, `tools/fe` export-all, `px2_twin/twin/fe_fields.py` (catalogue), `fe_stress.js`
  (geometry swap), `fe_check.js`, tests, `docs/fe/CALCULIX.md`.
- Method (decided after running both, numbers in `fe_backend_reference.py`): the display mesh is the FE mesh's own
  boundary surface, `fe_surface()` in the reference file. Splitting the twin mesh's long edges was tried and
  rejected: 45,498 vertices at 3 mm on the demo plate, most in thin fans around holes, values still interpolated.
- Work: at export, per FE part and FE study (the surface depends on the study's mesh, so key it by `fe_key`):
  `fe_surface(tets of that body)` at two levels, `full` (each boundary face as 4 triangles on its 6 nodes) and
  `lite` (corner nodes only, a quarter of the triangles). Files, all additive, next to the field:
  `<case>.dmesh.json` (`fe_key`, counts per level, hashes, `mirror_y`), `.dmesh.pos.f32` (surface node positions
  in frame B, mirrored for mirror parts, corner nodes first so `lite` is a prefix), `.dmesh.full.u32` and
  `.dmesh.lite.u32` (triangles), `.dmesh.u.f16` (and `_basis_i.dmesh.stress.f16`): the **node values themselves**,
  no interpolation. `not_converged` and held regions are re-resolved on these vertices with the existing
  `_resolve_not_converged`. The v1.1 files (`.u.f16` on the twin vertices) are still written and still valid.
- Viewer: while FE colours are on, an FE part with a display mesh draws it instead of its twin geometry (same mesh
  object, so pose, selection and picking keep working); the display geometry stays indexed and is lit with
  `flatShading` (no normals needed; creased normals would un-index it, six times the vertices). Outline lines and
  the other colour modes keep the twin geometry. Level: `full` on desktop, `lite`
  when `isSmallScreen()` or a software renderer. Rigid parts only: a part deformed by `animate.js` (limbs) is
  refused with a plain status. No display mesh: the part is drawn on the twin vertices as today.
- Acceptance: demo part: surface share in triangles with an edge over 10 mm goes from 80 % (measured) to 0 (longest
  FE surface edge 1.98 mm, measured); display surface closed (no open edge) and its area within 0.1 % of the twin
  mesh's; display values equal the FE node values bit for bit after float16; the display peak inside the solve's peak window equals
  `governing_peak.fe_vm_MPa` (110.85 MPa on the demo, where the twin-vertex peak reads 108.03) if that node is on
  the surface, and the handoff says so if it is not; vertex probe passes
  on the display geometry; `export-all` stays idempotent and re-exports nothing when the FE key is unchanged;
  frame time with the display mesh within 1.15 x of without (same run).

**PERF-2: overlays without churn** (after PERF-1)
- Files: `overlays.js`, `viewer.js` (`overlayCtx` only if needed), `test_perf.py`.
- Acceptance: over 200 `setU` steps with all force overlays on, geometry and material allocations = 0 after
  warm-up (`renderer.info.memory.geometries` constant, a material counter constant), label elements created = 0,
  arrow positions and lengths equal to the old code's at five samples (numbers), existing overlay tests pass;
  overlay stage time from the harness reported, floor 70 % less than baseline.

**PERF-3: renderer** (after PERF-2)
- Files: `viewer.js`, `polish.js`, the checks that read pixels, `test_perf.py`, `test_twin11.py` if its numbers move.
- Work: shadow map on demand, small parts not casting, `preserveDrawingBuffer` conditional (section 3). First list
  every reader of the canvas and state how each still works.
- Acceptance: draw calls while orbiting a still pose drop by the shadow pass (expected about one third, exact
  number from the harness); a pose change still updates the shadow (pixel under a moved part changes); stills,
  record and all self-checks pass; frame time table before/after at desktop and 375 px.

### P2

**PERF-4: fewer draw calls (conditional).** Merged static outlines (section 3). Only queued if PERF-0 or the phone
report shows the frame is bound by draw calls. Acceptance: draw calls <= 60 % of the post-PERF-3 count, outline
pixels identical on the `test_va_edge.py` views, hidden and cut-away parts hide their lines.

**GPU-3: polish and the held-face mask.** (a) Band edges smoothed over one pixel with `fwidth` (off under the
check flag so pixel tests stay exact); optional thin iso-lines. (b) Additive metadata `bc_regions: [{kind: "held",
where, at_B, radius_mm, vertices}]` written by the exporter from the solve's held faces; viewer flag 2 and a
"dim support artefacts" toggle, default on, legend line "faded: held faces (model artefact)". (c) Option
"legend-true colours": FE colours drawn without tone mapping and with flat light, so a pixel equals its legend
swatch. A display choice for Gabriel, default unchanged. (d) Optional vertex-hash check of the loaded mesh against
`vertices_sha256`.

**PERF-5: regression gate and real-device numbers.** The counter gates of all tasks collected in `test_perf.py`
against `perf_baseline.json`; a headed real-GPU run script (`checks/perf_real.py`, PowerShell, not in the merge
suite) that plays the timeline for 10 s per scenario and writes frame-time percentiles; a `?perf=1` page mode that
shows the same numbers on screen so the phone can be measured by opening one link.

---

## 5. Test strategy

Principle: hard gates are **counters and exact numbers**, which do not depend on machine load. Times are gated only
as ratios inside one run; absolute times and real fps are reported, not gated (the headless browser draws with
SwiftShader on a busy PC, the suite already times out under load).

1. **Vertex probe (the value pipeline, every vertex).** The FE geometry drawn as points into an off-screen target
   with a probe material built from the same `FE_VERT_*` text; each vertex lands in its own pixel
   (`gl_Position` from `gl_VertexID`, `gl_PointSize = 1.0`, no MSAA) and writes `u` packed into 24 bits of RGBA8
   (`u / 4`), so no float render target is needed. Read back, compare with the CPU reference for all vertices:
   linear `decode(u.f16) * scale`; superposition from the decoded tensors. This replaces today's
   `geometry.attributes.color` readback.
2. **Ramp probe (the colour function).** A quad where `u` runs from -0.1 to 1.3 across 1400 pixels, fragment built
   from the same `FE_FRAG_*` text, output encoded to sRGB by a four-line function in the probe (no dependence on
   tone mapping or on the renderer's output setting). Compare each pixel with `effortColour(u)`, continuous and 10
   bands; pixels within one pixel of a band edge excluded; plus flag 1 and flag 2 rows.
3. **Wiring.** On the real material: `defines`, the uniform values equal the backend scale or weights for the
   shown sample, the compiled fragment text contains `FE_FRAG_MAIN`, program count, attribute `version` unchanged
   across sample steps.
4. **Zero uploads.** The GL spy from PERF-0, compared between the same sample sweep with FE off and FE on: equal
   counts. (Limb deformation uploads exist in both, so the difference is the FE cost.)
5. **One integration pixel.** Engineering look, check flag forcing flat light on the FE material: the pixel at the
   projected governing-peak vertex is the expected band colour within 3/255. Guards against "probes pass, screen
   wrong".
6. **Backend.** Brute-force numpy references for the peak and the weights; export self-check of the tensors.
7. **Timing, ratios only.** Same run: FE-on sample step <= 1.15 x FE-off (median of 30, after warm-up).
8. **Real fps** (PERF-5): reported for the PC's GPU and for the phone; targets in section 7.

## 6. Pitfalls

- **Colour space.** `ColorManagement` is on in r170: `new THREE.Color("#e8112d")` already holds linear values, pass
  `.r .g .b` to the `vec3` uniforms as they are. The colour table must be an sRGB **texture** (never pre-converted
  bytes in a linear texture: 8 bits are too coarse in the dark purple end). The basis texture must be
  `NoColorSpace`. Probes write to a linear target and encode themselves.
- **Tone mapping.** In the realistic look the screen colour is not the legend colour (F4). Never gate a screen
  pixel in that look.
- **WebGL1.** Not a case: r170 has no WebGL1 renderer. Do not write a fallback.
- **float16.** Half floats carry about three digits: fine for `u`, and for tensors the worst case is a
  near-cancelling combination, where the absolute error stays about 5e-4 of the largest term (hence the 2e-3 test
  tolerance). NaN and Inf are converted to flags on the CPU at load. Do not hand decoded floats to
  `Float16BufferAttribute`, and do not hand raw bits to a Float32 attribute.
- **`gl_VertexID`** is the index value for indexed geometry, which is what the field order is ("GLB primitive
  order"). It breaks if an FE part is merged, batched, de-indexed or reordered: FE parts are excluded from PERF-4,
  and the vertex count check stays. A GLB node with several primitives loads as several meshes: keep refusing a
  count mismatch as "stale".
- **Shared buffers.** The outline geometry shares the part's position attribute object (`looks.js:197`); the
  display-mesh swap must not replace that object on the base geometry. The viewer clones each geometry at load
  (`viewer.js:292`), so attributes are per part; mirrored parts have their own field files.
- **Interpolating flags.** Never threshold at 0.5 and never mix magenta with a value colour: use "> 0" (section 2.3).
- **Uniform arrays and ints.** `uFeW` is a `Float32Array(FE_KMAX)` updated in place; `uFeK` and `uFeTexW` are
  integer uniforms. Changing `defines` after first use forces a recompile: use one material per mode instead.
- **Shadow pass.** It uses Three's own depth material, so the FE patch never runs there; nothing to do, but the
  on-demand shadow update (PERF-3) must be triggered by pose and visibility changes, including a display-mesh swap.
- **SwiftShader.** Supports WebGL2, half-float textures and `texelFetch`; it is slow and its timing follows the
  PC's load. Probes avoid float render targets and MSAA. Launch from PowerShell, close the browser in a `finally`.
- **Synthetic data** must never reach a normal page load or carry the "simulated" label.
- **Run hygiene.** `viewer.js` is touched by PERF-0, PERF-1, PERF-2, PERF-3 in sequence, never in parallel;
  GPU-1, FE-DMESH, GPU-2, GPU-3 stay inside `fe_stress.js`, the FE check files and the backend, also in sequence.
  A task that finds it needs a file of the other line stops and says so instead of editing it.

## 7. Targets

| Quantity | Today (from code, to be measured in PERF-0) | Target | Gate |
|---|---|---|---|
| FE cost per sample, 1 part (2.7k vertices) | loop + 32 kB upload | <= 0.05 ms, 0 uploads | hard (counter + ratio) |
| FE cost per sample, 20 parts / 100k vertices | about 100k colour look-ups + 1.2 MB upload | <= 0.2 ms, 0 uploads | hard |
| "frame" hook runs per sample change | 2 | 1 | hard |
| DOM mutations per sample, drawers closed | full rebuild of legend, tree tags, contour | 0 in hidden panels, <= 3 text changes in the contour box | hard |
| Allocations per `setU` in overlays | every arrow, label, grid | 0 | hard |
| Draw calls, orbiting a still pose | about 650 (estimate) | about 430 after PERF-3; about 260 after PERF-4 | counter, numbers fixed by PERF-0 |
| FE shader programs | n/a | <= 4 | hard |
| Frame time, playback, desktop GPU, synthetic 20 parts | unknown | p95 <= 16.7 ms (60 fps) | reported (PERF-5) |
| Frame time, playback, integrated GPU and phone | unknown | p95 <= 33 ms (30 fps) | reported (PERF-5) |
| FE on vs off, same headless run | unknown | <= 1.15 x | ratio gate |
| 15 FE parts, 40,000 vertices each: cost of a sample change | 53.6 ms + 7.2 MB re-sent (measured, today's method) | 0 uploads, frame <= 5 ms on the desktop card (measured: about 2 ms) | hard (uploads), reported (ms) |
| Setting seen before: wait until the page has shot answer and FE scales | about 800 ms (525 + 71 + 207, measured) | one request, at least 3 x faster in the same run | ratio gate (FE-LIVE) |
| Setting never solved | 9 to 10 s (measured, busy PC) | not in this plan: SOLVE-PROF measures and proposes | none yet |

## 8. Choices left open

1. **Legend-true colours** (GPU-3 c): a look decision for Gabriel, default unchanged.
2. **PERF-4** is queued only on evidence.
3. **Phone detail level** for FE parts (`lite` proposed): to be confirmed by the phone numbers of PERF-5.

## 9. Fifteen FE parts shown live (Gabriel's goal, 12-06 evening): the budget, measured

Gabriel: "The goal is to have like 15 FEA parts displaying live." The coordinator ran the design at that size on
the live page (RTX 3060 Laptop, 1920 x 1080, 4x MSAA, two FE workers busy). 15 parts on FE surfaces are 600,000
vertices and 1.19 million triangles, with three load cases each.

**Drawing is solved by the design as it stands.**

| Quantity | Today's method on the same parts | The plan's method |
|---|---|---|
| Cost of a sample change | 53.6 ms on the CPU + 7.2 MB re-sent (single-load only) | one number per part: below the timer's resolution, 0 bytes |
| One frame, 15 parts (12 single-load, 3 multi-load) | n/a | 1.7 to 2.5 ms median, 3.3 to 4.9 ms 95th percentile |
| One frame, all 15 multi-load with 8 bases | n/a | 3.2 ms |
| One frame, 30 parts | n/a | 2.1 to 2.8 ms |
| One frame, 15 parts at `lite` (10,000 vertices) | n/a | 1.3 to 2.0 ms |
| Shadow-style depth pass, 15 fine parts | n/a | 0.9 ms |
| Changing load case (latched to shot) | n/a | 0 uploads after the first visit; first visit 80 kB per part once |
| Graphics memory | 14 MB + 7 MB of colours | 22 MB with three cases per part |

**What the size exposed, and where each is fixed.**

| Finding (measured) | Fix | Task |
|---|---|---|
| A setting seen before takes about 800 ms to arrive: the server compresses 9.9 MB again at every request (400 ms), parses its own answer again for the FE scales (135 ms), in two requests | scales inside the shot answer, computed once; the answer kept compressed | FE-LIVE |
| FE scale answer for 15 fields: 914 kB | lossless transpose: 140 kB, 19 kB on the wire | FE-LIVE |
| Three load cases per part would mean three copies of each mesh (1 MB each) and a geometry swap at every phase change | mesh files named by content and shared; a case is one 80 kB value array; the switch is an attribute swap | FE-DMESH |
| A click would test 1.19 million triangles: 26 to 39 ms | pick on the CAD mesh: 1 to 2 ms, same hit point | FE-DMESH |
| 15 parts are about 90 files asked for again at every reload; 23 MB at `full` | content keys in the URLs (never asked twice); 16-bit triangles (halves them); `lite` downloads a prefix | FE-LIVE, FE-DMESH |
| A never-solved setting takes 9 to 10 s in the solver | not known yet where the time goes | SOLVE-PROF (measure only) |

Not measured: an integrated graphics chip and the phone (PERF-5's "Measure" button), and the real FE shader on
15 real fields (they do not exist yet: the 15-part test uses generated fields).

Code written and run for this section: `docs/fe/twin_gpu/fe_live_reference.py` and `fe_live_reference.js`.

## 10. A load that moves: stress that follows the carriage pins (Gabriel, 12-06 night)

Gabriel: "For components like the slotted plates, I want to have the colors not just be scaled by force, but
animated by time, to show the carriage's effect on different spots as it slides in the long groove."

Scaling one solve cannot do that: the picture keeps its shape and only gets stronger. The method (full text in
`run2/specs/GPU-MOVE.md`): FE solves a unit load at many positions along the pin's path; each vertex keeps its
**influence line** (its stress as a function of where the load is) on the graphics card, as a coarse line plus a
fine window near the path; a time step sends two numbers per pin (where, how strong). Front and rear pin, both slot
walls and a load that does not move all sit on one station axis, so one mechanism covers the whole plate.

| Measured (prototype plate, then the live page) | |
|---|---|
| Blending whole solutions between positions 4 / 8 mm apart | wrong by 0.24 / 0.36 of the peak: rejected |
| Global shape modes, 8 / 64 modes | wrong by 0.32 / 0.05: rejected |
| Two levels (coarse line + fine window) | 3.9 times smaller than every position, error 0.0085 at the solved positions |
| Graphics card against the Python decoder, every vertex, four load sets | within 3e-7 |
| 300 frames with the pins moving | 0 uploads, 0 shader compiles |
| Four parts of 40,000 vertices with two moving pins each, 1920 x 1080 | 1.9 to 2.2 ms per frame, the same as plain scaling |
| Textures for a 40,000-vertex plate, path of 169 positions | 21 MB at `full`, about 5 MB at `lite`; the mirrored plate shares them |

Two tasks at the end of the FE line: **FE-MOVE** (the FE solves on Winder, the export, the backend values per
sample) and **GPU-MOVE** (the shader mode and the checks). The solves are the long part: on the order of 80
positions per path and up to four paths for the mid plate. Not verified: the real plate (no moving-load solves
exist yet), an integrated graphics chip, the phone.

Code written and run for this section: `docs/fe/twin_gpu/fe_moving_prototype.py`, `fe_moving_reference.py`,
`fe_moving_reference.js`.

---

## Appendix A. Reference code, written and run (2026-12-06)

Two files in `docs/fe/twin_gpu/`. **Agents start from this code.** A change to the shader text or
to a probe must be justified in the handoff and must keep the numbers below.

### A.1 `fe_gpu_reference.js` (GPU-1, GPU-2, the FE check)

Run as one script in the console of the live workstation page (`/web/3d/ws.html?build=p2_pick`), Three r170, on the
PC's NVIDIA RTX 3060. It contains, ready to move into `fe_stress.js` and `fe_check.js`: the four shader blocks,
`makeLut()`, `feUniforms()`, `patchFe(material, mode)`, `basisTexture()`, `vertexProbe()`, `rampProbe()`, and the
self-test that produced:

| Check | Result |
|---|---|
| Linear: GPU `u` vs `u_baked * 1.37`, all 2,684 vertices of the demo part | max error 1.8e-7 |
| Superposition: K = 3 random tensors, weights `[0.7, -0.3, 1.2]` (one negative), vs CPU von Mises | max error 4.4e-7 |
| Colour ramp vs `effortColour()`, continuous | worst channel 1 / 255, no pixel beyond |
| Colour ramp vs `effortColour()`, 10 bands | 0 / 255 (exact) |
| Not-converged flag | (255, 0, 255) |
| Lit materials: Standard and Lambert, modes 1 and 2 | 0 shader errors, 5 materials share 4 programs |
| 300 renders with a new scale and new weights each | 0 `bufferData`, 0 `texImage2D`, 0 `compileShader` |

Not covered by that run: SwiftShader (the headless test browser), a phone, an integrated GPU. GPU-1's first step is
to run the same script headless and report.

### A.2 `fe_backend_reference.py` (GPU-2, FE-DMESH)

Run with the project's Python. `gram()` + `peak_u()`: the exact peak of a multi-load field for 241 samples x 50,000
vertices in 81 ms (26 ms once per field to prepare), equal to brute force within 1.1e-7. `fe_surface()`: the demo
study's outer surface in 0.26 s: 39,768 vertices and 79,584 triangles at `full`, closed, mid-side nodes exactly at
their edge middles (so the face table is right for this solver's node order).

### A.3 Not run yet (small, written here so nobody has to invent them)

How `FEStressView.paint()` decides between binding and updating (GPU-1). `bound` is a `Map(node -> record)`:

```js
// for each part that has a field (iterate this.feParts, built in setCatalog; not all 214 parts)
const sum = this.pickSummary(p.node, payload, sampleIdx);
const fd = this.data.get(sum.id);                       // { meta, u, flags, attrU, attrFlag, hist, basis? }, built once
const mode = this.scaleMode === "live" && sum.scaling?.mode === "superposition" && fd.basis ? 2 : 1;
const key = `${p.node}|${look}|${mode}`;
let m = this.mats.get(key);
if (!m) this.mats.set(key, (m = patchFe(newBaseMaterial(look), mode)));   // same constructor arguments as today
const b = this.bound.get(p.node);
if (!b || b.fieldId !== sum.id || b.geometry !== p.mesh.geometry) {       // bind: first time, or the case changed
  p.mesh.geometry.setAttribute("feU", fd.attrU);                          // attribute objects are created once per field:
  p.mesh.geometry.setAttribute("feFlag", fd.attrFlag);                    // re-attaching one uploads nothing
  this.bound.set(p.node, { fieldId: sum.id, geometry: p.mesh.geometry });
}
if (p.mesh.material !== m) p.mesh.material = m;                           // looks.apply resets it until PERF-1
const U = m.userData.fe, sc = this.scaleFor(sum, sampleIdx);
U.uFeBands.value = effortBands();
if (mode === 1) U.uFeScale.value = Number.isFinite(sc.scale) ? sc.scale : 1;
else { U.uFeBasis.value = fd.basis.tex; U.uFeK.value = fd.basis.K; U.uFeTexW.value = fd.basis.W;
       U.uFeInvAllow.value = 1 / sum.allowable_MPa; U.uFeW.value.fill(0); U.uFeW.value.set(sc.weights); }
m.userData.outlineLum = mode === 1 ? lumFromHist(fd.hist, U.uFeScale.value) : lumFromProbes(fd, sc.weights, sum.allowable_MPa);
```

Outline luminance from a histogram (linear fields), built once per field, 64 operations per sample:

```js
const LUM = new Float32Array(1002);        // linear luminance of the colour table; LUM[1001] = over-limit red
// fill once: for i in 0..1000: c = new THREE.Color(effortColour(i / 1000)) with bands off; LUM[i] = 0.2126*c.r + 0.7152*c.g + 0.0722*c.b
function buildHist(u, flags) {             // once per field
  let uMax = 0, nFlag = 0; for (let v = 0; v < u.length; v++) { if (flags[v] === 1) nFlag++; else if (u[v] > uMax) uMax = u[v]; }
  const H = new Uint32Array(64);
  for (let v = 0; v < u.length; v++) if (flags[v] !== 1) H[Math.min(63, Math.floor((u[v] / (uMax || 1)) * 64))]++;
  return { H, uMax, nFlag, n: u.length };
}
function lumFromHist(h, scale) {           // per sample
  let s = h.nFlag * LUM_NC;                // luminance of the not-converged magenta
  for (let b = 0; b < 64; b++) { if (!h.H[b]) continue; const x = ((b + 0.5) / 64) * h.uMax * scale;
    s += h.H[b] * LUM[x > 1 ? 1001 : Math.round(Math.max(0, x) * 1000)]; }
  return s / h.n;
}
```

`lumFromProbes`: the same mean over up to 256 evenly spaced vertex indices, with `u` from the decoded tensors and the
weights (the CPU loop of the self-test's step 2, restricted to those indices).
