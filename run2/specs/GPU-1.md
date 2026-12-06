# Spec for GPU-1: FE stress colours computed on the graphics card (single-load fields)

Added 2026-12-06 by the coordinator. Part of the TWIN-GPU plan (`run2/specs/TWIN-GPU.md`, read sections 1 (F3, F4),
2, 5, 6 and appendix A first).

### Why
Today `FEStressView.paint()` (`px2_twin/web/3d/fe_stress.js:221-306`) recolours every vertex on the CPU and re-sends
the whole colour buffer at every sample. FE parts will soon carry 10k to 40k vertices each. After this task the
values are sent to the graphics card once per field, and a sample change writes one number per part.

### The code already exists
`docs/fe/twin_gpu/fe_gpu_reference.js` holds the shader text, `makeLut`, `feUniforms`, `patchFe`, `basisTexture`,
`vertexProbe`, `rampProbe` and a self-test. It was run on the live page on the PC's graphics card and passed (numbers
in its header). **Copy it. Do not rewrite the shader or the probes.** If you believe a line must change, say why in
the handoff and show the self-test numbers again.

### Work
0. Run the reference self-test in the headless test browser (SwiftShader), the way `test_fe_tex.py` starts the
   browser (from PowerShell). Report its numbers. If a check fails there, find out why before going on, and say it.
1. Before changing `fe_stress.js`: in `ws_v/a/fe_check.js` add the synthetic set: CAD parts taken by falling vertex
   count until there are at least 20 parts and at least 100k vertices in total. Each gets a generated field: `u` a
   fixed function of the vertex position (for instance `0.5 + 0.45 * sin(x / 7) * cos(z / 5)`, a few values above
   1.0, a few flagged) and three generated tensor bases (kept for GPU-2). It exists only under the check flag, its
   label is "synthetic test data", never "simulated". Measure today's `paint()` time on it: the "before" number.
2. Move into `fe_stress.js` (exported): the four `FE_*` strings, `FE_KMAX`, `makeLut` (one shared texture, made on
   first use), `feUniforms`, `patchFe`, `basisTexture`. Move `vertexProbe` and `rampProbe` into `fe_check.js`.
3. Field record, built once when a field arrives (`ensureFieldData`) and by a new public
   `addField(summary, meta, u, flags, bases = null)` used by the synthetic set:
   `{ meta, u: Float32Array, flags: Uint8Array, attrU, attrFlag, hist }`. `flags[v] = 1` for every vertex listed in
   `meta.not_converged` and for every non-finite value (then `u[v] = 0`); `attrU = new BufferAttribute(u, 1)`,
   `attrFlag = new BufferAttribute(flags, 1)`; `hist = buildHist(u, flags)` (plan appendix A.3).
4. `paint()` keeps its signature and its `state` output. Inside, the bind-or-update logic of plan appendix A.3:
   loop only over parts that have a field (a list built in `setCatalog`), one material per `(part, look, mode)`
   made by `patchFe` on the same base materials as today, attributes attached once, then per sample only
   `uFeScale.value`, `uFeBands.value = effortBands()` and `userData.outlineLum = lumFromHist(...)`. Selection stays
   the emissive setting. Delete the `color` attribute path and the per-vertex loop; `uToLinearRGB` may stay as an
   exported helper for tests only.
5. Guard for multi-load fields (plan F3): a field with `scaling.mode === "superposition"` is drawn from its baked
   `.u.f16` with scale 1 whatever the scaling switch says, and its status reads "multi-load field: shown at its
   baked load (live view not built yet)". GPU-2 removes this guard.
6. `fe_check.js`: replace the `geometry.attributes.color` read-backs by the probes. Keep every other check
   (legend, mirror part, cam keeps its effort colour, outlines, stale, nonlinear, past yield). For the
   not-converged test set `fd.flags[0] = 1; fd.attrFlag.needsUpdate = true` (an upload in a test is fine).

### Do not
- Touch `viewer.js`, `looks.js`, `effort.js`, `ws/workstation.js`, `overlays.js`: PERF-0 and PERF-1 own them, and
  `paint()`'s unchanged signature means you do not need them. `workstation.js` still reads `fe.lastPaintMs`: keep
  the property.
- Change the field file format, the API, the colours, the legend texts.
- Put any stress formula in page code outside the shader text.

### Checks (in `fe_check.js`, asserted by `test_fe_tex.py`, numbers only)
- Vertex probe: the graphics card's `u` equals `u_baked * scale` at every vertex of the demo part within 1e-4, at
  scale 1.0 (baked), the live scale of a draw sample, and 2.5.
- Ramp probe: equal to `effortColour(u)` within 1/255 per channel, continuous and 10 bands; red above 1.0; magenta
  for flag 1. Pixels within one pixel of a band edge are skipped.
- No upload: with the GL counters of the reference self-test, 60 sample steps with FE on make the same number of
  `bufferData`, `bufferSubData` and `texImage2D` calls as the same 60 steps with FE off.
- At most 2 new shader programs after both looks were shown.
- `paint()` time: median under 0.05 ms per FE part on the demo field; under 0.2 ms in total on the synthetic set;
  both next to their "before" numbers.
- Outline contrast: `lumFromHist` within 0.02 of the exact mean luminance over all vertices at five scales.
- One screen pixel: engineering look, check flag giving the FE material flat light: the pixel at the projected
  governing-peak vertex has the expected band colour within 3/255.
- `ws_v/a/test_va_edge.py`, `ws_v/a/test_va_look.py`, `ws_v/a/test_ws_v_a.py`, `test_effort.py` pass unchanged.

### Output
`docs/handoffs/GPU-1.md`: plain summary; the headless self-test numbers; before/after table (demo field and
synthetic set); what is not verified (a phone, an integrated graphics chip); `## Decisions`.
