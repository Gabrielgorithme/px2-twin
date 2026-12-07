# Audit PERF-0 #1 — PASS-WITH-NOTES
Run 2, 2026-12-07T01:28:41+01:00, branch `run2/PERF-0`.

Audited branch `run2/PERF-0` (`c1e003b1`) against `main` (`bff3381f`).

### Verification summary
- **Scope & file hygiene:** Verified `git diff --name-only main...HEAD` touches only the 7 expected files ([perf.js](file:///C:/PX2work/wt2/w2/px2_twin/web/3d/perf.js), [viewer.js](file:///C:/PX2work/wt2/w2/px2_twin/web/3d/viewer.js), [a.js](file:///C:/PX2work/wt2/w2/px2_twin/web/3d/ws_v/a/a.js), [perf_check.js](file:///C:/PX2work/wt2/w2/px2_twin/web/3d/ws_v/a/perf_check.js), [test_perf.py](file:///C:/PX2work/wt2/w2/px2_twin/web/3d/test_perf.py), [PERF-0.md](file:///C:/PX2work/wt2/w2/docs/handoffs/PERF-0.md), [perf_baseline.json](file:///C:/PX2work/wt2/w2/docs/handoffs/perf_baseline.json)). No protected paths (`run2/`, `CLAUDE.md`, `.gitattributes`, `ops/`) and no parallel GPU-1 files (`fe_stress.js`, `ws_v/a/fe_check.js`, `test_fe_tex.py`) were touched.
- **Zero-overhead & no behaviour change:** Verified [perf.js](file:///C:/PX2work/wt2/w2/px2_twin/web/3d/perf.js) short-circuits every method on `if (!perf.on)` with zero `performance.now()` calls (also verified live in [test_perf.py](file:///C:/PX2work/wt2/w2/px2_twin/web/3d/test_perf.py#L123-L140)), and every hunk in [viewer.js](file:///C:/PX2work/wt2/w2/px2_twin/web/3d/viewer.js) adds only `perf.time` / `perf.count` marks without changing call order, arguments, or control flow. `applyAppearance` is confirmed as the sole caller of `looks.apply`.
- **Harness & tests:** Verified [perf_check.js](file:///C:/PX2work/wt2/w2/px2_twin/web/3d/ws_v/a/perf_check.js) runs 5 warm-up + 60 measured steps across `colours_off`, `effort`, `fe_stress`, and `orbit` plus the draw-call split probe (`renderer.info.autoReset = false` for the shadow pass, state restored cleanly), and [test_perf.py](file:///C:/PX2work/wt2/w2/px2_twin/web/3d/test_perf.py) asserts shape and finiteness only (no time limits) for both desktop and `375 px`, closing the browser in `finally` with `alive(hb.prof) == []`.
- **Independent sanity & conservation checks on [perf_baseline.json](file:///C:/PX2work/wt2/w2/docs/handoffs/perf_baseline.json) and [PERF-0.md](file:///C:/PX2work/wt2/w2/docs/handoffs/PERF-0.md):**
  - Every number in [PERF-0.md](file:///C:/PX2work/wt2/w2/docs/handoffs/PERF-0.md) matches [perf_baseline.json](file:///C:/PX2work/wt2/w2/docs/handoffs/perf_baseline.json) across desktop and `375 px` (including exact desktop/phone counter identity).
  - Step-time conservation holds to rounding (`whole_step.mean_ms - (script_part.mean_ms + render_finish.mean_ms) <= 0.001 ms` across all 8 runs); summed top-level JS stage means account for >99% of `script_part.mean_ms` (0.06–0.19 ms uninstrumented gap), and `appearance.*` sub-stages sum to `setU.refreshEffort` within 0.02 ms.
  - Counter and draw-call cross-checks hold exactly: `fe_stress` adds `+2.000` `bufferSubData`/step over `effort` (the 2 demo FE parts), `orbit` has `0` GL uploads, `outlines_calls == outline_parts == 213`, `shadow_pass_calls_if_enabled == cast_shadow_parts == 213` (`30.8%` of `692`), and `265 + 213 = 478` (`265 + 213 + 1 + 213 = 692`).
  - All three `## Decisions` in [PERF-0.md](file:///C:/PX2work/wt2/w2/docs/handoffs/PERF-0.md#L77-L86) are sound under `run2/DESIGN_LOCK.md` section 0.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "px2_twin/web/3d/perf.js & ws_v/a/perf_check.js: #effort-panel is created inside #part-info only when a part is selected (viewer.js:594), so perf.watchDom(['effort-panel']) records 0 mutations with obs=null in the default unselected sweep. Accurate for PERF-0, but if PERF-1 selects a part during a check it should call watchDom after selection (or observe #part-info).",
    "px2_twin/web/3d/test_perf.py:125-139: the perf.on===false check monkey-patches global performance.now() and asserts 0 total calls across setSample/draw. That passes today, but if PERF-1 or later tasks add any unrelated performance.now() call in viewer/workstation code, this test could fail even though perf.js made zero calls."
  ],
  "summary": "Verified all acceptance criteria, diff hygiene (viewer.js timer marks only, GPU-1 and protected files untouched), perf.js flag-off path, draw-call split logic, and independent time-conservation and table cross-checks between perf_baseline.json and docs/handoffs/PERF-0.md. Verdict: PASS-WITH-NOTES (no C1 blockers; two minor forward-looking notes for PERF-1)."
}
```
