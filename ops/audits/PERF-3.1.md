# Audit PERF-3 #1 — PASS-WITH-NOTES
Run 2, 2026-12-07T07:23:04+01:00, branch `run2/PERF-3`.

Audited branch `run2/PERF-3` (`b726f7ba`, 5 files changed) against `main`, `run2/specs/PERF-3.md`, `run2/specs/TWIN-GPU.md`, `docs/handoffs/PERF-0.md`, `docs/handoffs/PERF-1.md`, and `run2/DESIGN_LOCK.md`.

### Verification Summary
- **Protected & forbidden files:** None touched (`run2/`, `CLAUDE.md`, `.gitattributes`, `ops/`, `fe_stress.js`, `ws_v/a/fe_check.js`, `test_fe_tex.py` are all unmodified). Renderer AA rule, pixel-ratio cap, output colour space, and tone mapping in [viewer.js](file:///C:/PX2work/wt2/w3/px2_twin/web/3d/viewer.js#L105-L148) are unchanged.
- **On-demand shadows:** [polish.js](file:///C:/PX2work/wt2/w3/px2_twin/web/3d/polish.js#L185-L222) sets `renderer.shadowMap.autoUpdate = false` unconditionally and flags `needsUpdate = true` on initial setup and in `stage.fit()`. [viewer.js](file:///C:/PX2work/wt2/w3/px2_twin/web/3d/viewer.js#L139-L184) wires `shadowDirty()` to `loadGeometry`, `loadPartMap`, `setPartVisible` (tree checkboxes, `?hide=`, `setCutaway`), `setLook`, `setU`, `applyPayload`, and a per-part `p._shadowGeom !== p.mesh.geometry` check in `drawNow()` for future `FE-DMESH` swaps, while leaving orbit/zoom/pan/resize/camera-only moves clean.
- **Independent GLB & shadow-opacity sanity checks:**
  - Directly parsed `px2_twin/web/3d/meshes/px2_2026-12-04/px2.glb` (214 meshes, all unscaled in frame B mm): confirmed exactly `30` parts with Three.js bounding-sphere radius `< 4 mm`, `1` hidden CAD string (`LoadSecondaryString^PX2#1`, `>> 4 mm`), leaving `183` visible shadow casters (`213 - 30`). Top 5 largest omitted radii match [PERF-3.md](file:///C:/PX2work/wt2/w3/docs/handoffs/PERF-3.md#L67-L72) to 4 decimal places (`3.7828`, `3.6401`, `3.6056`, `3.5668`, `3.5200 mm`), and the smallest kept part is `3x7.5 Dowel#1` at `4.0389 mm`.
  - Checked the ground shadow pixel delta in [PERF-3.md](file:///C:/PX2work/wt2/w3/docs/handoffs/PERF-3.md#L114-L118): in `realistic` look (`ShadowMaterial` opacity `0.30` in [polish.js](file:///C:/PX2work/wt2/w3/px2_twin/web/3d/polish.js#L225)), unshadowed ground RGB `[233, 236, 239]` darkened by `30 %` yields `[163.1, 165.2, 167.3]` vs measured `[163, 165, 167]` (diff `72`), confirming the pixel check measures the true shadow pass.
- **Conditional `preserveDrawingBuffer` & canvas readers:** Scanned all non-vendor files under `px2_twin/web/` for `readPixels`, `toDataURL`, `captureStream`, `getImageData`, `captureScreenshot`, and URL query flags. All check/still/record flags (`selftest`, `vacheck`, `lookcheck`, `themecheck`, `edgecheck`, `fecheck`, `w2dcheck`, `perfcheck`, `perf`, `still`, `record`, `grab`) are covered in [viewer.js](file:///C:/PX2work/wt2/w3/px2_twin/web/3d/viewer.js#L106-L120).
- **Tests & decisions:** No existing assertions in [test_perf.py](file:///C:/PX2work/wt2/w3/px2_twin/web/3d/test_perf.py) or [perf_check.js](file:///C:/PX2work/wt2/w3/px2_twin/web/3d/ws_v/a/perf_check.js) were weakened; 15 new assertions cover the PERF-3 acceptance criteria. All three choices in `## Decisions` are sound and least disruptive under `DESIGN_LOCK.md` section 0.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "px2_twin/web/3d/ws_v/b/stills_b.py (unused variation B capture script, same PX2V.draw() + CDP Page.captureScreenshot pattern) is not listed in the canvas-readers table in docs/handoffs/PERF-3.md.",
    "In docs/handoffs/PERF-3.md's Desktop timings table, the 'before' render_finish figures were approximated by subtracting PERF-1.md's whole_step and script_part medians/p95s (median(A+B) != median(A)+median(B) within ~1 ms; immaterial).",
    "At 3.5200 mm (5th largest omitted part), three washer instances tie (MirrorM4 Washer#1, MirrorM4 Washer#2, M4 Washer#2); listing MirrorM4 Washer#1 is accurate.",
    "test_perf.py explicitly loads no-flag (false) and ?perfcheck=1 (true) for preserveDrawingBuffer; ?still and ?record share the identical PRESERVE_BUFFER_FLAGS.some(...) path in viewer.js:106-114."
  ],
  "summary": "Verified the 5-file diff, all shadowDirty triggers, URL flag handling, and all canvas readers across px2_twin/web; independently verified the 30 omitted <4 mm parts from px2.glb and the 0.30 shadow-opacity ground-pixel delta. No C1 defects found; PASS-WITH-NOTES."
}
```
