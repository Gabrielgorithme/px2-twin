# Spec for GPU-2: multi-load fields shown live and judged correctly (superposition, end to end)

Added 2026-12-06 by the coordinator. Part of the TWIN-GPU plan (`run2/specs/TWIN-GPU.md`, read sections 1 (F3, F6),
2.2 to 2.4, 5, 6 and appendix A). Needs GPU-1 and FE-DMESH merged, FE-CAM and FE-TRIG finished.

### Why
A part loaded by several forces whose ratio changes (a cam: string and cable) cannot be scaled by one number. The
field then stores one stress tensor set per unit load ("basis"), and the live stress is their weighted sum. Today
this is wrong in two places:
- `px2_twin/twin/fe_fields.py:242-243` reports `scale = max(weights)` and `u_peak_live = u_ref * max(weights)`. That
  is the true peak only when the load ratio has not moved. The "past yield" guard is built on it.
- The viewer ignores the weights (GPU-1 put a guard there: such a field is shown baked).

### The code already exists
- `docs/fe/twin_gpu/fe_gpu_reference.js`: shader mode 2, `basisTexture`, the vertex probe and a CPU reference loop,
  run with three bases and a negative weight: error 4.4e-7.
- `docs/fe/twin_gpu/fe_backend_reference.py`: `gram()` and `peak_u()`, the exact peak for 241 samples x 50,000
  vertices in about 80 ms, equal to brute force within 1.1e-7.
Copy them.

### Work, backend (`px2_twin/twin/fe_fields.py`, `px2_twin/api/server.py`, `tools/fe/twin.py` metadata only)
1. True live peak: per superposition field, load the basis tensors once (cache by file hash), drop the
   not-converged vertices (and held-face vertices when the field lists them), build `gram()`. For every sample
   `u_peak_live = peak_u(...)`; `past_yield` and the reason text come from that number. Remove the
   `u_ref * max(weights)` shortcut. Use the display-mesh tensors when the field has a display mesh, else the twin
   vertex tensors. `scale` stays in the answer for old readers, documented as "largest weight, not a peak factor".
2. Weights: a basis entry may say `"signed": true`; then the weight keeps the load's sign. Without it the weight is
   the magnitude as today, and a negative load on such a basis gives status `ratio_drift` with the reason
   "load direction reversed: field not valid for this sample".
3. Additive field metadata written by the exporter: `"tensor_order": ["xx","yy","zz","xy","yz","zx"]`,
   `"tensor_units": "MPa"`. Export self-check: von Mises of the reference combination of the exported tensors
   equals the exported `vm` within 0.5 % at every vertex (catches a wrong grouping or a missed mirror).
4. The catalogue lists each basis file's URL (with FE-LIVE's `?k=`). The compact answer is no longer this task's:
   FE-LIVE put the scales inside the shot answer as a lossless transpose of what `evaluate_field_scale` returns,
   computed once per setting. So the true peak of step 1 reaches the page with no further change; check it does
   (`weights` arrives as a column, `u_peak_live` is the new number).
   Call `peak_u` **once per field with the weight rows of all samples** (one call: about 80 ms for 241 samples x
   50,000 vertices), not once per sample; `compute_fe_scales` prepares it and hands each sample its number.

### Work, viewer (`fe_stress.js`, `ws_v/a/fe_check.js`)
5. On arrival of a superposition field: fetch the basis files, pack the raw half-float bits with `basisTexture`
   (see the comment in the reference on copying bits instead of converting), keep the decoded tensors of up to 256
   evenly spaced vertices for the outline contrast and the tests.
6. `paint()`: mode 2 as in plan appendix A.3; remove GPU-1's guard. "Baked (1.0x)" still uses mode 1 and `.u.f16`.
7. (Done by FE-LIVE: the page already reads the scales from the shot answer. Nothing to do here.)

### Do not
- Compute a stress, a peak or a status in page code. The page shows `u_peak_live` and the status the server sent.
- Touch `viewer.js`, `looks.js`, `effort.js`, `workstation.js`, `overlays.js`.

### Checks (numbers only)
- Backend: `peak_u` equals a brute-force numpy peak on a generated two-basis field for 50 random weight pairs
  within 1e-5; a ratio change that moves the peak to another vertex is found (test built so that it does);
  a signed and an unsigned basis behave as written in step 2; a v1.1 field without tensors answers as before.
- Viewer, vertex probe: the graphics card's `u` equals the CPU reference at every vertex within 2e-3 for three
  weight sets: the reference combination (which must also equal `.u.f16` within 2e-3), a changed ratio, and one
  with a zero weight.
- A changed ratio changes the picture: two probe vertices whose order of `u` swaps between two weight sets.
- No upload per sample (GL counters), at most 4 FE shader programs in total.
- The `fe_scales` block of the shot answer expands to the same numbers as the old endpoint for a multi-load field
  (extend `tests/test_fe_live.py`); a second request of the same setting calls `peak_u` zero times (counted).
- `test_fe_tex.py` and `px2_twin/twin/test_effort_timeline.py` pass.

### Output
`docs/handoffs/GPU-2.md`: what a multi-load field must contain to work (for FE-CAM's successor); the checks' numbers;
`## Decisions`. `docs/fe/CALCULIX.md`: the `signed` flag, the tensor order, the compact answer.
