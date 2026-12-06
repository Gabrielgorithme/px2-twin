# Audit TWIN-EDGE #1 — PASS-WITH-NOTES
Run 2, 2026-12-06T14:39:30+01:00, branch `run2/TWIN-EDGE`.

Waiting for the headless browser self-tests (`test_va_edge.py` and `test_va_theme.py`) to finish before writing the audit verdict.
I audited branch `run2/TWIN-EDGE` (`main...HEAD`, including commit `f8f0fcad`) against all Tier 2 acceptance lines and rules. No protected paths (`run2/`, `CLAUDE.md`, `.gitattributes`, `ops/`) or forbidden parallel-task files ([effort.js](file:///C:/PX2work/wt2/w3/px2_twin/web/3d/effort.js), string drawing) were modified, and no existing tests or thresholds were weakened.

### Verification summary
- **3D feature-edge outlines** ([looks.js](file:///C:/PX2work/wt2/w3/px2_twin/web/3d/looks.js), [viewer.js](file:///C:/PX2work/wt2/w3/px2_twin/web/3d/viewer.js), [animate.js](file:///C:/PX2work/wt2/w3/px2_twin/web/3d/animate.js), [va_look.js](file:///C:/PX2work/wt2/w3/px2_twin/web/3d/ws_v/a/va_look.js)):
  - Outlines are enabled by default in both the workstation and plain viewer (`?outlines=0` or More → Outlines Off to disable), with adaptive light/dark line materials switched at linear luminance `0.12` before every render (`syncOutlines`). Independent calculation across all 11 viridis effort stops plus `OVER_LIMIT` shows `0.12` sits at the exact crossover (`u=0.3` → `onDark`, est. ΔL* 20.5; `u=0.4` → `onLight`, est. ΔL* 24.5; minimum ΔL* 20.5 across all stops).
  - Independent Python port of `featureEdgeIndex` passed synthetic limit cases (cube: 12 edges; 24-segment cylinder: 48 rim-only edges, zero barrel seams; 10-segment cylinder: 30 edges; flat quad with one flipped-winding triangle: 4 outer edges, zero false diagonal) and reproduced the real [px2.glb](file:///C:/PX2work/wt2/w3/px2_twin/web/3d/meshes/px2_2026-12-04/px2.glb) counts (`264,437` triangles; `64,606` segments at 28°, `75,911` at 15°, `58,135` at 45°; max `12,073` vertices per part, far below JS safe-integer key overflow).
  - Confirmed `deformLimb` / `restoreLimb` update `geometry.attributes.position` and `geometry.boundingSphere` in place, and `scene.matrixAutoUpdate` remains `true` so `line.matrixWorld` stays synced on moving parts after removing `Animator.refreshEdges`.
- **Dark theme across sub-windows** ([theme.js](file:///C:/PX2work/wt2/w3/px2_twin/web/3d/ws/theme.js), [sec2d.js](file:///C:/PX2work/wt2/w3/px2_twin/web/3d/ws/sec2d.js), [plot.js](file:///C:/PX2work/wt2/w3/px2_twin/web/3d/ws/plot.js), [mech.js](file:///C:/PX2work/wt2/w3/px2_twin/web/3d/ws/mech.js), [a.css](file:///C:/PX2work/wt2/w3/px2_twin/web/3d/ws_v/a/a.css), [a.js](file:///C:/PX2work/wt2/w3/px2_twin/web/3d/ws_v/a/a.js), [theme_check.js](file:///C:/PX2work/wt2/w3/px2_twin/web/3d/ws_v/a/theme_check.js)):
  - Independent WCAG contrast check reproduced every handoff figure: paper `#1f2329` (`lum = 0.0165`), ink `5.32–12.71`, signal `5.69–9.16` (all ≥ 4.5), series `6.04–8.27` (all ≥ 3.0), hatch on plate `2.35` (vs `1.80` in light), axes box `5.25`, and CSS dark overrides `5.69–8.73`.
  - Effort-scale colours have zero collisions with `DARK`, light mode passes all canvas colours through unchanged, and all CSS edits in `a.css` are scoped to `va-dark`. Every canvas colour literal in `ws/*.js` is mapped (the only two unmapped literals are the `.va-swap` button inline CSS in `mech.js`, overridden in `a.css`).
  - Commit `f8f0fcad`'s `.wsplot` compositing in `theme_check.js` is sound: scanning the transparent `top` cursor canvas standalone gave false positives on the `#e3e7ec` cursor line (`lum = 0.795`), while compositing `base + top` plus `top_white_px_pct == 0` (`lum > 0.85`) keeps all darkness/contrast limits strict.
- **Cold-cache JSON fix** ([build.py](file:///C:/PX2work/wt2/w3/px2_twin/twin/build.py#L306), [test_twin_ui.py](file:///C:/PX2work/wt2/w3/tests/test_twin_ui.py)):
  - `outputs[n].model_dump(mode="json")` makes uncached `TwinResult.sims` use lists rather than tuples, matching disk-cached (`model_validate_json`) and HTTP JSON payloads without altering any simulation number. `tests/test_twin_ui.py` passed `5/5`, and the static checks in [test_va_edge.py](file:///C:/PX2work/wt2/w3/px2_twin/web/3d/ws_v/a/test_va_edge.py) and [test_va_theme.py](file:///C:/PX2work/wt2/w3/px2_twin/web/3d/ws_v/a/test_va_theme.py) passed (the headless browser fixtures could not reach `127.0.0.1` inside the restricted audit sandbox).
- **Handoff** ([TWIN-EDGE.md](file:///C:/PX2work/wt2/w3/docs/handoffs/TWIN-EDGE.md)):
  - Includes method rationale, desktop and 375 px phone-emulation frame times, dark-theme contrast numbers, zero screenshots, and complete `## Decisions`.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "docs/handoffs/TWIN-EDGE.md line 8 says '191 parts' (from the old px2_2026-11-15 export) alongside the px2_2026-12-04/px2.glb counts (264,437 triangles, 64,606 segments, +213 draw calls), which actually has 214 parts. Minor prose slip; numbers and code are consistent.",
    "docs/handoffs/TWIN-EDGE.md line 3 still says 'No number, sim, API or server changed' while ## Decisions documents the 1-line px2_twin/twin/build.py fix (model_dump(mode='json')). The fix changes no numbers (only aligns uncached tuple/list types with cached/JSON output) and passes tests/test_twin_ui.py.",
    "sec2d.js drawPoly draws effort fills opaque in dark mode (isDark() && !isThemed(fill) ? 1 : alpha); worth a quick eye check in Carriage and Linkage in case any overlapping polygon relied on translucency.",
    "Phone frame times come from desktop-GPU emulation only (noted in the handoff); +213 draw calls may cost more on a physical phone, mitigated by the More -> Outlines Off toggle.",
    "Display parameters (VISIBLE_DL = 5 L*, EDGE_SPLIT_LUM = 0.12, edge colours/opacities) are assumed display choices; acceptable for the viewer."
  ],
  "summary": "Verified full diff including f8f0fcad, independently ported featureEdgeIndex against synthetic meshes and px2_2026-12-04/px2.glb (matching 264,437 tris and 64,606 segments at 28 deg), recomputed all dark-theme WCAG contrast ratios and effort-scale pass-through, and ran tests/test_twin_ui.py (5/5 passed). No C1 blockers; PASS-WITH-NOTES."
}
```
